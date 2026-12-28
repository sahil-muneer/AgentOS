"""
AgentOS - AgentService Conversation Integration Tests
"""

import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from core.agent_service import AgentService
from memory.conversation_store import ConversationStore


class ServiceConversationTests(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        database_path = (
            Path(self.temp_dir.name)
            / "service_test.db"
        )

        self.store = ConversationStore(
            database_path
        )

        self.service = AgentService(
            store=self.store
        )

        self.chat_a = self.service.create_conversation()

        self.chat_b = self.service.create_conversation()

    def tearDown(self):

        self.temp_dir.cleanup()

    # TEST 1

    def test_service_initialization(self):

        status = self.service.get_status()

        self.assertEqual(
            status["total_conversations"],
            2
        )

        self.assertEqual(
            status["database"],
            "SQLite"
        )

    # TEST 2

    def test_calculator_execution(self):

        result = self.service.process_request(

            "Calculate 250 * 4",

            self.chat_a["id"]

        )

        self.assertTrue(result["success"])

        self.assertIn(
            "1000",
            result["response"]
        )

        self.assertTrue(result["memory_saved"])

    # TEST 3

    def test_message_persistence(self):

        self.service.process_request(

            "Calculate 10 + 20",

            self.chat_a["id"]

        )

        history = self.service.get_history(
            self.chat_a["id"]
        )

        self.assertEqual(len(history), 2)

        self.assertEqual(
            history[0]["role"],
            "user"
        )

        self.assertEqual(
            history[1]["role"],
            "assistant"
        )

    # TEST 4

    def test_conversation_isolation(self):

        self.service.process_request(

            "Calculate 50 + 50",

            self.chat_a["id"]

        )

        history = self.service.get_history(
            self.chat_b["id"]
        )

        self.assertEqual(history, [])

    # TEST 5

    def test_invalid_conversation(self):

        result = self.service.process_request(

            "Calculate 2 + 2",

            "invalid-conversation-id"

        )

        self.assertFalse(result["success"])

        self.assertEqual(
            self.service.session_tasks,
            0
        )

    # TEST 6

    def test_conversation_rename(self):

        self.service.rename_conversation(

            self.chat_a["id"],

            "Mathematics"

        )

        chat = self.service.get_conversation(
            self.chat_a["id"]
        )

        self.assertEqual(
            chat["title"],
            "Mathematics"
        )

    # TEST 7

    def test_conversation_delete(self):

        self.service.delete_conversation(
            self.chat_a["id"]
        )

        self.assertEqual(

            len(self.service.list_conversations()),

            1

        )

    # TEST 8

    def test_execution_statistics(self):

        self.service.process_request(

            "Calculate 20 + 30",

            self.chat_a["id"]

        )

        stats = self.service.get_status()[
            "statistics"
        ]

        self.assertEqual(
            stats["session_tasks"],
            1
        )

        self.assertEqual(
            stats["successful_tasks"],
            1
        )

        self.assertEqual(
            stats["tool_tasks"],
            1
        )

    # TEST 9

    def test_agent_context_isolation(self):

        # Mock the AI response to test routing
        # without requiring Ollama inference.

        with patch.object(
            self.service.router,
            "route"
        ) as mock_route:

            mock_route.return_value = {

                "success": True,

                "agent": "General Agent",

                "category": "general",

                "response": "Hello Sahil!",

                "model": "test-model",

                "response_time": 0.01

            }

            self.service.process_request(

                "My name is Sahil",

                self.chat_a["id"]

            )

            self.service.process_request(

                "What is my name?",

                self.chat_b["id"]

            )

            second_history = (
                mock_route.call_args.args[1]
            )

            self.assertEqual(
                second_history,
                []
            )

            facts = self.service.get_memory(
                self.chat_a["id"]
            )["facts"]

            self.assertEqual(
                facts["Name"],
                "Sahil"
            )

    # TEST 10

    def test_private_tool_not_saved(self):

        with patch.object(
            self.service.tool_manager,
            "execute_tool"
        ) as mock_tool:

            mock_tool.return_value = {

                "success": True,

                "result": "Private file contents"

            }

            result = self.service.process_request(

                "Read file private.txt",

                self.chat_a["id"]

            )

            self.assertTrue(result["success"])

            self.assertFalse(result["memory_saved"])

            self.assertEqual(

                self.service.get_history(
                    self.chat_a["id"]
                ),

                []

            )


if __name__ == "__main__":

    unittest.main(verbosity=2)