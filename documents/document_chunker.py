"""
AgentOS v0.8.0
Document Intelligence Module
Document Chunking Engine

Developer: Sahil Muneer Nowsheri
"""

from dataclasses import dataclass

from documents.document_reader import ExtractedDocument


# =========================================
# CHUNK CONFIGURATION
# =========================================

DEFAULT_CHUNK_SIZE = 200

DEFAULT_CHUNK_OVERLAP = 40


# =========================================
# DOCUMENT CHUNK MODEL
# =========================================

@dataclass(frozen=True)
class DocumentChunk:

    chunk_id: int

    filename: str

    page_number: int

    text: str

    word_count: int

    start_word: int

    end_word: int


# =========================================
# DOCUMENT CHUNKER
# =========================================

class DocumentChunker:

    def __init__(
        self,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        overlap: int = DEFAULT_CHUNK_OVERLAP
    ):

        if type(chunk_size) is not int or chunk_size <= 0:

            raise ValueError(
                "Chunk size must be a positive integer."
            )

        if type(overlap) is not int or overlap < 0:

            raise ValueError(
                "Overlap must be a non-negative integer."
            )

        if overlap >= chunk_size:

            raise ValueError(
                "Overlap must be smaller than chunk size."
            )

        self.chunk_size = chunk_size

        self.overlap = overlap

    # =========================================
    # CREATE DOCUMENT CHUNKS
    # =========================================

    def chunk_document(
        self,
        document: ExtractedDocument
    ) -> list[DocumentChunk]:

        chunks = []

        chunk_id = 1

        for page in document.pages:

            words = page.text.split()

            if not words:

                continue

            start = 0

            while start < len(words):

                end = min(
                    start + self.chunk_size,
                    len(words)
                )

                chunk_words = words[start:end]

                chunk_text = " ".join(chunk_words)

                chunk = DocumentChunk(
                    chunk_id=chunk_id,
                    filename=document.filename,
                    page_number=page.page_number,
                    text=chunk_text,
                    word_count=len(chunk_words),
                    start_word=start,
                    end_word=end
                )

                chunks.append(chunk)

                chunk_id += 1

                if end == len(words):

                    break

                start = end - self.overlap

        return chunks

    # =========================================
    # CHUNK STATISTICS
    # =========================================

    def get_statistics(
        self,
        chunks: list[DocumentChunk]
    ) -> dict:

        if not chunks:

            return {
                "total_chunks": 0,
                "total_pages": 0,
                "total_words_with_overlap": 0,
                "average_chunk_words": 0,
                "smallest_chunk": 0,
                "largest_chunk": 0,
                "chunk_size": self.chunk_size,
                "overlap": self.overlap
            }

        word_counts = [
            chunk.word_count
            for chunk in chunks
        ]

        pages = {
            chunk.page_number
            for chunk in chunks
        }

        return {

            "total_chunks": len(chunks),

            "total_pages": len(pages),

            "total_words_with_overlap": sum(
                word_counts
            ),

            "average_chunk_words": round(
                sum(word_counts) / len(chunks),
                2
            ),

            "smallest_chunk": min(word_counts),

            "largest_chunk": max(word_counts),

            "chunk_size": self.chunk_size,

            "overlap": self.overlap
        }