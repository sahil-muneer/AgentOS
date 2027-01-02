"""
AgentOS v0.8.0
Document API Integration Tests

Developer: Sahil Muneer Nowsheri
"""

import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import UUID, uuid4

import httpx

from fastapi import FastAPI, HTTPException

from api.document_routes import (
    create_document_router,
    MAX_UPLOAD_SIZE
)

from documents.embedding_engine import EmbeddingEngine
from documents.rag_engine import RAGEngine
from memory.conversation_store import ConversationStore


# =========================================
# DOCUMENT API INTEGRATION TESTS
# =========================================

class TestDocumentAPI(
    unittest.IsolatedAsyncioTestCase
):

    async def asyncSetUp(self):

        # Create isolated temporary database.

        temp = TemporaryDirectory()

        self.addCleanup(temp.cleanup)

        self.path = Path(temp.name) / "test.db"

        self.store = ConversationStore(
            self.path
        )

        # Create independent test conversations.

        self.a = self.store.create_conversation(
            "A"
        )["id"]

        self.b = self.store.create_conversation(
            "B"
        )["id"]

        # Simulated conversation reservation.

        self.busy = set()

        async def reserve(conversation_id: UUID):

            if conversation_id in self.busy:

                raise HTTPException(
                    status_code=409,
                    detail="Busy"
                )

            self.busy.add(conversation_id)

            try:

                yield

            finally:

                self.busy.discard(
                    conversation_id
                )

        # Mock embedding generation.

        self.embed = self.enterContext(

            patch.object(
                EmbeddingEngine,
                "_generate_embeddings"
            )

        )

        self.embed.return_value = [
            (1.0, 0.0)
        ]

        # Mock AI evidence selection.

        self.generate = self.enterContext(

            patch.object(
                RAGEngine,
                "_generate"
            )

        )

        self.generate.return_value = "[1]"

        self.enterContext(

            patch("documents.rag_engine.LLMEngine")

        )

        # Create isolated FastAPI application.

        app = FastAPI()

        app.include_router(

            create_document_router(
                self.store,
                reserve
            )

        )

        # Create asynchronous test client.

        self.client = httpx.AsyncClient(

            transport=httpx.ASGITransport(
                app=app
            ),

            base_url="http://test"

        )

        self.addAsyncCleanup(
            self.client.aclose
        )

    # =====================================
    # HELPER METHODS
    # =====================================

    def url(self, chat=None):

        return (
            f"/api/conversations/"
            f"{chat or self.a}/documents"
        )

    async def upload(
        self,
        data=b"Orion is a telescope.",
        name="notes.txt",
        chat=None
    ):

        return await self.client.post(

            self.url(chat),

            files={

                "file": (
                    name,
                    data,
                    "application/octet-stream"
                )

            }

        )

    async def seed(self):

        response = await self.upload()

        self.assertEqual(
            response.status_code,
            201,
            response.text
        )

        return response.json()[
            "document"
        ]["document_id"]

    async def ask(
        self,
        question="What is Orion?",
        chat=None
    ):

        return await self.client.post(

            self.url(chat) + "/ask",

            json={
                "question": question
            }

        )

    async def listing(self, chat=None):

        response = await self.client.get(
            self.url(chat)
        )

        self.assertEqual(
            response.status_code,
            200,
            response.text
        )

        return response.json()["documents"]

    # =====================================
    # TEST 1 - DOCUMENT UPLOAD AND LISTING
    # =====================================

    async def test_upload_and_list(self):

        self.assertEqual(
            await self.listing(),
            []
        )

        response = await self.upload(
            name="folder/notes.TXT"
        )

        self.assertEqual(
            response.status_code,
            201,
            response.text
        )

        doc = response.json()["document"]

        self.assertEqual(
            doc["conversation_id"],
            self.a
        )

        self.assertEqual(
            doc["filename"],
            "notes.TXT"
        )

        self.assertEqual(
            doc["total_words"],
            4
        )

        self.assertEqual(
            doc["total_pages"],
            1
        )

        self.assertEqual(

            await self.listing(),

            [

                {

                    "document_id": doc["document_id"],

                    "filename": "notes.TXT",

                    "model": doc["embedding_model"],

                    "chunk_count": 1

                }

            ]

        )

    # =====================================
    # TEST 2 - INVALID FILE UPLOADS
    # =====================================

    async def test_invalid_files(self):

        cases = [

            ("a.exe", b"x", 415),

            ("a.txt", b"", 400),

            ("a.pdf", b"invalid", 400),

            ("a.txt", b"\xff", 400),

            ("a.txt", b"  ", 400),

            ("x" * 252 + ".txt", b"x", 400)

        ]

        for name, data, status in cases:

            with self.subTest(
                name=name,
                data=data
            ):

                response = await self.upload(
                    data,
                    name
                )

                self.assertEqual(
                    response.status_code,
                    status
                )

        self.embed.assert_not_awaited()

        self.assertEqual(
            await self.listing(),
            []
        )

    # =====================================
    # TEST 3 - OVERSIZED UPLOAD
    # =====================================

    async def test_oversized_upload(self):

        response = await self.upload(
            b"x" * (MAX_UPLOAD_SIZE + 1)
        )

        self.assertEqual(
            response.status_code,
            413
        )

        self.embed.assert_not_awaited()

    # =====================================
    # TEST 4 - MISSING FILE
    # =====================================

    async def test_missing_file(self):

        response = await self.client.post(
            self.url()
        )

        self.assertEqual(
            response.status_code,
            422
        )

    # =====================================
    # TEST 5 - INVALID UUID VALUES
    # =====================================

    async def test_invalid_ids(self):

        response = await self.client.get(
            self.url("bad")
        )

        self.assertEqual(
            response.status_code,
            422
        )

        response = await self.client.delete(
            self.url() + "/bad"
        )

        self.assertEqual(
            response.status_code,
            422
        )

    # =====================================
    # TEST 6 - MISSING CONVERSATION
    # =====================================

    async def test_missing_conversation(self):

        missing = str(uuid4())

        self.assertEqual(

            (
                await self.client.get(
                    self.url(missing)
                )
            ).status_code,

            404

        )

        self.assertEqual(

            (
                await self.upload(
                    chat=missing
                )
            ).status_code,

            404

        )

        self.assertEqual(

            (
                await self.ask(
                    chat=missing
                )
            ).status_code,

            404

        )

    # =====================================
    # TEST 7 - INVALID QUESTIONS
    # =====================================

    async def test_invalid_questions(self):

        await self.seed()

        cases = [

            ("", 422),

            ("   ", 400),

            ("x" * 2001, 422)

        ]

        for text, status in cases:

            with self.subTest(
                length=len(text)
            ):

                response = await self.ask(text)

                self.assertEqual(
                    response.status_code,
                    status
                )

        self.generate.assert_not_awaited()

        self.assertEqual(
            self.store.get_messages(self.a),
            []
        )

    # =====================================
    # TEST 8 - QUESTION WITHOUT DOCUMENT
    # =====================================

    async def test_empty_chat(self):

        response = await self.ask()

        self.assertEqual(
            response.status_code,
            400
        )

        self.embed.assert_not_awaited()

    # =====================================
    # TEST 9 - CROSS-CHAT ISOLATION
    # =====================================

    async def test_cross_chat_isolation(self):

        doc = await self.seed()

        self.assertEqual(
            await self.listing(self.b),
            []
        )

        response = await self.ask(
            chat=self.b
        )

        self.assertEqual(
            response.status_code,
            400
        )

        response = await self.client.delete(
            self.url(self.b) + "/" + doc
        )

        self.assertEqual(
            response.status_code,
            404
        )

        self.assertEqual(

            (
                await self.listing()
            )[0]["document_id"],

            doc

        )

    # =====================================
    # TEST 10 - TWO POPULATED CONVERSATIONS
    # =====================================

    async def test_two_populated_chats(self):

        await self.seed()

        response = await self.upload(

            b"Orion is a robot.",

            chat=self.b

        )

        self.assertEqual(
            response.status_code,
            201
        )

        cases = [

            (self.a, "telescope"),

            (self.b, "robot")

        ]

        for chat, expected in cases:

            body = (
                await self.ask(chat=chat)
            ).json()

            self.assertEqual(
                body["source_count"],
                1
            )

            self.assertEqual(

                body["sources"][0]["quote"],

                f"Orion is a {expected}."

            )

    # =====================================
    # TEST 11 - DOCUMENT DELETION
    # =====================================

    async def test_delete(self):

        doc = await self.seed()

        url = self.url() + "/" + doc

        self.assertEqual(

            (
                await self.client.delete(url)
            ).status_code,

            200

        )

        self.assertEqual(

            (
                await self.client.delete(url)
            ).status_code,

            404

        )

        self.assertEqual(
            await self.listing(),
            []
        )

        self.assertEqual(
            (await self.ask()).status_code,
            400
        )

    # =====================================
    # TEST 12 - HISTORY AFTER DELETION
    # =====================================

    async def test_history_after_delete(self):

        doc = await self.seed()

        response = await self.ask(
            "  What is Orion?  "
        )

        self.assertEqual(
            response.status_code,
            200
        )

        body = response.json()

        self.assertTrue(
            body["memory_saved"]
        )

        self.assertEqual(
            body["status"],
            "ok"
        )

        self.assertEqual(
            body["sources"][0]["document_id"],
            doc
        )

        self.assertEqual(

            body["response"],

            (
                "Orion is a telescope. "
                "[Source 1, Evidence 1]"
            )

        )

        deleted = await self.client.delete(
            self.url() + "/" + doc
        )

        self.assertEqual(
            deleted.status_code,
            200
        )

        # Reopen the temporary database.

        reopened = ConversationStore(
            self.path
        )

        history = reopened.get_messages(
            self.a
        )

        self.assertEqual(
            len(history),
            2
        )

        self.assertEqual(
            history[0]["content"],
            "What is Orion?"
        )

        # Verify stored citations.

        self.assertEqual(

            history[1]["metadata"]["sources"],

            body["sources"]

        )

        # Document messages must remain
        # isolated from ordinary AI context.

        self.assertEqual(

            reopened.get_recent_messages(
                self.a
            ),

            []

        )

    # =====================================
    # TEST 13 - NO MATCHING PASSAGE
    # =====================================

    async def test_no_match(self):

        await self.seed()

        self.embed.return_value = [
            (-1.0, 0.0)
        ]

        body = (
            await self.ask()
        ).json()

        self.assertEqual(
            body["status"],
            "no_match"
        )

        self.assertFalse(
            body["success"]
        )

        self.assertTrue(
            body["memory_saved"]
        )

        self.assertEqual(
            body["sources"],
            []
        )

        self.generate.assert_not_awaited()

    # =====================================
    # TEST 14 - INSUFFICIENT EVIDENCE
    # =====================================

    async def test_insufficient_evidence(self):

        await self.seed()

        self.generate.return_value = "[]"

        body = (
            await self.ask()
        ).json()

        self.assertEqual(
            body["status"],
            "insufficient"
        )

        self.assertTrue(
            body["memory_saved"]
        )

        self.assertEqual(
            body["sources"],
            []
        )

    # =====================================
    # TEST 15 - INVALID AI CITATIONS
    # =====================================

    async def test_invalid_citation(self):

        await self.seed()

        self.generate.return_value = "[999]"

        body = (
            await self.ask()
        ).json()

        self.assertEqual(
            body["status"],
            "invalid_output"
        )

        self.assertFalse(
            body["memory_saved"]
        )

        self.assertEqual(
            self.store.get_messages(self.a),
            []
        )

    # =====================================
    # TEST 16 - MEMORY SAVE WARNING
    # =====================================

    async def test_save_warning(self):

        await self.seed()

        with patch.object(

            self.store,

            "save_turn",

            return_value=False

        ):

            body = (
                await self.ask()
            ).json()

        self.assertTrue(
            body["success"]
        )

        self.assertFalse(
            body["memory_saved"]
        )

        self.assertTrue(
            body["memory_warning"]
        )

    # =====================================
    # TEST 17 - EMBEDDING SERVICE FAILURE
    # =====================================

    async def test_embedding_failure(self):

        self.embed.side_effect = RuntimeError(
            "offline"
        )

        response = await self.upload()

        self.assertEqual(
            response.status_code,
            503
        )

        self.assertEqual(
            await self.listing(),
            []
        )

    # =====================================
    # TEST 18 - AI MODEL FAILURE
    # =====================================

    async def test_model_failure(self):

        await self.seed()

        self.generate.side_effect = RuntimeError(
            "offline"
        )

        with self.assertLogs(

            "api.document_routes",

            level="ERROR"

        ):

            response = await self.ask()

        self.assertEqual(
            response.status_code,
            503
        )

        self.assertEqual(
            self.store.get_messages(self.a),
            []
        )

    # =====================================
    # TEST 19 - BUSY CONVERSATION
    # =====================================

    async def test_busy_chat(self):

        doc = await self.seed()

        self.busy.add(
            UUID(self.a)
        )

        self.assertEqual(

            (
                await self.upload()
            ).status_code,

            409

        )

        self.assertEqual(

            (
                await self.ask()
            ).status_code,

            409

        )

        response = await self.client.delete(
            self.url() + "/" + doc
        )

        self.assertEqual(
            response.status_code,
            409
        )

        self.assertEqual(
            len(await self.listing()),
            1
        )

        # A different conversation should
        # remain available.

        self.assertEqual(

            (
                await self.upload(chat=self.b)
            ).status_code,

            201

        )


# =========================================
# RUN TESTS
# =========================================

if __name__ == "__main__":

    unittest.main(verbosity=2)