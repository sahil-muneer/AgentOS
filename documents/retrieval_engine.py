"""
AgentOS v0.8.0
Document Intelligence Module
Semantic Retrieval Engine

Developer: Sahil Muneer Nowsheri
"""

import asyncio
import math

from dataclasses import dataclass

from core.config import (
    RETRIEVAL_TOP_K,
    RETRIEVAL_MIN_SIMILARITY
)

from documents.embedding_engine import EmbeddingEngine
from documents.vector_store import VectorStore


# =========================================
# RETRIEVAL RESULT MODEL
# =========================================

@dataclass(frozen=True)
class RetrievalResult:

    document_id: str

    filename: str

    page_number: int

    chunk_id: int

    text: str

    similarity: float

    @property
    def source(self):

        return (
            f"{self.filename}, "
            f"Page {self.page_number}"
        )


# =========================================
# SEMANTIC RETRIEVAL ENGINE
# =========================================

class RetrievalEngine:

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_engine: EmbeddingEngine | None = None,
        top_k: int = RETRIEVAL_TOP_K,
        min_similarity: float = RETRIEVAL_MIN_SIMILARITY
    ):

        if type(top_k) is not int or top_k <= 0:

            raise ValueError(
                "Top K must be a positive integer."
            )

        if (
            type(min_similarity) not in (int, float)
            or not math.isfinite(min_similarity)
            or not -1 <= min_similarity <= 1
        ):

            raise ValueError(
                "Minimum similarity must be between -1 and 1."
            )

        self.vector_store = vector_store

        self.embedding_engine = (
            embedding_engine or EmbeddingEngine()
        )

        self.top_k = top_k

        self.min_similarity = min_similarity

    # =========================================
    # SEARCH DOCUMENTS
    # =========================================

    async def search(
        self,
        conversation_id: str,
        query: str
    ) -> list[RetrievalResult]:

        if not conversation_id:

            raise ValueError(
                "Conversation ID is required."
            )

        if not isinstance(query, str) or not query.strip():

            raise ValueError(
                "Search query cannot be empty."
            )

        # Load only the current conversation's vectors

        chunks = await asyncio.to_thread(
            self.vector_store.load_chunks,
            conversation_id,
            self.embedding_engine.model
        )

        if not chunks:

            return []

        # Generate embedding for the question

        query_vector = await self.embedding_engine.embed_query(
            query.strip()
        )

        # Rank document chunks

        results = await asyncio.to_thread(
            self._rank_chunks,
            chunks,
            query_vector
        )

        return results

    # =========================================
    # RANK DOCUMENT CHUNKS
    # =========================================

    def _rank_chunks(
        self,
        chunks: list[dict],
        query_vector
    ) -> list[RetrievalResult]:

        results = []

        for chunk in chunks:

            vector = chunk["embedding"]

            if len(vector) != len(query_vector):

                raise ValueError(
                    "Embedding dimension mismatch. "
                    "Re-index the document."
                )

            similarity = self.embedding_engine.cosine_similarity(
                query_vector,
                vector
            )

            if similarity < self.min_similarity:

                continue

            result = RetrievalResult(
                document_id=chunk["document_id"],
                filename=chunk["filename"],
                page_number=chunk["page_number"],
                chunk_id=chunk["chunk_id"],
                text=chunk["text"],
                similarity=similarity
            )

            results.append(result)

        results.sort(
            key=lambda result: (
                -result.similarity,
                result.document_id,
                result.chunk_id
            )
        )

        return results[:self.top_k]

    # =========================================
    # BUILD DOCUMENT CONTEXT
    # =========================================

    @staticmethod
    def build_context(
        results: list[RetrievalResult]
    ) -> str:

        if not results:

            return ""

        sections = []

        for index, result in enumerate(
            results,
            start=1
        ):

            section = (
                f"[Source {index}]\n"
                f"Filename: {result.filename}\n"
                f"Page: {result.page_number}\n"
                f"Content:\n"
                f"{result.text}"
            )

            sections.append(section)

        return "\n\n".join(sections)

    # =========================================
    # GET SOURCE REFERENCES
    # =========================================

    @staticmethod
    def get_sources(
        results: list[RetrievalResult]
    ) -> list[dict]:

        sources = []

        for index, result in enumerate(
            results,
            start=1
        ):

            sources.append({

                "source_id": index,

                "document_id": result.document_id,

                "filename": result.filename,

                "page_number": result.page_number,

                "chunk_id": result.chunk_id,

                "similarity": round(
                    result.similarity,
                    4
                )

            })

        return sources