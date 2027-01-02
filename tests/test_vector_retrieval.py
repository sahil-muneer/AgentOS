"""
AgentOS v0.8.0
Vector Storage and Semantic Retrieval Regression Tests

Developer: Sahil Muneer Nowsheri
"""

import sqlite3
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock

from documents.document_chunker import DocumentChunk

from documents.embedding_engine import (
    EmbeddedChunk,
    EmbeddingEngine
)

from documents.retrieval_engine import RetrievalEngine
from documents.vector_store import VectorStore
from memory.conversation_store import ConversationStore


# =========================================
# CREATE SYNTHETIC EMBEDDED CHUNKS
# =========================================

def item(
    n=1,
    vector=(1.0, 0.0),
    name="notes.txt"
):

    chunk = DocumentChunk(

        chunk_id=n,

        filename=name,

        page_number=2,

        text=f"Passage {n}",

        word_count=2,

        start_word=2 * n - 2,

        end_word=2 * n

    )

    return EmbeddedChunk(
        chunk=chunk,
        embedding=vector
    )


# =========================================
# VECTOR STORAGE AND RETRIEVAL TESTS
# =========================================

class TestVectorRetrieval(
    unittest.IsolatedAsyncioTestCase
):

    def setUp(self):

        # Create an isolated temporary database.

        temp = TemporaryDirectory()

        self.addCleanup(temp.cleanup)

        self.path = Path(temp.name) / "test.db"

        self.store = ConversationStore(
            self.path
        )

        self.vectors = VectorStore(
            self.store
        )

        # Create two independent conversations.

        self.a = self.store.create_conversation(
            "A"
        )["id"]

        self.b = self.store.create_conversation(
            "B"
        )["id"]

        # Use simulated query embeddings.

        self.model = EmbeddingEngine(
            model="test-model"
        )

        self.model.embed_query = AsyncMock(
            return_value=(1.0, 0.0)
        )

    # =====================================
    # HELPER METHODS
    # =====================================

    def save(self, *items, chat=None):

        return self.vectors.save_document(

            chat or self.a,

            self.model.model,

            list(items)

        )

    def engine(self, k=3, threshold=0.5):

        return RetrievalEngine(

            self.vectors,

            self.model,

            top_k=k,

            min_similarity=threshold

        )

    # =====================================
    # TEST 1 - DATABASE PERSISTENCE
    # =====================================

    def test_persistence(self):

        doc = self.save(

            item(2, (0.25, -0.75)),

            item()

        )

        reopened = VectorStore(
            ConversationStore(self.path)
        )

        self.assertEqual(

            reopened.list_documents(self.a),

            [

                {

                    "document_id": doc,

                    "filename": "notes.txt",

                    "model": "test-model",

                    "chunk_count": 2

                }

            ]

        )

        rows = reopened.load_chunks(
            self.a,
            "test-model"
        )

        self.assertEqual(
            [r["chunk_id"] for r in rows],
            [1, 2]
        )

        self.assertEqual(
            rows[1]["embedding"],
            (0.25, -0.75)
        )

        self.assertEqual(
            rows[1]["text"],
            "Passage 2"
        )

        self.assertEqual(

            (
                rows[1]["start_word"],
                rows[1]["end_word"]
            ),

            (2, 4)

        )

    # =====================================
    # TEST 2 - EMPTY INPUT
    # =====================================

    def test_empty_input(self):

        with self.assertRaises(ValueError):

            self.save()

        with self.assertRaises(ValueError):

            self.vectors.save_document(
                self.a,
                " ",
                [item()]
            )

    # =====================================
    # TEST 3 - TRANSACTION ROLLBACK
    # =====================================

    def test_invalid_second_chunk_rolls_back(self):

        invalid_items = [

            item(2, (0, 0)),

            item(2, (1,)),

            item(2, (1, float("nan"))),

            item(2, (1, float("inf"))),

            item(2, name="other.txt")

        ]

        for bad in invalid_items:

            with self.subTest(bad=bad):

                with self.assertRaises(ValueError):

                    self.save(
                        item(),
                        bad
                    )

                self.assertEqual(

                    self.vectors.list_documents(
                        self.a
                    ),

                    []

                )

    # =====================================
    # TEST 4 - DUPLICATE CHUNK ROLLBACK
    # =====================================

    def test_duplicate_chunk_rolls_back(self):

        with self.assertRaises(
            sqlite3.IntegrityError
        ):

            self.save(
                item(),
                item()
            )

        self.assertEqual(
            self.vectors.list_documents(self.a),
            []
        )

    # =====================================
    # TEST 5 - MISSING CONVERSATION
    # =====================================

    def test_missing_conversation(self):

        with self.assertRaises(
            sqlite3.IntegrityError
        ):

            self.save(
                item(),
                chat="missing"
            )

    # =====================================
    # TEST 6 - CROSS-CONVERSATION DELETION
    # =====================================

    def test_cross_chat_delete(self):

        doc = self.save(item())

        self.assertEqual(
            self.vectors.list_documents(self.b),
            []
        )

        self.assertFalse(

            self.vectors.delete_document(
                self.b,
                doc
            )

        )

        self.assertEqual(

            self.vectors.list_documents(
                self.a
            )[0]["document_id"],

            doc

        )

    # =====================================
    # TEST 7 - DOCUMENT DELETION
    # =====================================

    def test_document_deletion(self):

        doc = self.save(
            item(),
            item(2)
        )

        self.assertTrue(

            self.vectors.delete_document(
                self.a,
                doc
            )

        )

        self.assertFalse(

            self.vectors.delete_document(
                self.a,
                doc
            )

        )

        with self.store.connection() as db:

            count = db.execute(

                "SELECT COUNT(*) "
                "FROM document_chunks"

            ).fetchone()[0]

            self.assertEqual(count, 0)

        self.assertTrue(
            self.store.conversation_exists(self.a)
        )

    # =====================================
    # TEST 8 - CONVERSATION CASCADE DELETION
    # =====================================

    def test_conversation_cascade(self):

        self.save(item())

        keep = self.save(
            item(),
            chat=self.b
        )

        self.store.delete_conversation(
            self.a
        )

        self.assertEqual(

            self.vectors.list_documents(
                self.a
            ),

            []

        )

        with self.store.connection() as db:

            rows = db.execute(

                "SELECT document_id "
                "FROM document_chunks"

            ).fetchall()

        self.assertEqual(

            [row[0] for row in rows],

            [keep]

        )

    # =====================================
    # TEST 9 - INVALID RETRIEVAL SETTINGS
    # =====================================

    def test_invalid_settings(self):

        cases = [

            (0, 0),

            (True, 0),

            (2, 1.1),

            (2, -1.1),

            (2, float("nan"))

        ]

        for k, score in cases:

            with self.subTest(
                k=k,
                score=score
            ):

                with self.assertRaises(ValueError):

                    self.engine(k, score)

    # =====================================
    # TEST 10 - INVALID SEARCH INPUT
    # =====================================

    async def test_invalid_search(self):

        cases = [

            ("", "hello"),

            (self.a, "  "),

            (self.a, None)

        ]

        for chat, query in cases:

            with self.assertRaises(ValueError):

                await self.engine().search(
                    chat,
                    query
                )

        self.model.embed_query.assert_not_awaited()

    # =====================================
    # TEST 11 - CONVERSATION AND MODEL
    # ISOLATION
    # =====================================

    async def test_isolation(self):

        self.save(
            item(),
            chat=self.b
        )

        self.vectors.save_document(

            self.a,

            "other-model",

            [item()]

        )

        result = await self.engine().search(
            self.a,
            "question"
        )

        self.assertEqual(result, [])

        self.model.embed_query.assert_not_awaited()

    # =====================================
    # TEST 12 - SEMANTIC RANKING AND TOP K
    # =====================================

    async def test_ranking_and_top_k(self):

        self.save(

            item(1, (3, 4)),

            item(2, (1, 0)),

            item(3, (4, 3))

        )

        result = await self.engine(
            k=2
        ).search(
            self.a,
            "  query  "
        )

        self.model.embed_query.assert_awaited_once_with(
            "query"
        )

        self.assertEqual(

            [r.chunk_id for r in result],

            [2, 3]

        )

        self.assertAlmostEqual(
            result[1].similarity,
            0.8
        )

    # =====================================
    # TEST 13 - SIMILARITY THRESHOLD
    # =====================================

    async def test_threshold_inclusive(self):

        self.save(

            item(1, (3, 4)),

            item(2, (0, 1))

        )

        result = await self.engine(
            threshold=0.6
        ).search(
            self.a,
            "query"
        )

        self.assertEqual(

            [r.chunk_id for r in result],

            [1]

        )

        self.assertEqual(

            await self.engine(
                threshold=0.7
            ).search(
                self.a,
                "query"
            ),

            []

        )

    # =====================================
    # TEST 14 - EQUAL SIMILARITY ORDERING
    # =====================================

    async def test_tie_order(self):

        doc1 = self.save(
            item(2),
            item()
        )

        doc2 = self.save(
            item()
        )

        result = await self.engine().search(
            self.a,
            "query"
        )

        expected = sorted([

            (doc1, 1),

            (doc1, 2),

            (doc2, 1)

        ])

        self.assertEqual(

            [
                (r.document_id, r.chunk_id)
                for r in result
            ],

            expected

        )

    # =====================================
    # TEST 15 - EMBEDDING DIMENSION MISMATCH
    # =====================================

    async def test_dimension_mismatch(self):

        self.save(
            item(1, (1, 2, 3))
        )

        with self.assertRaisesRegex(
            ValueError,
            "dimension mismatch"
        ):

            await self.engine().search(
                self.a,
                "query"
            )

    # =====================================
    # TEST 16 - CITATIONS AND CONTEXT
    # =====================================

    async def test_citations_and_context(self):

        doc = self.save(item())

        engine = self.engine()

        result = await engine.search(
            self.a,
            "query"
        )

        self.assertEqual(

            engine.get_sources(result),

            [

                {

                    "source_id": 1,

                    "document_id": doc,

                    "filename": "notes.txt",

                    "page_number": 2,

                    "chunk_id": 1,

                    "similarity": 1.0

                }

            ]

        )

        self.assertEqual(

            result[0].source,

            "notes.txt, Page 2"

        )

        self.assertEqual(

            engine.build_context(result),

            (
                "[Source 1]\n"
                "Filename: notes.txt\n"
                "Page: 2\n"
                "Content:\n"
                "Passage 1"
            )

        )

        self.assertEqual(
            engine.build_context([]),
            ""
        )

    # =====================================
    # TEST 17 - HISTORICAL EVIDENCE
    # PRESERVATION AFTER DOCUMENT DELETION
    # =====================================

    async def test_saved_evidence_survives_deletion(self):

        doc = self.save(item())

        engine = self.engine()

        hits = await engine.search(
            self.a,
            "question"
        )

        source = dict(

            engine.get_sources(hits)[0],

            evidence_id=1,

            quote=hits[0].text

        )

        metadata = {

            "execution_mode": "document",

            "sources": [source]

        }

        self.store.save_turn(

            self.a,

            "question",

            "Passage 1",

            metadata

        )

        self.assertTrue(

            self.vectors.delete_document(
                self.a,
                doc
            )

        )

        # Reopen the SQLite database.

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

        # Historical citations must survive.

        self.assertEqual(

            history[1]["metadata"]["sources"],

            [source]

        )

        # Document answers must stay isolated
        # from normal AI conversation context.

        self.assertEqual(

            reopened.get_recent_messages(
                self.a
            ),

            []

        )

        # Deleted documents must no longer
        # produce retrieval results.

        self.assertEqual(

            await engine.search(
                self.a,
                "question"
            ),

            []

        )


# =========================================
# RUN TESTS
# =========================================

if __name__ == "__main__":

    unittest.main(verbosity=2)