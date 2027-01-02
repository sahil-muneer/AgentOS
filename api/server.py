"""
AgentOS - Advanced REST API

Multi-Agent AI System
SQLite Conversation Management

Developed by Sahil Muneer Nowsheri
"""
import json
import anyio

from contextlib import aclosing
from fastapi import Depends
from fastapi.responses import StreamingResponse
import logging

from pathlib import Path
from threading import Lock
from typing import Optional
from uuid import UUID

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from pydantic import BaseModel, Field

from core.agent_service import AgentService
from api.document_routes import create_document_router

from core.config import (
    APP_NAME,
    APP_VERSION,
    DEVELOPER
)


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"

logger = logging.getLogger(__name__)


# ==========================================
# INITIALIZE FASTAPI
# ==========================================

app = FastAPI(

    title="AgentOS API",

        description=(
        "Intelligent Multi-Agent AI System "
        "with persistent conversation management, "
        "real-time AI streaming, document intelligence, "
        "semantic retrieval, retrieval-augmented "
        "generation, local AI inference and local tools."
    ),

    version=APP_VERSION

)


# ==========================================
# INITIALIZE AGENT SERVICE
# ==========================================

service = AgentService()

service_lock = Lock()


# ==========================================
# REQUEST MODELS
# ==========================================

class ChatRequest(BaseModel):

    message: str = Field(

        min_length=1,

        max_length=10000

    )

    conversation_id: Optional[UUID] = None


class CreateConversationRequest(BaseModel):

    title: str = Field(

        default="New Chat",

        min_length=1,

        max_length=100

    )


class RenameConversationRequest(BaseModel):

    title: str = Field(

        min_length=1,

        max_length=100

    )


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/", tags=["System"])
def root():

    return {

        "application": APP_NAME,

        "api_version": APP_VERSION,

        "developer": DEVELOPER,

        "message": "Welcome to AgentOS API",

        "documentation": "/docs",

        "frontend": "/app/",

        "database": "SQLite"

    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/api/health", tags=["System"])
def health():

    return {

        "status": "healthy",

        "service": "AgentOS API",

        "version": APP_VERSION

    }


# ==========================================
# SYSTEM STATUS
# ==========================================

@app.get("/api/status", tags=["System"])
def get_status():

    try:

        with service_lock:

            return service.get_status()

    except Exception:

        logger.exception(
            "Unable to retrieve system status."
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to retrieve system status."

        )


# ==========================================
# AVAILABLE AI AGENTS
# ==========================================

@app.get("/api/agents", tags=["Agents"])
def get_agents():

    with service_lock:

        agents = service.get_agents()

    return {

        "success": True,

        "count": len(agents),

        "agents": agents

    }


# ==========================================
# AVAILABLE LOCAL TOOLS
# ==========================================

@app.get("/api/tools", tags=["Tools"])
def get_tools():

    with service_lock:

        tools = service.get_tools()

    return {

        "success": True,

        "count": len(tools),

        "tools": tools

    }

# ==========================================
# ACTIVE CONVERSATION MANAGEMENT
# ==========================================

# Prevent simultaneous requests in the same
# conversation within this server process.

active_turns = set()

turn_lock = Lock()


async def reserve_turn(request: ChatRequest):

    key = request.conversation_id

    with turn_lock:

        if key in active_turns:

            raise HTTPException(
                status_code=409,
                detail=(
                    "A reply is already running "
                    "in this conversation."
                )
            )

        active_turns.add(key)

    try:

        yield

    finally:

        with turn_lock:

            active_turns.discard(key)

# ==========================================
# DOCUMENT REQUEST PROTECTION
# ==========================================

async def reserve_document_turn(
    conversation_id: UUID
):

    key = conversation_id

    with turn_lock:

        if key in active_turns:

            raise HTTPException(
                status_code=409,
                detail=(
                    "Another operation is already "
                    "running in this conversation."
                )
            )

        active_turns.add(key)

    try:

        yield

    finally:

        with turn_lock:

            active_turns.discard(key)


# ==========================================
# DOCUMENT INTELLIGENCE API
# ==========================================

document_router = create_document_router(

    store=service.store,

    reserve_document_turn=reserve_document_turn

)

app.include_router(document_router)

# ==========================================
# STREAMING RESPONSE HANDLER
# ==========================================

class ChatStream(StreamingResponse):

    media_type = "application/x-ndjson"

    async def __call__(self, scope, receive, send):

        # Monitor browser disconnection even
        # before the first AI token arrives.

        async with aclosing(self.body_iterator):

            async with anyio.create_task_group() as group:

                async def watch_disconnect():

                    await self.listen_for_disconnect(
                        receive
                    )

                    group.cancel_scope.cancel()

                group.start_soon(
                    watch_disconnect
                )

                try:

                    await self.stream_response(send)

                except OSError:

                    # Browser connection closed.

                    pass

                finally:

                    group.cancel_scope.cancel()


# ==========================================
# REAL-TIME CHAT STREAMING ENDPOINT
# ==========================================

@app.post(
    "/api/chat/stream",
    tags=["Chat"],
    response_class=ChatStream,
    dependencies=[Depends(reserve_turn)]
)

async def stream_chat(request: ChatRequest):

    """
    Stream AI responses as newline-delimited JSON.

    Supported event types:
    - status
    - delta
    - done
    - error
    """

    message = request.message.strip()

    # Validate message

    if not message:

        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    if message.startswith("/"):

        raise HTTPException(
            status_code=400,
            detail="Use interface commands separately."
        )

    # Retrieve conversation identifier

    conversation_id = (
        str(request.conversation_id)
        if request.conversation_id is not None
        else None
    )

    # Validate conversation

    if conversation_id is not None:

        exists = await anyio.to_thread.run_sync(
            service.conversation_exists,
            conversation_id
        )

        if not exists:

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

    # Generate streaming events

    async def events():

        try:

            async with aclosing(
                service.stream_request(
                    message,
                    conversation_id
                )
            ) as stream:

                async for event in stream:

                    yield (
                        json.dumps(
                            event,
                            ensure_ascii=False
                        )
                        + "\n"
                    )

        except Exception:

            logger.error(
                "Chat streaming failed."
            )

            yield (
                json.dumps({
                    "type": "error",
                    "success": False,
                    "error": (
                        "AgentOS could not complete "
                        "the streaming request."
                    )
                })
                + "\n"
            )

    # Return streaming response

    return ChatStream(
        events(),
        headers={
            "Cache-Control": "no-store, no-transform",
            "X-Accel-Buffering": "no"
        }
    )


# ==========================================
# STANDARD CHAT ENDPOINT
# ==========================================
# ==========================================
# SEND CHAT MESSAGE
# ==========================================

@app.post(
    "/api/chat",
    tags=["Chat"],
    dependencies=[Depends(reserve_turn)]
)
def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:

        raise HTTPException(

            status_code=400,

            detail="Message cannot be empty."

        )

    conversation_id = (

        str(request.conversation_id)

        if request.conversation_id is not None

        else None

    )

    try:

        with service_lock:

            # Validate SQLite conversation

            if conversation_id is not None:

                if not service.conversation_exists(
                    conversation_id
                ):

                    raise HTTPException(

                        status_code=404,

                        detail="Conversation not found."

                    )

            # Process AI or local tool request

            result = service.process_request(

                user_input=message,

                conversation_id=conversation_id

            )

        return result

    except HTTPException:

        raise

    except Exception:

        logger.exception(
            "Chat processing failed."
        )

        raise HTTPException(

            status_code=500,

            detail=(
                "AgentOS could not process "
                "the request."
            )

        )


# ==========================================
# CREATE CONVERSATION
# ==========================================

@app.post(
    "/api/conversations",
    tags=["Conversations"],
    status_code=201
)
def create_conversation(
    request: CreateConversationRequest
):

    title = request.title.strip()

    if not title:

        raise HTTPException(

            status_code=400,

            detail="Conversation title cannot be empty."

        )

    try:

        with service_lock:

            conversation = service.create_conversation(
                title
            )

        return {

            "success": True,

            "conversation": conversation

        }

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception(
            "Conversation creation failed."
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to create conversation."

        )


# ==========================================
# LIST ALL CONVERSATIONS
# ==========================================

@app.get(
    "/api/conversations",
    tags=["Conversations"]
)
def list_conversations():

    try:

        with service_lock:

            conversations = service.list_conversations()

        return {

            "success": True,

            "count": len(conversations),

            "conversations": conversations

        }

    except Exception:

        logger.exception(
            "Unable to list conversations."
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to retrieve conversations."

        )


# ==========================================
# GET SINGLE CONVERSATION
# ==========================================

@app.get(
    "/api/conversations/{conversation_id}",
    tags=["Conversations"]
)
def get_conversation(conversation_id: UUID):

    try:

        with service_lock:

            conversation = service.get_conversation(
                str(conversation_id)
            )

        if conversation is None:

            raise HTTPException(

                status_code=404,

                detail="Conversation not found."

            )

        return {

            "success": True,

            "conversation": conversation

        }

    except HTTPException:

        raise

    except Exception:

        logger.exception(
            "Conversation retrieval failed."
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to retrieve conversation."

        )


# ==========================================
# RENAME CONVERSATION
# ==========================================

@app.patch(
    "/api/conversations/{conversation_id}",
    tags=["Conversations"]
)
def rename_conversation(

    conversation_id: UUID,

    request: RenameConversationRequest

):

    title = request.title.strip()

    if not title:

        raise HTTPException(

            status_code=400,

            detail="Conversation title cannot be empty."

        )

    try:

        with service_lock:

            updated = service.rename_conversation(

                str(conversation_id),

                title

            )

            if not updated:

                raise HTTPException(

                    status_code=404,

                    detail="Conversation not found."

                )

        return {

            "success": True,

            "message": "Conversation renamed successfully.",

            "conversation_id": str(conversation_id),

            "title": title

        }

    except HTTPException:

        raise

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )

    except Exception:

        logger.exception(
            "Conversation rename failed."
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to rename conversation."

        )


# ==========================================
# DELETE CONVERSATION
# ==========================================

@app.delete(
    "/api/conversations/{conversation_id}",
    tags=["Conversations"],
    dependencies=[
        Depends(reserve_document_turn)
    ]
)
def delete_conversation(conversation_id: UUID):

    try:

        with service_lock:

            deleted = service.delete_conversation(
                str(conversation_id)
            )

        if not deleted:

            raise HTTPException(

                status_code=404,

                detail="Conversation not found."

            )

        return {

            "success": True,

            "message": "Conversation deleted successfully.",

            "conversation_id": str(conversation_id)

        }

    except HTTPException:

        raise

    except Exception:

        logger.exception(
            "Conversation deletion failed."
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to delete conversation."

        )


# ==========================================
# GET CONVERSATION MEMORY
# ==========================================

@app.get(
    "/api/conversations/{conversation_id}/memory",
    tags=["Memory"]
)
def get_conversation_memory(conversation_id: UUID):

    try:

        conversation_id_text = str(conversation_id)

        with service_lock:

            if not service.conversation_exists(
                conversation_id_text
            ):

                raise HTTPException(

                    status_code=404,

                    detail="Conversation not found."

                )

            memory = service.get_memory(
                conversation_id_text
            )

        return {

            "success": True,

            "memory": memory

        }

    except HTTPException:

        raise

    except Exception:

        logger.exception(
            "Memory retrieval failed."
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to retrieve conversation memory."

        )


# ==========================================
# AGENTOS FRONTEND HOSTING
# ==========================================

app.mount(

    "/app",

    StaticFiles(

        directory=str(FRONTEND_DIR),

        html=True

    ),

    name="frontend"

)