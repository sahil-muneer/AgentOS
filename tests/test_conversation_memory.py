"""
AgentOS - Conversation Memory Tests
"""

import tempfile
import unittest

from pathlib import Path

from memory.chat_memory import ChatMemory
from memory.conversation_store import ConversationStore


class ConversationMemoryTests(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.database_path = (
            Path(self.temp_dir.name)
            / "test_agentos.db"
        )

        self.store = ConversationStore(
            self.database_path
        )

        self.chat_a = self.store.create_conversation()

        self.chat_b = self.store.create_conversation()

        self.memory_a = ChatMemory(
            self.chat_a["id"],
            self.store
        )

        self.memory_b = ChatMemory(
            self.chat_b["id"],
            self.store
        )

    def tearDown(self):

        self.temp_dir.cleanup()

    # TEST 1

    def test_conversation_creation(self):

        self.assertEqual(
            self.store.count_conversations(),
            2
        )

    # TEST 2

    def test_message_storage(self):

        self.memory_a.save_turn(
            "Hello",
            "Hello Sahil!"
        )

        self.assertEqual(
            self.memory_a.count_messages(),
            2
        )

    # TEST 3

    def test_conversation_isolation(self):

        self.memory_a.save_turn(
            "My name is Sahil",
            "Nice to meet you!"
        )

        self.assertEqual(
            self.memory_b.count_messages(),
            0
        )

        self.assertEqual(
            self.memory_b.get_history(),
            []
        )

    # TEST 4

    def test_user_fact_extraction(self):

        self.memory_a.save_turn(
            "My name is Sahil",
            "Hello Sahil!"
        )

        facts = self.memory_a.get_user_facts()

        self.assertEqual(
            facts.get("Name"),
            "Sahil"
        )

    # TEST 5

    def test_fact_isolation(self):

        self.memory_a.save_turn(
            "My name is Sahil",
            "Hello Sahil!"
        )

        self.memory_b.save_turn(
            "My name is Alex",
            "Hello Alex!"
        )

        self.assertEqual(
            self.memory_a.get_user_facts()["Name"],
            "Sahil"
        )

        self.assertEqual(
            self.memory_b.get_user_facts()["Name"],
            "Alex"
        )

    # TEST 6

    def test_persistent_memory(self):

        self.memory_a.save_turn(
            "My favourite programming language is Python",
            "Python is a great language."
        )

        reopened_store = ConversationStore(
            self.database_path
        )

        reopened_memory = ChatMemory(
            self.chat_a["id"],
            reopened_store
        )

        self.assertEqual(
            reopened_memory.count_messages(),
            2
        )

        self.assertEqual(

            reopened_memory.get_user_facts().get(
                "Favourite programming language"
            ),

            "Python"

        )

    # TEST 7

    def test_automatic_title(self):

        self.memory_a.save_turn(
            "Explain Python programming",
            "Python is a programming language."
        )

        conversation = self.store.get_conversation(
            self.chat_a["id"]
        )

        self.assertEqual(
            conversation["title"],
            "Explain Python programming"
        )

    # TEST 8

    def test_rename_conversation(self):

        result = self.store.rename_conversation(
            self.chat_a["id"],
            "Python Preparation"
        )

        self.assertTrue(result)

        conversation = self.store.get_conversation(
            self.chat_a["id"]
        )

        self.assertEqual(
            conversation["title"],
            "Python Preparation"
        )

    # TEST 9

    def test_delete_conversation(self):

        self.memory_a.save_turn(
            "Hello",
            "Hi!"
        )

        self.store.delete_conversation(
            self.chat_a["id"]
        )

        self.assertFalse(
            self.store.conversation_exists(
                self.chat_a["id"]
            )
        )

        self.assertEqual(
            self.store.count_messages(
                self.chat_a["id"]
            ),
            0
        )

    # TEST 10

    def test_private_tool_protection(self):

        result = self.memory_a.save_turn(

            "Read file private.txt",

            "Private information",

            {
                "execution_mode": "tool",
                "tool": "file_reader"
            }

        )

        self.assertFalse(result)

        self.assertEqual(
            self.memory_a.count_messages(),
            0
        )

    # TEST 11

    def test_calculator_memory(self):

        result = self.memory_a.save_turn(

            "Calculate 250 * 4",

            "1000",

            {
                "execution_mode": "tool",
                "tool": "calculator"
            }

        )

        self.assertTrue(result)

        self.assertEqual(
            self.memory_a.count_messages(),
            2
        )

    # TEST 12

    def test_invalid_conversation(self):

        with self.assertRaises(ValueError):

            ChatMemory(
                "invalid-conversation-id",
                self.store
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)