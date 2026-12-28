"""
AgentOS - Memory Isolation Regression Tests

Tests the real AgentRouter and BaseAgent
without requiring Ollama inference.
"""

import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from core.agent_service import AgentService
from core.llm import LLMEngine
from memory.conversation_store import ConversationStore


class MemoryIsolationTests(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        database_path = (

            Path(self.temp_dir.name)

            / "isolation_test.db"

        )

        self.store = ConversationStore(
            database_path
        )

        self.service = AgentService(
            store=self.store
        )

        self.chat_a = self.service.create_conversation(
            "Python Preparation"
        )

        self.chat_b = self.service.create_conversation(
            "Japan Mission"
        )

        self.store.save_turn(

            self.chat_a["id"],

            "My name is Sahil and my favourite "
            "programming language is Python",

            "Nice to meet you."

        )

    def tearDown(self):

        self.temp_dir.cleanup()

    # TEST 1
    # Existing conversation recalls correct facts.

    def test_existing_chat_recall(self):

        result = self.service.process_request(

            "What is my name and my favourite programming language?",

            self.chat_a["id"]

        )

        self.assertTrue(result["success"])

        self.assertIn(
            "Sahil",
            result["response"]
        )

        self.assertIn(
            "Python",
            result["response"]
        )

    # TEST 2
    # New conversation must not inherit facts.

    def test_new_chat_isolation(self):

        result = self.service.process_request(

            "What is my name and my favourite programming language?",

            self.chat_b["id"]

        )

        self.assertTrue(result["success"])

        self.assertNotIn(
            "Sahil",
            result["response"]
        )

        self.assertNotIn(
            "Python",
            result["response"]
        )

        self.assertIn(
            "don't have",
            result["response"]
        )

    # TEST 3
    # Different conversations store different facts.

    def test_independent_user_facts(self):

        self.store.save_turn(

            self.chat_b["id"],

            "My name is Alex and my favourite "
            "programming language is Java",

            "Nice to meet you."

        )

        result_a = self.service.process_request(

            "What is my name?",

            self.chat_a["id"]

        )

        result_b = self.service.process_request(

            "What is my name?",

            self.chat_b["id"]

        )

        self.assertTrue(result_a["success"])
        self.assertTrue(result_b["success"])

        self.assertIn(
            "Sahil",
            result_a["response"]
        )

        self.assertIn(
            "Alex",
            result_b["response"]
        )

        self.assertNotIn(
            "Sahil",
            result_b["response"]
        )

    # TEST 4
    # Direct memory questions bypass Ollama.

    def test_memory_bypasses_llm(self):

        with patch.object(

            LLMEngine,

            "generate",

            side_effect=AssertionError(
                "LLM should not be called."
            )

        ) as mock_generate:

            result = self.service.process_request(

                "What is my name?",

                self.chat_a["id"]

            )

            self.assertTrue(result["success"])

            self.assertEqual(

                result["model"],

                "AgentOS Memory Engine"

            )

            mock_generate.assert_not_called()

    # TEST 5
    # Empty conversation also bypasses Ollama.

    def test_empty_memory_bypasses_llm(self):

        with patch.object(

            LLMEngine,

            "generate",

            side_effect=AssertionError(
                "Unexpected LLM call."
            )

        ) as mock_generate:

            result = self.service.process_request(

                "What is my name?",

                self.chat_b["id"]

            )

            self.assertTrue(result["success"])

            self.assertIn(
                "don't know",
                result["response"]
            )

            mock_generate.assert_not_called()

    # TEST 6
    # Legacy JSON facts must not leak into SQLite chats.

    def test_legacy_memory_isolation(self):

        fake_legacy_history = [

            {

                "role": "user",

                "content": "My name is LegacyUser"

            }

        ]

        with patch(

            "memory.chat_memory.ChatMemory.load_history",

            return_value=fake_legacy_history

        ):

            result = self.service.process_request(

                "What is my name?",

                self.chat_b["id"]

            )

            self.assertTrue(result["success"])

            self.assertNotIn(
                "LegacyUser",
                result["response"]
            )

            self.assertIn(
                "don't know",
                result["response"]
            )

    # TEST 7
    # Ordinary AI prompts must not receive
    # unrelated personal facts.

    def test_normal_prompt_isolation(self):

        captured_messages = []

        def fake_generate(messages):

            captured_messages.append(messages)

            return {

                "success": True,

                "response": "general",

                "model": "test-model",

                "response_time": 0.01

            }

        with patch.object(

            LLMEngine,

            "generate",

            side_effect=fake_generate

        ):

            result = self.service.process_request(

                "Hello, introduce yourself.",

                self.chat_b["id"]

            )

            self.assertTrue(result["success"])

            self.assertGreaterEqual(
                len(captured_messages),
                2
            )

            combined = str(captured_messages)

            self.assertNotIn(
                "Favourite programming language: Python",
                combined
            )

            self.assertNotIn(
                "Name: Sahil",
                combined
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)