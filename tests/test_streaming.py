"""
AgentOS v0.7.0
Real-Time Streaming Regression Tests

These tests use a temporary SQLite database
and simulated Ollama responses.
"""

import asyncio
import json
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch
from uuid import UUID, uuid4

import httpx

from httpx import AsyncClient

from api import server
from core.agent_service import AgentService
from memory.conversation_store import ConversationStore


class StreamingTests(unittest.TestCase):

    # =========================================
    # TEST SETUP
    # =========================================

    def setUp(self):

        folder = tempfile.TemporaryDirectory()

        self.addCleanup(folder.cleanup)

        database = Path(folder.name) / "chat.db"

        self.service = AgentService(
            ConversationStore(database)
        )

        self.cid = self.service.create_conversation()["id"]

        self.enterContext(
            patch.object(
                server,
                "service",
                self.service
            )
        )

        self.prompts = []

        self.output = [
            ("Hi ", False),
            ("世界", True)
        ]

        client = httpx.AsyncClient

        # Simulated Ollama server

        def fake(request):

            payload = json.loads(request.content)

            self.assertTrue(payload["stream"])

            self.prompts.append(payload["messages"])

            if len(self.prompts) == 1:

                parts = [("coding", True)]

            else:

                parts = self.output

            lines = [

                json.dumps(
                    {
                        "message": {
                            "content": text
                        },
                        "done": done
                    },
                    ensure_ascii=False
                )

                for text, done in parts
            ]

            return httpx.Response(
                200,
                text="\n".join(lines)
            )

        self.enterContext(
            patch(
                "core.llm.httpx.AsyncClient",
                side_effect=lambda **kw: client(
                    transport=httpx.MockTransport(fake),
                    **kw
                )
            )
        )

    # =========================================
    # API REQUEST HELPER
    # =========================================

    def post(
        self,
        text,
        cid=None,
        path="/api/chat/stream"
    ):

        async def run():

            async with AsyncClient(
                transport=httpx.ASGITransport(
                    app=server.app
                ),
                base_url="http://test"
            ) as client:

                return await client.post(
                    path,
                    json={
                        "message": text,
                        "conversation_id": cid or self.cid
                    }
                )

        return asyncio.run(run())

        # =========================================
    # STREAM EVENT HELPER
    # =========================================

    def events(self, text):

        response = self.post(text)

        self.assertEqual(
            response.status_code,
            200
        )

        return [
            json.loads(line)
            for line in response.iter_lines()
        ]

    # =========================================
    # TEST 1 - STREAMING AND SINGLE SAVE
    # =========================================

    def test_incremental_unicode_and_single_save(self):

        events = self.events("Explain Python")

        chunks = [
            event["text"]
            for event in events
            if event["type"] == "delta"
        ]

        self.assertEqual(
            chunks,
            ["Hi ", "世界"]
        )

        self.assertEqual(
            events[-1]["type"],
            "done"
        )

        self.assertEqual(
            events[-1]["category"],
            "coding"
        )

        history = self.service.get_history(
            self.cid
        )

        self.assertEqual(
            [message["content"] for message in history],
            ["Explain Python", "Hi 世界"]
        )

        self.assertEqual(
            self.service.successful_tasks,
            1
        )

    # =========================================
    # TEST 2 - INCOMPLETE STREAM
    # =========================================

    def test_incomplete_stream(self):

        self.output = [
            ("partial", False)
        ]

        events = self.events("Explain Python")

        self.assertEqual(
            events[-1]["type"],
            "error"
        )

        self.assertEqual(
            self.service.get_history(self.cid),
            []
        )

        self.assertEqual(
            self.service.failed_tasks,
            1
        )

    # =========================================
    # TEST 3 - EMPTY RESPONSE
    # =========================================

    def test_empty_reply(self):

        self.output = [
            ("", True)
        ]

        events = self.events("Explain Python")

        self.assertEqual(
            events[-1]["type"],
            "error"
        )

        self.assertEqual(
            self.service.get_history(self.cid),
            []
        )

    # =========================================
    # TEST 4 - MEMORY ISOLATION
    # =========================================

    def test_memory_isolation(self):

        other = self.service.create_conversation()["id"]

        self.service.get_conversation_memory(
            other
        ).save_turn(
            "My name is Uma",
            "OK"
        )

        reply = self.events(
            "What is my name?"
        )[-1]

        self.assertNotIn(
            "Uma",
            reply["response"]
        )

        self.assertFalse(self.prompts)

        self.events("Write a loop")

        self.assertNotIn(
            "Uma",
            str(self.prompts)
        )

    # =========================================
    # TEST 5 - PRIVATE TOOL PROTECTION
    # =========================================

    def test_private_tool(self):

        with patch.object(
            self.service.tool_manager,
            "execute_tool",
            return_value={
                "success": True,
                "result": "private"
            }
        ):

            event = self.events(
                "show system info"
            )[-1]

        self.assertEqual(
            event["response"],
            "private"
        )

        self.assertFalse(
            event["memory_saved"]
        )

        self.assertEqual(
            self.service.get_history(self.cid),
            []
        )

    # =========================================
    # TEST 6 - CALCULATOR AND EXISTING API
    # =========================================

    def test_calculator_and_existing_api(self):

        result = self.events(
            "calculate 6 * 7"
        )[-1]

        self.assertTrue(
            result["memory_saved"]
        )

        response = self.post(
            "calculate 1+2",
            path="/api/chat"
        )

        self.assertTrue(
            response.json()["success"]
        )

        self.assertEqual(
            len(self.service.get_history(self.cid)),
            4
        )

        self.assertFalse(self.prompts)

    # =========================================
    # TEST 7 - INPUT VALIDATION
    # =========================================

    def test_validation(self):

        self.assertEqual(
            self.post(" ").status_code,
            400
        )

        self.assertEqual(
            self.post("hi", "bad").status_code,
            422
        )

        self.assertEqual(
            self.post("hi", str(uuid4())).status_code,
            404
        )

    # =========================================
    # TEST 8 - CONCURRENT REQUEST PROTECTION
    # =========================================

    def test_busy_conversation(self):

        with patch.object(
            server,
            "active_turns",
            {UUID(self.cid)}
        ):

            for path in (
                "/api/chat",
                "/api/chat/stream"
            ):

                self.assertEqual(
                    self.post(
                        "hi",
                        path=path
                    ).status_code,
                    409
                )

    # =========================================
    # TEST 9 - STOP GENERATION
    # =========================================

    def test_stopped_before_completion(self):

        async def stop():

            stream = self.service.stream_request(
                "Explain Python",
                self.cid
            )

            async for event in stream:

                if event["type"] == "delta":

                    await stream.aclose()

                    return

            self.fail("Expected a delta")

        asyncio.run(stop())

        self.assertEqual(
            self.service.get_history(self.cid),
            []
        )

        self.assertEqual(
            self.service.successful_tasks,
            0
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)