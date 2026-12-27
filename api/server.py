
from threading import Lock

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from core.agent_service import AgentService


# Initialize FastAPI application
app = FastAPI(
    title="AgentOS API",
    description="Intelligent Multi-Agent AI System",
    version="0.5.0"
)


# Initialize shared AgentOS service
service = AgentService()

# Protect shared memory and session statistics
service_lock = Lock()


# Request model
class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=10000
    )


# Root endpoint
@app.get("/")
def root():
    return {
        "application": "AgentOS",
        "api_version": "0.5.0",
        "developer": "Sahil Muneer Nowsheri",
        "message": "Welcome to AgentOS API",
        "documentation": "/docs"
    }


# Health check endpoint
@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "service": "AgentOS API"
    }


# System status endpoint
@app.get("/api/status")
def get_status():
    with service_lock:
        return service.get_status()


# Chat endpoint
@app.post("/api/chat")
def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:
        with service_lock:
            result = service.process_request(message)

        return result

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="AgentOS could not process the request."
        )

# ==========================================
# AGENTOS FRONTEND HOSTING
# ==========================================

from pathlib import Path
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/app",
    StaticFiles(
        directory=str(FRONTEND_DIR),
        html=True
    ),
    name="frontend"
)
