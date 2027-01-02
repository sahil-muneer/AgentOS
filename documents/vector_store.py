"""
AgentOS v0.8.0
Document Intelligence Module
Persistent SQLite Vector Storage

Developer: Sahil Muneer Nowsheri
"""

import json
import math

from uuid import uuid4

from memory.conversation_store import ConversationStore


# =========================================
# VECTOR STORAGE ENGINE
# =========================================

class VectorStore:

    def __init__(self, store: ConversationStore):

        self.store = store

        self.initialize_database()

    # =========================================
    # INITIALIZE DATABASE
    # =========================================

    def initialize_database(self):

        with self.store.connection() as db:

            db.executescript("""

                CREATE TABLE IF NOT EXISTS documents (

                    id TEXT PRIMARY KEY,

                    conversation_id TEXT NOT NULL
                        REFERENCES conversations(id)
                        ON DELETE CASCADE,

                    filename TEXT NOT NULL,

                    model TEXT NOT NULL,

                    dimensions INTEGER NOT NULL
                        CHECK (dimensions > 0)

                );

                CREATE INDEX IF NOT EXISTS
                    idx_documents_chat

                ON documents (
                    conversation_id,
                    model
                );

                CREATE TABLE IF NOT EXISTS document_chunks (

                    document_id TEXT NOT NULL
                        REFERENCES documents(id)
                        ON DELETE CASCADE,

                    chunk_id INTEGER NOT NULL,

                    page_number INTEGER NOT NULL,

                    start_word INTEGER NOT NULL,

                    end_word INTEGER NOT NULL,

                    text TEXT NOT NULL,

                    embedding TEXT NOT NULL,

                    PRIMARY KEY (
                        document_id,
                        chunk_id
                    )

                );

            """)

    # =========================================
    # SAVE DOCUMENT AND EMBEDDINGS
    # =========================================

    def save_document(
        self,
        conversation_id,
        model,
        items
    ):

        if not items or not model.strip():

            raise ValueError(
                "Provide a model and at least one chunk."
            )

        doc_id = str(uuid4())

        filename = items[0].chunk.filename

        dimensions = len(items[0].embedding)

        with self.store.connection() as db:

            db.execute(
                """
                INSERT INTO documents (
                    id,
                    conversation_id,
                    filename,
                    model,
                    dimensions
                )

                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    doc_id,
                    str(conversation_id),
                    filename,
                    model,
                    dimensions
                )
            )

            for item in items:

                chunk = item.chunk

                vector = item.embedding

                if chunk.filename != filename:

                    raise ValueError(
                        "Save one document at a time."
                    )

                if (
                    len(vector) != dimensions
                    or not any(vector)
                    or not all(
                        math.isfinite(x)
                        for x in vector
                    )
                ):

                    raise ValueError(
                        "Invalid embedding vector."
                    )

                db.execute(
                    """
                    INSERT INTO document_chunks (
                        document_id,
                        chunk_id,
                        page_number,
                        start_word,
                        end_word,
                        text,
                        embedding
                    )

                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        doc_id,
                        chunk.chunk_id,
                        chunk.page_number,
                        chunk.start_word,
                        chunk.end_word,
                        chunk.text,
                        json.dumps(
                            vector,
                            allow_nan=False
                        )
                    )
                )

        return doc_id

    # =========================================
    # LOAD CONVERSATION DOCUMENT CHUNKS
    # =========================================

    def load_chunks(
        self,
        conversation_id,
        model
    ):

        with self.store.connection() as db:

            rows = db.execute(
                """
                SELECT
                    d.id AS document_id,
                    d.filename,
                    d.dimensions,
                    c.chunk_id,
                    c.page_number,
                    c.start_word,
                    c.end_word,
                    c.text,
                    c.embedding

                FROM documents AS d

                JOIN document_chunks AS c

                ON c.document_id = d.id

                WHERE d.conversation_id = ?

                AND d.model = ?

                ORDER BY d.id, c.chunk_id
                """,
                (
                    str(conversation_id),
                    model
                )
            )

            result = []

            for row in rows:

                item = dict(row)

                item["embedding"] = tuple(
                    json.loads(item["embedding"])
                )

                if (
                    len(item["embedding"])
                    != item["dimensions"]
                ):

                    raise ValueError(
                        "Stored vector has the wrong size."
                    )

                result.append(item)

        return result

        # =====================================
    # LIST CONVERSATION DOCUMENTS
    # =====================================

    def list_documents(
        self,
        conversation_id: str
    ) -> list[dict]:

        with self.store.connection() as db:

            rows = db.execute(

                """
                SELECT
                    d.id AS document_id,
                    d.filename,
                    d.model,
                    COUNT(c.chunk_id) AS chunk_count

                FROM documents AS d

                LEFT JOIN document_chunks AS c
                    ON c.document_id = d.id

                WHERE d.conversation_id = ?

                GROUP BY
                    d.id,
                    d.filename,
                    d.model

                ORDER BY
                    d.filename,
                    d.id
                """,

                (conversation_id,)

            ).fetchall()

        return [

            dict(row)

            for row in rows

        ]

    # =====================================
    # DELETE CONVERSATION DOCUMENT
    # =====================================

    def delete_document(
        self,
        conversation_id: str,
        document_id: str
    ) -> bool:

        with self.store.connection() as db:

            cursor = db.execute(

                """
                DELETE FROM documents

                WHERE conversation_id = ?
                AND id = ?
                """,

                (
                    conversation_id,
                    document_id
                )

            )

            return cursor.rowcount == 1