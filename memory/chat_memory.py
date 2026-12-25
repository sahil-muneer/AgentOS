import json
import re
from datetime import datetime

from core.config import HISTORY_FILE, MAX_HISTORY


class ChatMemory:

    def __init__(self):
        self.history = self.load_history()

    def load_history(self):
        if not HISTORY_FILE.exists():
            return []

        with open(
            HISTORY_FILE, "r", encoding="utf-8"
        ) as file:
            return json.load(file)

    def save_history(self):
        with open(
            HISTORY_FILE, "w", encoding="utf-8"
        ) as file:
            json.dump(
                self.history,
                file,
                indent=4,
                ensure_ascii=False
            )

    def add_message(self, role, content):
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }

        self.history.append(message)
        self.save_history()

    def get_user_facts(self):
        facts = {}

        for message in self.history:

            if message["role"] != "user":
                continue

            content = message["content"]

            name = re.search(
                r"\bmy name is\s+([a-zA-Z]+"
                r"(?:\s+[a-zA-Z]+)*?)"
                r"(?=\s+and\b|[.,!?]|$)",
                content,
                re.IGNORECASE
            )

            if name:
                facts["Name"] = name.group(1).strip()

            language = re.search(
                r"\bmy favou?rite programming "
                r"language is\s+([^\n.,!?]+)",
                content,
                re.IGNORECASE
            )

            if language:
                facts["Favourite programming language"] = (
                    language.group(1).strip()
                )

        return facts

    def get_recent_messages(self):
        messages = []

        facts = self.get_user_facts()

        if facts:
            fact_text = "\n".join(
                f"{key}: {value}"
                for key, value in facts.items()
            )

            messages.append({
                "role": "system",
                "content": (
                    "Previously stated user facts:\n"
                    + fact_text
                    + "\nUse these facts when relevant."
                )
            })

        recent = self.history[-MAX_HISTORY:]

        for message in recent:
            messages.append({
                "role": message["role"],
                "content": message["content"][:600]
            })

        return messages

    def get_history(self):
        return self.history

    def clear_memory(self):
        self.history = []
        self.save_history()

    def count_messages(self):
        return len(self.history)