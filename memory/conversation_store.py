"""
AgentOS - SQLite Conversation Management
Developed by Sahil Muneer Nowsheri
"""

import sqlite3
import uuid
import json

from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager
from threading import RLock


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

DATABASE_FILE = DATA_DIR / "agentos.db"


class ConversationStore:

    def __init__(self, database_path=None):

        self.database_path = Path(
            database_path or DATABASE_FILE
        )

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._lock = RLock()

        self.initialize_database()

    # ==========================================
    # DATABASE CONNECTION
    # ==========================================

    @contextmanager
    def connection(self):

        conn = sqlite3.connect(
            self.database_path,
            timeout=15
        )

        conn.row_factory = sqlite3.Row

        try:

            conn.execute(
                "PRAGMA foreign_keys = ON"
            )

            yield conn

            conn.commit()

        except Exception:

            conn.rollback()

            raise

        finally:

            conn.close()

    # ==========================================
    # TIMESTAMP
    # ==========================================

    @staticmethod
    def current_time():

        return datetime.now(
            timezone.utc
        ).isoformat()

    # ==========================================
    # INITIALIZE DATABASE
    # ==========================================

    def initialize_database(self):

        with self._lock:

            with self.connection() as conn:

                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS conversations (

                        id TEXT PRIMARY KEY,

                        title TEXT NOT NULL,

                        created_at TEXT NOT NULL,

                        updated_at TEXT NOT NULL

                    )
                    """
                )

                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS messages (

                        id INTEGER PRIMARY KEY AUTOINCREMENT,

                        conversation_id TEXT NOT NULL,

                        role TEXT NOT NULL
                        CHECK(role IN ('user', 'assistant')),

                        content TEXT NOT NULL,

                        metadata TEXT NOT NULL DEFAULT '{}',

                        timestamp TEXT NOT NULL,

                        FOREIGN KEY (conversation_id)

                        REFERENCES conversations(id)

                        ON DELETE CASCADE

                    )
                    """
                )

                conn.execute(
                    """
                    CREATE INDEX IF NOT EXISTS
                    idx_messages_conversation

                    ON messages (
                        conversation_id,
                        id
                    )
                    """
                )

                conn.execute(
                    """
                    CREATE INDEX IF NOT EXISTS
                    idx_conversations_updated

                    ON conversations (
                        updated_at DESC
                    )
                    """
                )

    # ==========================================
    # GENERATE CONVERSATION TITLE
    # ==========================================

    @staticmethod
    def generate_title(message):

        if not isinstance(message, str):

            return "New Chat"

        title = " ".join(
            message.strip().split()
        )

        if not title:

            return "New Chat"

        if len(title) > 50:

            title = title[:47].rstrip() + "..."

        return title

    # ==========================================
    # CREATE CONVERSATION
    # ==========================================

    def create_conversation(
        self,
        title="New Chat"
    ):

        with self._lock:

            if not isinstance(title, str):

                raise ValueError(
                    "Title must be a string."
                )

            title = title.strip() or "New Chat"

            title = title[:100]

            conversation_id = str(
                uuid.uuid4()
            )

            now = self.current_time()

            with self.connection() as conn:

                conn.execute(
                    """
                    INSERT INTO conversations (
                        id,
                        title,
                        created_at,
                        updated_at
                    )

                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        conversation_id,
                        title,
                        now,
                        now
                    )
                )

            return {
                "id": conversation_id,
                "title": title,
                "created_at": now,
                "updated_at": now,
                "message_count": 0
            }

    # ==========================================
    # LIST ALL CONVERSATIONS
    # ==========================================

    def list_conversations(self):

        with self._lock:

            with self.connection() as conn:

                rows = conn.execute(
                    """
                    SELECT

                        c.id,

                        c.title,

                        c.created_at,

                        c.updated_at,

                        COUNT(m.id) AS message_count

                    FROM conversations AS c

                    LEFT JOIN messages AS m

                    ON c.id = m.conversation_id

                    GROUP BY c.id

                    ORDER BY c.updated_at DESC
                    """
                ).fetchall()

                return [
                    dict(row)
                    for row in rows
                ]

    # ==========================================
    # GET SINGLE CONVERSATION
    # ==========================================

    def get_conversation(self, conversation_id):

        with self._lock:

            with self.connection() as conn:

                row = conn.execute(
                    """
                    SELECT

                        c.id,

                        c.title,

                        c.created_at,

                        c.updated_at,

                        COUNT(m.id) AS message_count

                    FROM conversations AS c

                    LEFT JOIN messages AS m

                    ON c.id = m.conversation_id

                    WHERE c.id = ?

                    GROUP BY c.id
                    """,
                    (conversation_id,)
                ).fetchone()

                if row is None:

                    return None

                return dict(row)

    # ==========================================
    # CHECK CONVERSATION EXISTENCE
    # ==========================================

    def conversation_exists(self, conversation_id):

        with self._lock:

            with self.connection() as conn:

                row = conn.execute(
                    """
                    SELECT 1

                    FROM conversations

                    WHERE id = ?
                    """,
                    (conversation_id,)
                ).fetchone()

                return row is not None

    # ==========================================
    # RENAME CONVERSATION
    # ==========================================

    def rename_conversation(
        self,
        conversation_id,
        new_title
    ):

        with self._lock:

            if not isinstance(new_title, str):

                raise ValueError(
                    "Title must be a string."
                )

            new_title = new_title.strip()

            if not new_title:

                raise ValueError(
                    "Title cannot be empty."
                )

            if len(new_title) > 100:

                raise ValueError(
                    "Title cannot exceed 100 characters."
                )

            with self.connection() as conn:

                cursor = conn.execute(
                    """
                    UPDATE conversations

                    SET title = ?,
                        updated_at = ?

                    WHERE id = ?
                    """,
                    (
                        new_title,
                        self.current_time(),
                        conversation_id
                    )
                )

                return cursor.rowcount > 0

    # ==========================================
    # DELETE CONVERSATION
    # ==========================================

    def delete_conversation(self, conversation_id):

        with self._lock:

            with self.connection() as conn:

                cursor = conn.execute(
                    """
                    DELETE FROM conversations

                    WHERE id = ?
                    """,
                    (conversation_id,)
                )

                return cursor.rowcount > 0

    # ==========================================
    # SAVE COMPLETE CONVERSATION TURN
    # ==========================================

    def save_turn(
        self,
        conversation_id,
        user_message,
        assistant_message,
        metadata=None
    ):

        with self._lock:

            if (
                not isinstance(user_message, str)
                or not user_message.strip()
            ):

                raise ValueError(
                    "User message cannot be empty."
                )

            if (
                not isinstance(assistant_message, str)
                or not assistant_message.strip()
            ):

                raise ValueError(
                    "Assistant message cannot be empty."
                )

            if metadata is None:

                metadata = {}

            if not isinstance(metadata, dict):

                raise ValueError(
                    "Metadata must be a dictionary."
                )

            # Avoid storing private file operations
            # or system information.

            if metadata.get("execution_mode") == "tool":

                if metadata.get("tool") != "calculator":

                    return False

            metadata_json = json.dumps(
                metadata,
                ensure_ascii=False,
                default=str
            )

            now = self.current_time()

            with self.connection() as conn:

                conn.execute("BEGIN IMMEDIATE")

                conversation = conn.execute(
                    """
                    SELECT title

                    FROM conversations

                    WHERE id = ?
                    """,
                    (conversation_id,)
                ).fetchone()

                if conversation is None:

                    raise ValueError(
                        "Conversation not found."
                    )

                existing_message = conn.execute(
                    """
                    SELECT 1

                    FROM messages

                    WHERE conversation_id = ?

                    LIMIT 1
                    """,
                    (conversation_id,)
                ).fetchone()

                title = conversation["title"]

                # Automatically generate the title
                # from the first user message.

                if (
                    existing_message is None
                    and title == "New Chat"
                ):

                    title = self.generate_title(
                        user_message
                    )

                # Save user message

                conn.execute(
                    """
                    INSERT INTO messages (
                        conversation_id,
                        role,
                        content,
                        metadata,
                        timestamp
                    )

                    VALUES (?, ?, ?, ?, ?)
                    """,
                                        (
                        conversation_id,
                        "user",
                        user_message,

                        (
                            '{"execution_mode":"document"}'
                            if metadata.get("execution_mode") == "document"
                            else "{}"
                        ),

                        now
                    )
                )

                # Save assistant message

                conn.execute(
                    """
                    INSERT INTO messages (
                        conversation_id,
                        role,
                        content,
                        metadata,
                        timestamp
                    )

                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        conversation_id,
                        "assistant",
                        assistant_message,
                        metadata_json,
                        self.current_time()
                    )
                )

                # Update conversation

                conn.execute(
                    """
                    UPDATE conversations

                    SET title = ?,
                        updated_at = ?

                    WHERE id = ?
                    """,
                    (
                        title,
                        self.current_time(),
                        conversation_id
                    )
                )

            return True

    # ==========================================
    # GET ALL MESSAGES
    # ==========================================

    def get_messages(self, conversation_id):

        with self._lock:

            with self.connection() as conn:

                rows = conn.execute(
                    """
                    SELECT

                        id,

                        role,

                        content,

                        metadata,

                        timestamp

                    FROM messages

                    WHERE conversation_id = ?

                    ORDER BY id ASC
                    """,
                    (conversation_id,)
                ).fetchall()

                messages = []

                for row in rows:

                    message = dict(row)

                    message["metadata"] = json.loads(
                        message["metadata"]
                    )

                    messages.append(message)

                return messages

    # ==========================================
    # GET RECENT MESSAGES FOR AI CONTEXT
    # ==========================================

    def get_recent_messages(
        self,
        conversation_id,
        limit=10
    ):

        with self._lock:

            if not isinstance(limit, int) or limit <= 0:

                raise ValueError(
                    "Limit must be a positive integer."
                )

            with self.connection() as conn:

                rows = conn.execute(
                    """
                    SELECT role, content

FROM messages

WHERE conversation_id = ?

AND COALESCE(
    json_extract(metadata, '$.execution_mode'),
    ''
) <> 'document'

ORDER BY id DESC

LIMIT ?
                    """,
                    (
                        conversation_id,
                        limit
                    )
                ).fetchall()

                return [
                    {
                        "role": row["role"],
                        "content": row["content"][:600]
                    }

                    for row in reversed(rows)
                ]

    # ==========================================
    # COUNT MESSAGES
    # ==========================================

    def count_messages(
        self,
        conversation_id=None
    ):

        with self._lock:

            with self.connection() as conn:

                if conversation_id is None:

                    row = conn.execute(
                        """
                        SELECT COUNT(*) AS total

                        FROM messages
                        """
                    ).fetchone()

                else:

                    row = conn.execute(
                        """
                        SELECT COUNT(*) AS total

                        FROM messages

                        WHERE conversation_id = ?
                        """,
                        (conversation_id,)
                    ).fetchone()

                return row["total"]

    # ==========================================
    # COUNT CONVERSATIONS
    # ==========================================

    def count_conversations(self):

        with self._lock:

            with self.connection() as conn:

                row = conn.execute(
                    """
                    SELECT COUNT(*) AS total

                    FROM conversations
                    """
                ).fetchone()

                return row["total"]