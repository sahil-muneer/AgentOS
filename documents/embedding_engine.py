"""
AgentOS v0.8.0
Document Intelligence Module
Local Embedding Engine

Developer: Sahil Muneer Nowsheri
"""

import math

from dataclasses import dataclass

import httpx

from core.config import (
    OLLAMA_HOST,
    EMBEDDING_MODEL,
    EMBEDDING_TIMEOUT,
    EMBEDDING_BATCH_SIZE
)

from documents.document_chunker import DocumentChunk


# =========================================
# EMBEDDING EXCEPTION
# =========================================

class EmbeddingError(RuntimeError):

    """Raised when embedding generation fails."""

    pass


# =========================================
# EMBEDDED CHUNK MODEL
# =========================================

@dataclass(frozen=True)
class EmbeddedChunk:

    chunk: DocumentChunk

    embedding: tuple[float, ...]


# =========================================
# EMBEDDING ENGINE
# =========================================

class EmbeddingEngine:

    def __init__(
        self,
        model: str = EMBEDDING_MODEL,
        host: str = OLLAMA_HOST,
        timeout: float = EMBEDDING_TIMEOUT,
        batch_size: int = EMBEDDING_BATCH_SIZE
    ):

        if type(batch_size) is not int or batch_size <= 0:

            raise ValueError(
                "Batch size must be a positive integer."
            )

        self.model = model

        self.host = host.rstrip("/")

        self.timeout = timeout

        self.batch_size = batch_size

        self.endpoint = f"{self.host}/api/embed"

    # =========================================
    # GENERATE EMBEDDINGS
    # =========================================

    async def _generate_embeddings(
        self,
        texts: list[str]
    ) -> list[tuple[float, ...]]:

        if not texts:

            return []

        vectors = []

        dimensions = None

        try:

            async with httpx.AsyncClient(
                timeout=self.timeout,
                trust_env=False
            ) as client:

                for start in range(
                    0,
                    len(texts),
                    self.batch_size
                ):

                    batch = texts[
                        start:start + self.batch_size
                    ]

                    response = await client.post(
                        self.endpoint,
                        json={
                            "model": self.model,
                            "input": batch,
                            "truncate": False
                        }
                    )

                    response.raise_for_status()

                    data = response.json()

                    if not isinstance(data, dict):

                        raise EmbeddingError(
                            "Invalid embedding response."
                        )

                    embeddings = data.get("embeddings")

                    if not isinstance(embeddings, list):

                        raise EmbeddingError(
                            "Embedding data is missing."
                        )

                    if len(embeddings) != len(batch):

                        raise EmbeddingError(
                            "Embedding count mismatch."
                        )

                    for vector in embeddings:

                        self._validate_vector(vector)

                        if dimensions is None:

                            dimensions = len(vector)

                        if len(vector) != dimensions:

                            raise EmbeddingError(
                                "Inconsistent embedding dimensions."
                            )

                        vectors.append(
                            tuple(float(value) for value in vector)
                        )

        except httpx.ConnectError as error:

            raise EmbeddingError(
                "Unable to connect to Ollama. "
                "Make sure Ollama is running."
            ) from error

        except httpx.TimeoutException as error:

            raise EmbeddingError(
                "Embedding generation timed out."
            ) from error

        except httpx.HTTPStatusError as error:

            raise EmbeddingError(
                f"Ollama returned HTTP "
                f"{error.response.status_code}. "
                "Check the embedding model and input length."
            ) from error

        except httpx.RequestError as error:

            raise EmbeddingError(
                "Embedding request failed."
            ) from error

        except ValueError as error:

            raise EmbeddingError(
                "Invalid embedding response format."
            ) from error

        return vectors

    # =========================================
    # VALIDATE EMBEDDING VECTOR
    # =========================================

    @staticmethod
    def _validate_vector(vector):

        if not isinstance(vector, (list, tuple)) or not vector:

            raise EmbeddingError(
                "Empty or invalid embedding vector."
            )

        for value in vector:

            if type(value) not in (int, float):

                raise EmbeddingError(
                    "Non-numeric embedding value."
                )

            if not math.isfinite(value):

                raise EmbeddingError(
                    "Invalid numerical embedding value."
                )

        if not any(vector):

            raise EmbeddingError(
                "Zero embedding vector received."
            )

    # =========================================
    # EMBED DOCUMENT CHUNKS
    # =========================================

    async def embed_chunks(
        self,
        chunks: list[DocumentChunk]
    ) -> list[EmbeddedChunk]:

        if not chunks:

            return []

        texts = []

        for chunk in chunks:

            if not chunk.text.strip():

                raise EmbeddingError(
                    "Cannot embed an empty chunk."
                )

            texts.append(
                f"search_document: {chunk.text}"
            )

        vectors = await self._generate_embeddings(
            texts
        )

        return [

            EmbeddedChunk(
                chunk=chunk,
                embedding=vector
            )

            for chunk, vector in zip(
                chunks,
                vectors,
                strict=True
            )
        ]

    # =========================================
    # EMBED USER QUESTION
    # =========================================

    async def embed_query(
        self,
        query: str
    ) -> tuple[float, ...]:

        if not isinstance(query, str) or not query.strip():

            raise EmbeddingError(
                "Query cannot be empty."
            )

        vectors = await self._generate_embeddings(
            [
                f"search_query: {query.strip()}"
            ]
        )

        return vectors[0]

    # =========================================
    # COSINE SIMILARITY
    # =========================================

    @staticmethod
    def cosine_similarity(
        vector_a,
        vector_b
    ) -> float:

        EmbeddingEngine._validate_vector(vector_a)

        EmbeddingEngine._validate_vector(vector_b)

        if len(vector_a) != len(vector_b):

            raise ValueError(
                "Embedding dimensions do not match."
            )

        dot_product = math.fsum(
            a * b
            for a, b in zip(vector_a, vector_b)
        )

        magnitude_a = math.sqrt(
            math.fsum(a * a for a in vector_a)
        )

        magnitude_b = math.sqrt(
            math.fsum(b * b for b in vector_b)
        )

        similarity = dot_product / (
            magnitude_a * magnitude_b
        )

        return max(-1.0, min(1.0, similarity))