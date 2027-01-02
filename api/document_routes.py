"""
AgentOS v0.8.0
Document Intelligence REST API

Developer: Sahil Muneer Nowsheri
"""

import logging

from uuid import UUID

import anyio

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile
)

from pydantic import BaseModel, Field

from documents.document_reader import DocumentReader
from documents.document_chunker import DocumentChunker
from documents.embedding_engine import EmbeddingEngine
from documents.vector_store import VectorStore
from documents.retrieval_engine import RetrievalEngine
from documents.rag_engine import RAGEngine


# =========================================
# API CONFIGURATION
# =========================================

logger = logging.getLogger(__name__)

MAX_UPLOAD_SIZE = 10 * 1024 * 1024

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".txt"
}


# =========================================
# REQUEST MODEL
# =========================================

class DocumentQuestionRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )


# =========================================
# DOCUMENT ROUTER FACTORY
# =========================================

def create_document_router(
    store,
    reserve_document_turn
):

    router = APIRouter(

        prefix="/api/conversations/{conversation_id}/documents",

        tags=["Document Intelligence"]

    )

    # Initialize document components

    reader = DocumentReader()

    chunker = DocumentChunker()

    embedding_engine = EmbeddingEngine()

    vector_store = VectorStore(store)

    retrieval_engine = RetrievalEngine(
        vector_store,
        embedding_engine
    )

    rag_engine = RAGEngine(
        retrieval_engine
    )

    # =====================================
    # VALIDATE CONVERSATION
    # =====================================

    async def validate_conversation(
        conversation_id: UUID
    ):

        conversation_id_text = str(
            conversation_id
        )

        exists = await anyio.to_thread.run_sync(
            store.conversation_exists,
            conversation_id_text
        )

        if not exists:

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

        return conversation_id_text

    # =====================================
    # UPLOAD AND INDEX DOCUMENT
    # =====================================

    @router.post(
        "",
        status_code=201,
        dependencies=[
            Depends(reserve_document_turn)
        ]
    )
    async def upload_document(

        conversation_id: UUID,

        file: UploadFile = File(...)

    ):

        try:

            conversation_id_text = (
                await validate_conversation(
                    conversation_id
                )
            )

            # Validate filename

            if not file.filename:

                raise HTTPException(
                    status_code=400,
                    detail="Filename is required."
                )

            filename = (
                file.filename
                .replace("\\", "/")
                .split("/")[-1]
                .strip()
            )

            if not filename or len(filename) > 255:

                raise HTTPException(
                    status_code=400,
                    detail="Invalid filename."
                )

            # Validate extension

            if not filename.lower().endswith(
                tuple(SUPPORTED_EXTENSIONS)
            ):

                raise HTTPException(
                    status_code=415,
                    detail=(
                        "Only PDF and TXT files "
                        "are supported."
                    )
                )

            # Read bounded file content

            content = await file.read(
                MAX_UPLOAD_SIZE + 1
            )

            if not content:

                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty."
                )

            if len(content) > MAX_UPLOAD_SIZE:

                raise HTTPException(
                    status_code=413,
                    detail="Maximum file size is 10 MB."
                )

            # Extract document text

            try:

                document = await anyio.to_thread.run_sync(
                    reader.extract,
                    filename,
                    content
                )

                # Generate document chunks

                chunks = await anyio.to_thread.run_sync(
                    chunker.chunk_document,
                    document
                )

            except ValueError as error:

                raise HTTPException(
                    status_code=400,
                    detail=str(error)
                ) from error

            if not chunks:

                raise HTTPException(
                    status_code=400,
                    detail=(
                        "No readable document text found."
                    )
                )

            # Generate embeddings

            try:

                embedded_chunks = (
                    await embedding_engine.embed_chunks(
                        chunks
                    )
                )

            except RuntimeError as error:

                raise HTTPException(
                    status_code=503,
                    detail=(
                        "Unable to generate embeddings. "
                        "Check Ollama and the embedding model."
                    )
                ) from error

            # Confirm conversation still exists

            await validate_conversation(
                conversation_id
            )

            # Store document and vectors

            document_id = await anyio.to_thread.run_sync(
                vector_store.save_document,
                conversation_id_text,
                embedding_engine.model,
                embedded_chunks
            )

            logger.info(
                "Document indexed successfully."
            )

            return {

                "success": True,

                "message": (
                    "Document uploaded and indexed "
                    "successfully."
                ),

                "document": {

                    "document_id": document_id,

                    "conversation_id": conversation_id_text,

                    "filename": document.filename,

                    "file_size": len(content),

                    "total_pages": document.total_pages,

                    "total_words": document.total_words,

                    "chunk_count": len(chunks),

                    "embedding_model": (
                        embedding_engine.model
                    )

                }

            }

        except HTTPException:

            raise

        except Exception:

            logger.exception(
                "Document upload failed."
            )

            raise HTTPException(
                status_code=500,
                detail="Unable to process the document."
            )

        finally:

            await file.close()

    # =====================================
    # LIST CONVERSATION DOCUMENTS
    # =====================================

    @router.get("")
    async def list_documents(
        conversation_id: UUID
    ):

        try:

            conversation_id_text = (
                await validate_conversation(
                    conversation_id
                )
            )

            documents = await anyio.to_thread.run_sync(
                vector_store.list_documents,
                conversation_id_text
            )

            return {

                "success": True,

                "conversation_id": conversation_id_text,

                "count": len(documents),

                "documents": documents

            }

        except HTTPException:

            raise

        except Exception:

            logger.exception(
                "Document listing failed."
            )

            raise HTTPException(
                status_code=500,
                detail="Unable to retrieve documents."
            )

    # =====================================
    # DELETE DOCUMENT
    # =====================================

    @router.delete(
        "/{document_id}",
        dependencies=[
            Depends(reserve_document_turn)
        ]
    )
    async def delete_document(

        conversation_id: UUID,

        document_id: UUID

    ):

        try:

            conversation_id_text = (
                await validate_conversation(
                    conversation_id
                )
            )

            deleted = await anyio.to_thread.run_sync(
                vector_store.delete_document,
                conversation_id_text,
                str(document_id)
            )

            if not deleted:

                raise HTTPException(
                    status_code=404,
                    detail="Document not found."
                )

            return {

                "success": True,

                "message": (
                    "Document deleted successfully."
                ),

                "conversation_id": conversation_id_text,

                "document_id": str(document_id)

            }

        except HTTPException:

            raise

        except Exception:

            logger.exception(
                "Document deletion failed."
            )

            raise HTTPException(
                status_code=500,
                detail="Unable to delete document."
            )

    # =====================================
    # DOCUMENT QUESTION ANSWERING
    # =====================================

    @router.post(
        "/ask",
        dependencies=[
            Depends(reserve_document_turn)
        ]
    )
    async def ask_document(

        conversation_id: UUID,

        request: DocumentQuestionRequest

    ):

        try:

            conversation_id_text = (
                await validate_conversation(
                    conversation_id
                )
            )

            question = request.question.strip()

            if not question:

                raise HTTPException(
                    status_code=400,
                    detail="Question cannot be empty."
                )

            # Check available documents

            documents = await anyio.to_thread.run_sync(
                vector_store.list_documents,
                conversation_id_text
            )

            if not documents:

                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Upload a document before "
                        "asking a document question."
                    )
                )

            # Generate RAG response

            result = await rag_engine.answer(
                conversation_id_text,
                question
            )
            # =================================
            # PERSIST DOCUMENT CONVERSATION
            # =================================

            memory_saved = False

            if result["status"] in (
                "ok",
                "no_match",
                "insufficient"
            ):

                metadata = {

                    "agent": "Documents",

                    "execution_mode": "document",

                    "category": "document_intelligence",

                    "document_status": result["status"],

                    "sources": result["sources"],

                    "source_count": len(
                        result["sources"]
                    ),

                    "success": (
                        result["status"] == "ok"
                    )

                }

                try:

                    memory_saved = await anyio.to_thread.run_sync(

                        store.save_turn,

                        conversation_id_text,

                        question,

                        result["response"],

                        metadata

                    )

                except Exception:

                    logger.exception(
                        "Unable to save document conversation."
                    )

                    memory_saved = False
            return {

                "success": result["status"] == "ok",

                "conversation_id": conversation_id_text,

                "question": question,

                "status": result["status"],

                "response": result["response"],

                "sources": result["sources"],

                "source_count": len(
                    result["sources"]
                ),

                "execution_mode": "document",

                "agent": "Documents",

                "memory_saved": memory_saved,

                "memory_warning": (

                    None

                    if memory_saved

                    else (
                        "This document interaction "
                        "was not saved."
                    )

                )

            }

        except HTTPException:

            raise

        except RuntimeError as error:

            logger.error(
                "Document AI processing failed."
            )

            raise HTTPException(
                status_code=503,
                detail=(
                    "Document AI service failed. "
                    "Check your local models."
                )
            ) from error

        except Exception:

            logger.exception(
                "Document question answering failed."
            )

            raise HTTPException(
                status_code=500,
                detail=(
                    "Unable to answer the "
                    "document question."
                )
            )

    # =====================================
    # RETURN CONFIGURED ROUTER
    # =====================================

    return router