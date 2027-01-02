"""
AgentOS v0.8.0
RAG Engine Regression Tests

Developer: Sahil Muneer Nowsheri
"""

import unittest

from types import SimpleNamespace

from documents.rag_engine import (
    RAGEngine,
    BOUNDARY,
    CGPA,
    LANGUAGES
)


# =========================================
# MOCK RETRIEVAL ENGINE
# =========================================

class MockRetrieval:

    def __init__(self, hits):

        self.hits = hits

    async def search(self, conversation_id, question):

        return self.hits

    def get_sources(self, hits):

        return [

            {
                "source_id": index,
                "document_id": hit.document_id,
                "filename": hit.filename,
                "page_number": hit.page_number,
                "chunk_id": hit.chunk_id,
                "similarity": hit.similarity
            }

            for index, hit in enumerate(hits, 1)

        ]


# =========================================
# MOCK LANGUAGE MODEL
# =========================================

class MockLLM:

    def __init__(self, responses):

        self.responses = iter(responses)

        self.calls = 0

    async def stream(self, messages):

        self.calls += 1

        yield next(self.responses)


# =========================================
# TEST DOCUMENT FACTORY
# =========================================

def make_hit(
    text,
    chunk_id=1,
    page_number=1,
    document_id="test-document"
):

    return SimpleNamespace(

        document_id=document_id,

        filename="test.pdf",

        page_number=page_number,

        chunk_id=chunk_id,

        similarity=0.85,

        text=text

    )


# =========================================
# EVIDENCE PROCESSING TESTS
# =========================================

class TestEvidenceProcessing(unittest.TestCase):

    def test_pdf_separators(self):

        for code in [0xF076, 0xF0B7, 0x2756]:

            with self.subTest(code=code):

                text = "Hello" + chr(code) + "World"

                self.assertEqual(
                    BOUNDARY.split(text),
                    ["Hello", "World"]
                )

    def test_duplicate_evidence(self):

        hits = [

            make_hit("Python programming.", 1),

            make_hit("Python programming.", 2)

        ]

        evidence = RAGEngine._evidence(hits)

        self.assertEqual(len(evidence), 1)

    def test_overlapping_beginning(self):

        hits = [

            make_hit(
                "Developed a dashboard to manage "
                "low-latency incident tracking.",
                1
            ),

            make_hit(
                "to manage low-latency incident tracking.",
                2
            )

        ]

        evidence = RAGEngine._evidence(hits)

        self.assertEqual(len(evidence), 1)

        self.assertIn(
            "Developed a dashboard",
            evidence[1][1]
        )

    def test_overlapping_ending(self):

        hits = [

            make_hit(
                "Implemented a real time monitoring "
                "system for industrial",
                1
            ),

            make_hit(
                "Implemented a real time monitoring "
                "system for industrial equipment.",
                2
            )

        ]

        evidence = RAGEngine._evidence(hits)

        self.assertEqual(len(evidence), 1)

        self.assertIn(
            "equipment.",
            evidence[1][1]
        )

    def test_different_documents_preserved(self):

        hits = [

            make_hit(
                "Python programming.",
                document_id="document-a"
            ),

            make_hit(
                "Python programming.",
                document_id="document-b"
            )

        ]

        evidence = RAGEngine._evidence(hits)

        self.assertEqual(len(evidence), 2)

    def test_different_pages_preserved(self):

        hits = [

            make_hit(
                "Python programming.",
                page_number=1
            ),

            make_hit(
                "Python programming.",
                page_number=2
            )

        ]

        evidence = RAGEngine._evidence(hits)

        self.assertEqual(len(evidence), 2)

    def test_empty_evidence(self):

        self.assertEqual(
            RAGEngine._evidence([]),
            {}
        )


# =========================================
# EVIDENCE VALIDATION TESTS
# =========================================

class TestEvidenceValidation(unittest.TestCase):

    def setUp(self):

        self.evidence = {

            1: (1, "Python"),

            2: (1, "Java")

        }

    def test_valid_ids(self):

        result = RAGEngine._validate(
            "[1, 2]",
            self.evidence
        )

        self.assertEqual(result, [1, 2])

    def test_duplicate_ids(self):

        result = RAGEngine._validate(
            "[1, 1, 2, 2]",
            self.evidence
        )

        self.assertEqual(result, [1, 2])

    def test_numeric_string_ids(self):

        result = RAGEngine._validate(
            '["1", "2"]',
            self.evidence
        )

        self.assertEqual(result, [1, 2])

    def test_invalid_id(self):

        with self.assertRaises(ValueError):

            RAGEngine._validate(
                "[999]",
                self.evidence
            )

    def test_boolean_rejected(self):

        with self.assertRaises(ValueError):

            RAGEngine._validate(
                "[true]",
                self.evidence
            )

    def test_invalid_json(self):

        with self.assertRaises(ValueError):

            RAGEngine._validate(
                "invalid json",
                self.evidence
            )

    def test_empty_selection(self):

        result = RAGEngine._validate(
            "[]",
            self.evidence
        )

        self.assertEqual(result, [])

    def test_generated_claim_rejected(self):

        with self.assertRaises(ValueError):

            RAGEngine._validate(
                '[{"answer":"Invented information"}]',
                self.evidence
            )

    def test_markdown_json_fences(self):

        result = RAGEngine._validate(
            "```json\n[1, 2]\n```",
            self.evidence
        )

        self.assertEqual(result, [1, 2])


# =========================================
# QUESTION INTENT TESTS
# =========================================

class TestQuestionIntent(unittest.TestCase):

    def test_cgpa_intent(self):

        self.assertEqual(

            RAGEngine._intent(
                "What is the candidate's CGPA?"
            ),

            "cgpa"

        )

    def test_languages_intent(self):

        self.assertEqual(

            RAGEngine._intent(
                "What programming languages "
                "does the candidate know?"
            ),

            "languages"

        )

    def test_projects_intent(self):

        self.assertEqual(

            RAGEngine._intent(
                "What projects has the candidate worked on?"
            ),

            "projects"

        )

    def test_detailed_projects_intent(self):

        self.assertEqual(

            RAGEngine._intent(
                "Explain the candidate's projects in detail."
            ),

            "general"

        )

    def test_general_intent(self):

        self.assertEqual(

            RAGEngine._intent(
                "What is quantum computing?"
            ),

            "general"

        )

    def test_curly_apostrophe(self):

        self.assertEqual(

            RAGEngine._intent(
                "What is the candidate\u2019s CGPA?"
            ),

            "cgpa"

        )


# =========================================
# FACTUAL EXTRACTION TESTS
# =========================================

class TestFactualExtraction(unittest.TestCase):

    def test_cgpa_pattern(self):

        match = CGPA.search(
            "Education qualification (CGPA: 8.75)"
        )

        self.assertIsNotNone(match)

        self.assertEqual(
            match.group(),
            "CGPA: 8.75"
        )

    def test_language_pattern(self):

        match = LANGUAGES.match(
            "Programming Languages: Rust, Go"
        )

        self.assertIsNotNone(match)

    def test_project_title(self):

        self.assertTrue(

            RAGEngine._title_like(
                "Smart Energy Monitoring System"
            )

        )

    def test_project_description(self):

        self.assertFalse(

            RAGEngine._title_like(
                "Developed an energy monitoring dashboard."
            )

        )


# =========================================
# ASYNCHRONOUS RAG ENGINE TESTS
# =========================================

class TestRAGEngine(unittest.IsolatedAsyncioTestCase):

    async def test_no_matching_passage(self):

        engine = RAGEngine(
            MockRetrieval([]),
            MockLLM([])
        )

        result = await engine.answer(
            "conversation-1",
            "What is the salary?"
        )

        self.assertEqual(
            result["status"],
            "no_match"
        )

        self.assertEqual(
            result["sources"],
            []
        )

    async def test_direct_cgpa_answer(self):

        hits = [

            make_hit(
                "University of Technology (CGPA: 9.12)"
            )

        ]

        llm = MockLLM([])

        engine = RAGEngine(
            MockRetrieval(hits),
            llm
        )

        result = await engine.answer(
            "conversation-1",
            "What is the candidate's CGPA?"
        )

        self.assertEqual(result["status"], "ok")

        self.assertIn("9.12", result["response"])

        self.assertEqual(len(result["sources"]), 1)

        self.assertEqual(llm.calls, 0)

    async def test_direct_language_answer(self):

        hits = [

            make_hit(
                "Programming Languages: Rust, Go"
                "\u2756 Core Computer Science: Algorithms"
            )

        ]

        llm = MockLLM([])

        engine = RAGEngine(
            MockRetrieval(hits),
            llm
        )

        result = await engine.answer(
            "conversation-1",
            "What programming languages "
            "does the candidate know?"
        )

        self.assertEqual(result["status"], "ok")

        self.assertIn("Rust", result["response"])

        self.assertIn("Go", result["response"])

        self.assertNotIn(
            "Algorithms",
            result["response"]
        )

        self.assertEqual(llm.calls, 0)

    async def test_project_extraction(self):

        hits = [

            make_hit(
                "ACADEMIC PROJECTS "
                "\uF076 Smart Energy Monitor "
                "\uF0B7 Developed an energy dashboard. "
                "\uF076 Automated Irrigation System "
                "\uF0B7 Designed a moisture sensor."
            )

        ]

        llm = MockLLM([])

        engine = RAGEngine(
            MockRetrieval(hits),
            llm
        )

        result = await engine.answer(
            "conversation-1",
            "What projects has the candidate worked on?"
        )

        self.assertEqual(result["status"], "ok")

        self.assertIn(
            "Smart Energy Monitor",
            result["response"]
        )

        self.assertIn(
            "Automated Irrigation System",
            result["response"]
        )

        self.assertNotIn(
            "Developed an energy dashboard",
            result["response"]
        )

        self.assertEqual(len(result["sources"]), 2)

        self.assertEqual(llm.calls, 0)

    async def test_invalid_model_response(self):

        engine = RAGEngine(

            MockRetrieval([
                make_hit("Python programming.")
            ]),

            MockLLM([
                "[999]",
                "[999]"
            ])

        )

        result = await engine.answer(
            "conversation-1",
            "Explain Python."
        )

        self.assertEqual(
            result["status"],
            "invalid_output"
        )

    async def test_automatic_retry(self):

        llm = MockLLM([
            "invalid json",
            "[1]"
        ])

        engine = RAGEngine(

            MockRetrieval([
                make_hit("Python programming.")
            ]),

            llm

        )

        result = await engine.answer(
            "conversation-1",
            "Explain Python."
        )

        self.assertEqual(result["status"], "ok")

        self.assertEqual(llm.calls, 2)

    async def test_insufficient_evidence(self):

        engine = RAGEngine(

            MockRetrieval([
                make_hit("Python programming.")
            ]),

            MockLLM([
                "[]",
                "[]"
            ])

        )

        result = await engine.answer(
            "conversation-1",
            "What is the expected salary?"
        )

        self.assertEqual(
            result["status"],
            "insufficient"
        )

        self.assertEqual(result["sources"], [])

    async def test_source_preservation(self):

        original_text = "Python is a programming language."

        engine = RAGEngine(

            MockRetrieval([
                make_hit(original_text)
            ]),

            MockLLM(["[1]"])

        )

        result = await engine.answer(
            "conversation-1",
            "What is Python?"
        )

        source = result["sources"][0]

        self.assertEqual(source["quote"], original_text)

        self.assertEqual(source["filename"], "test.pdf")

        self.assertEqual(source["page_number"], 1)

        self.assertEqual(source["evidence_id"], 1)

    async def test_empty_question(self):

        engine = RAGEngine(
            MockRetrieval([]),
            MockLLM([])
        )

        with self.assertRaises(ValueError):

            await engine.answer(
                "conversation-1",
                ""
            )

    async def test_missing_conversation(self):

        engine = RAGEngine(
            MockRetrieval([]),
            MockLLM([])
        )

        with self.assertRaises(ValueError):

            await engine.answer(
                "",
                "What is Python?"
            )


# =========================================
# RUN TESTS
# =========================================

if __name__ == "__main__":

    unittest.main(verbosity=2)