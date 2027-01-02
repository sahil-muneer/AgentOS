"""
AgentOS v0.8.0
Document Processing Regression Tests

Developer: Sahil Muneer Nowsheri
"""

import unittest

from io import BytesIO
from unittest.mock import Mock, patch

import httpx

from pypdf import PdfWriter

from documents.document_reader import (
    DocumentReader,
    DocumentError,
    MAX_FILE_SIZE,
    MAX_PDF_PAGES,
    MAX_TEXT_CHARACTERS,
)

from documents.document_chunker import (
    DocumentChunker
)

from documents.embedding_engine import (
    EmbeddingEngine,
    EmbeddingError
)


# =========================================
# DOCUMENT READING HELPER
# =========================================

def read(data, name="sample.txt"):

    return DocumentReader().extract(
        name,
        data
    )


# =========================================
# DOCUMENT READER TESTS
# =========================================

class TestReader(unittest.TestCase):

    def test_text(self):

        data = (
            "  café  \r\nPython\rJava "
        ).encode("utf-8-sig")

        doc = read(
            data,
            r"C:\uploads\notes.TXT"
        )

        self.assertEqual(
            doc.filename,
            "notes.TXT"
        )

        self.assertEqual(
            doc.file_type,
            "txt"
        )

        self.assertEqual(
            doc.file_size,
            len(data)
        )

        self.assertEqual(
            doc.full_text,
            "café\nPython\nJava"
        )

        self.assertEqual(
            doc.total_words,
            3
        )

        self.assertEqual(
            doc.total_characters,
            len(doc.full_text)
        )

    def test_invalid_uploads(self):

        cases = [

            (" ", b"hello"),

            ("a.exe", b"hello"),

            ("a.txt", b""),

            ("a.txt", b" \n"),

            ("a.txt", b"\xff"),

            ("a.txt", b"a\x00b"),

            ("a.pdf", b"not a PDF"),

        ]

        for name, data in cases:

            with self.subTest(
                name=name,
                data=data
            ):

                with self.assertRaises(
                    DocumentError
                ):

                    read(data, name)

    def test_size_limit(self):

        with self.assertRaisesRegex(
            DocumentError,
            "size limit"
        ):

            read(
                b"x" * (MAX_FILE_SIZE + 1)
            )

    def test_text_limit(self):

        data = b"x" * MAX_TEXT_CHARACTERS

        self.assertEqual(
            read(data).total_characters,
            len(data)
        )

        with self.assertRaisesRegex(
            DocumentError,
            "character limit"
        ):

            read(data + b"x")

    def test_blank_and_encrypted_pdf(self):

        writer = PdfWriter()

        writer.add_blank_page(
            width=100,
            height=100
        )

        for encrypted in (False, True):

            with self.subTest(
                encrypted=encrypted
            ):

                if encrypted:

                    writer.encrypt("test-only")

                stream = BytesIO()

                writer.write(stream)

                reason = (
                    "Encrypted"
                    if encrypted
                    else "No readable"
                )

                with self.assertRaisesRegex(
                    DocumentError,
                    reason
                ):

                    read(
                        stream.getvalue(),
                        "a.pdf"
                    )

    @patch("documents.document_reader.PdfReader")
    def test_pdf_page_limit(self, pdf):

        pdf.return_value.is_encrypted = False

        pdf.return_value.pages = (
            [None] * (MAX_PDF_PAGES + 1)
        )

        with self.assertRaisesRegex(
            DocumentError,
            "page limit"
        ):

            read(
                b"%PDF-test",
                "a.pdf"
            )

    @patch("documents.document_reader.PdfReader")
    def test_pdf_page_numbers(self, pdf):

        pdf.return_value.is_encrypted = False

        pdf.return_value.pages = [

            Mock(
                extract_text=Mock(
                    return_value=text
                )
            )

            for text in [
                "Alpha",
                None,
                "Beta"
            ]

        ]

        doc = read(
            b"%PDF-test",
            "a.pdf"
        )

        self.assertEqual(
            doc.total_pages,
            3
        )

        self.assertEqual(
            doc.full_text,
            "Alpha\n\nBeta"
        )

        chunks = DocumentChunker().chunk_document(
            doc
        )

        self.assertEqual(

            [
                (
                    c.chunk_id,
                    c.page_number,
                    c.start_word
                )
                for c in chunks
            ],

            [
                (1, 1, 0),
                (2, 3, 0)
            ]

        )


# =========================================
# DOCUMENT CHUNKER TESTS
# =========================================

class TestChunker(unittest.TestCase):

    def test_invalid_settings(self):

        cases = [

            (0, 0),

            (True, 0),

            (3, -1),

            (3, 3),

            (3, False),

        ]

        for size, overlap in cases:

            with self.subTest(
                size=size,
                overlap=overlap
            ):

                with self.assertRaises(
                    ValueError
                ):

                    DocumentChunker(
                        size,
                        overlap
                    )

    def test_overlap(self):

        engine = DocumentChunker(
            chunk_size=3,
            overlap=1
        )

        chunks = engine.chunk_document(
            read(b"a b c d e f")
        )

        self.assertEqual(

            [c.text for c in chunks],

            [
                "a b c",
                "c d e",
                "e f"
            ]

        )

        self.assertEqual(

            [
                (
                    c.start_word,
                    c.end_word
                )
                for c in chunks
            ],

            [
                (0, 3),
                (2, 5),
                (4, 6)
            ]

        )

        self.assertTrue(

            all(
                c.filename == "sample.txt"
                for c in chunks
            )

        )

        stats = engine.get_statistics(
            chunks
        )

        self.assertEqual(
            stats["total_words_with_overlap"],
            8
        )

        self.assertEqual(
            stats["average_chunk_words"],
            2.67
        )

    def test_exact_boundary(self):

        engine = DocumentChunker(
            chunk_size=2,
            overlap=0
        )

        chunks = engine.chunk_document(
            read(b"a b c d")
        )

        self.assertEqual(

            [c.text for c in chunks],

            [
                "a b",
                "c d"
            ]

        )

        self.assertEqual(
            engine.get_statistics(
                []
            )["total_chunks"],
            0
        )


# =========================================
# EMBEDDING ENGINE TESTS
# =========================================

class TestEmbeddings(
    unittest.IsolatedAsyncioTestCase
):

    def setUp(self):

        self.engine = EmbeddingEngine(
            batch_size=2
        )

        # Prevent real Ollama requests.

        client = patch(
            "documents.embedding_engine.httpx.AsyncClient"
        )

        self.addCleanup(client.stop)

        self.post = (
            client.start()
            .return_value
            .__aenter__
            .return_value
            .post
        )

    def test_cosine(self):

        cases = [

            ([2, 0], 1),

            ([0, 1], 0),

            ([-1, 0], -1),

        ]

        for vector, expected in cases:

            self.assertAlmostEqual(

                self.engine.cosine_similarity(
                    [1, 0],
                    vector
                ),

                expected

            )

        with self.assertRaises(ValueError):

            self.engine.cosine_similarity(
                [1],
                [1, 2]
            )

    def test_invalid_vectors(self):

        vectors = [

            [],

            [0, 0],

            [True],

            ["1"],

            [float("nan")],

            [float("inf")],

        ]

        for vector in vectors:

            with self.subTest(
                vector=vector
            ):

                with self.assertRaises(
                    EmbeddingError
                ):

                    self.engine.cosine_similarity(
                        vector,
                        [1]
                    )

    async def test_empty_inputs(self):

        self.assertEqual(

            await self.engine.embed_chunks([]),

            []

        )

        with self.assertRaises(
            EmbeddingError
        ):

            await self.engine.embed_query(
                "  "
            )

        self.post.assert_not_awaited()

    async def test_query(self):

        self.post.return_value = Mock(

            json=Mock(

                return_value={
                    "embeddings": [
                        [1, 2]
                    ]
                }

            )

        )

        result = await self.engine.embed_query(
            "  weather  "
        )

        self.assertEqual(
            result,
            (1.0, 2.0)
        )

        self.post.assert_awaited_once_with(

            self.engine.endpoint,

            json={

                "model": self.engine.model,

                "input": [
                    "search_query: weather"
                ],

                "truncate": False

            }

        )

    async def test_batches(self):

        chunks = DocumentChunker(
            chunk_size=1,
            overlap=0
        ).chunk_document(
            read(b"a b c")
        )

        self.post.side_effect = [

            Mock(

                json=Mock(

                    return_value={
                        "embeddings": batch
                    }

                )

            )

            for batch in [

                [
                    [1, 0],
                    [0, 1]
                ],

                [
                    [1, 1]
                ]

            ]

        ]

        result = await self.engine.embed_chunks(
            chunks
        )

        self.assertEqual(

            [r.chunk for r in result],

            chunks

        )

        self.assertEqual(

            [r.embedding for r in result],

            [
                (1, 0),
                (0, 1),
                (1, 1)
            ]

        )

        self.assertEqual(

            [
                call.kwargs["json"]["input"]
                for call in self.post.await_args_list
            ],

            [

                [
                    "search_document: a",
                    "search_document: b"
                ],

                [
                    "search_document: c"
                ]

            ]

        )

    async def test_bad_responses(self):

        cases = [

            None,

            {},

            {
                "embeddings": []
            },

            {
                "embeddings": [
                    [0, 0]
                ]
            },

        ]

        for data in cases:

            with self.subTest(data=data):

                self.post.return_value = Mock(

                    json=Mock(
                        return_value=data
                    )

                )

                with self.assertRaises(
                    EmbeddingError
                ):

                    await self.engine.embed_query(
                        "weather"
                    )

    async def test_dimension_change(self):

        chunks = DocumentChunker(
            chunk_size=1,
            overlap=0
        ).chunk_document(
            read(b"a b c")
        )

        self.post.side_effect = [

            Mock(

                json=Mock(

                    return_value={
                        "embeddings": batch
                    }

                )

            )

            for batch in [

                [
                    [1],
                    [2]
                ],

                [
                    [1, 2]
                ]

            ]

        ]

        with self.assertRaisesRegex(
            EmbeddingError,
            "dimensions"
        ):

            await self.engine.embed_chunks(
                chunks
            )

    async def test_network_errors(self):

        errors = [

            httpx.ConnectError("offline"),

            httpx.ReadTimeout("slow"),

        ]

        for error in errors:

            with self.subTest(
                error=type(error).__name__
            ):

                self.post.side_effect = error

                with self.assertRaises(
                    EmbeddingError
                ):

                    await self.engine.embed_query(
                        "weather"
                    )


# =========================================
# RUN TESTS
# =========================================

if __name__ == "__main__":

    unittest.main(verbosity=2)