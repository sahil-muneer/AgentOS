# AgentOS

### Intelligent Multi-Agent AI Workspace

![Version](https://img.shields.io/badge/version-0.7.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-yellow)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![Ollama](https://img.shields.io/badge/AI-Ollama-purple)
![Streaming](https://img.shields.io/badge/Streaming-Enabled-brightgreen)
![Tests](https://img.shields.io/badge/Tests-38%20Passed-success)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)

AgentOS is a locally hosted multi-agent AI workspace built
using Python, FastAPI, Ollama and SQLite.

It combines specialised AI agents, intelligent task routing,
real-time response streaming, local tool execution and
persistent conversation management through an interactive
web interface.

**Version:** 0.7.0

**Developer:** Sahil Muneer Nowsheri

**Project:** Mission AgentOS 2027

---

## Overview

AgentOS provides a unified workspace where users can ask
questions, generate code, create learning plans, explore
topics and execute supported local tools.

The system automatically routes incoming requests to an
appropriate AI agent or local tool.

Users can view AI-generated responses progressively,
interrupt active generation and continue working across
independent persistent conversations.

Each persistent conversation maintains its own message
history and user facts.

---

## What's New in v0.7.0

- Real-time AI response streaming
- Asynchronous Ollama integration
- Streaming FastAPI endpoint
- Stop generation functionality
- Progressive Markdown rendering
- Live response formatting
- Generation status indicators
- Safe handling of interrupted responses
- Client disconnection handling
- Concurrent request protection
- Streaming-compatible conversation memory
- Nine additional automated regression tests

---

## Key Features

### Multi-Agent Architecture

- Intelligent task classification
- Automatic agent selection
- Specialised system prompts
- Context-aware responses
- Shared agent execution interface
- Streaming-compatible agent execution

### Real-Time AI Streaming

- Progressive AI response generation
- Asynchronous model communication
- Incremental response delivery
- Live Markdown rendering
- Real-time syntax highlighting
- Generation status updates
- Stop generation button
- Interrupted response handling
- Stream completion validation
- Incomplete response protection

### Local AI Inference

- Ollama integration
- Qwen2.5 3B language model
- Configurable model parameters
- Local response generation
- Asynchronous HTTP communication
- No paid cloud AI API required

### Persistent Conversation Management

- SQLite database integration
- Multiple independent conversations
- Conversation creation
- Conversation renaming
- Conversation deletion
- Conversation search
- Automatic conversation titles
- Message history restoration
- Conversation-specific memory
- User fact extraction
- Direct memory query handling
- Completed conversation turn persistence

### Web Interface

- Dark-themed workspace
- Interactive chat interface
- Conversation history sidebar
- Real-time response display
- Stop generation controls
- Markdown rendering
- Syntax highlighting
- Copy code functionality
- Backend connectivity indicator
- Agent and tool information
- Session execution statistics
- Automatic conversation restoration

### Local Tool Execution

- Mathematical calculations
- File reading
- File writing
- System information retrieval
- Selective conversation persistence
- Direct execution of supported tool requests

---

## AI Agents

| Agent | Responsibility |
|-------|----------------|
| General Agent | General assistance and personal queries |
| Coding Agent | Programming, debugging and code generation |
| Research Agent | Topic explanations and knowledge synthesis |
| Planning Agent | Schedules, roadmaps and task planning |

The Agent Router selects an appropriate agent based on
the incoming request and available conversation context.

Each agent uses a specialised system prompt to guide
response generation.

---

## Local Tools

| Tool | Function |
|------|----------|
| Calculator | Evaluates supported mathematical expressions |
| File Reader | Reads supported local workspace files |
| File Writer | Writes local workspace files |
| System Information | Retrieves system information |

Supported tool requests can execute without language
model inference.

Tool results are compatible with both standard and
streaming chat endpoints.

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| Programming Language | Python 3.12 |
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| AI Runtime | Ollama |
| Language Model | Qwen2.5 3B |
| Database | SQLite |
| Legacy Storage | JSON |
| Asynchronous HTTP | HTTPX |
| Asynchronous Execution | Asyncio and AnyIO |
| Streaming Response | StreamingResponse |
| Streaming Data Format | NDJSON |
| Frontend | HTML, CSS, JavaScript |
| Browser Streaming | Fetch API and ReadableStream |
| Generation Cancellation | AbortController |
| Markdown Rendering | Marked.js |
| HTML Sanitization | DOMPurify |
| Syntax Highlighting | Highlight.js |
| Request Validation | Pydantic |
| Testing | Python unittest |
| Version Control | Git and GitHub |

---

## System Architecture

```mermaid
flowchart TD

    A[User] --> B[Web Interface]

    B --> C[FastAPI Server]

    C --> D[Agent Service]

    D --> E[Tool Router]

    E -->|Tool Request| F[Tool Manager]

    E -->|AI Request| G[Agent Router]

    F --> H[Calculator]
    F --> I[File Reader]
    F --> J[File Writer]
    F --> K[System Information]

    G --> L[General Agent]
    G --> M[Coding Agent]
    G --> N[Research Agent]
    G --> O[Planning Agent]

    L --> P[LLM Engine]
    M --> P
    N --> P
    O --> P

    P --> Q[Ollama]
    Q --> R[Qwen2.5 3B]

    D <--> S[Conversation Memory]

    S <--> T[(SQLite Database)]
    S <--> U[Legacy JSON Storage]

    D --> V[Streaming Response]

    V --> B
```

Recognised memory queries can be answered directly
without invoking the language model.

The streaming endpoint delivers response chunks to
the browser while the model generates its response.

---

## Real-Time Streaming Architecture

AgentOS supports incremental response generation using
asynchronous communication between Ollama, FastAPI
and the browser.

```mermaid
sequenceDiagram

    participant U as User
    participant W as Web Interface
    participant A as FastAPI
    participant S as Agent Service
    participant L as Ollama
    participant D as SQLite

    U->>W: Submit message
    W->>A: POST /api/chat/stream
    A->>S: Process request
    S-->>W: Routing status
    S->>D: Retrieve conversation context
    S->>L: Generate response
    S-->>W: Generation status

    loop Response generation
        L-->>S: Response chunk
        S-->>A: Delta event
        A-->>W: NDJSON event
        W-->>U: Update displayed response
    end

    alt Generation completed
        S->>D: Save completed conversation turn
        S-->>A: Completion event
        A-->>W: Final response and metadata
    else Generation cancelled
        U->>W: Stop generation
        W->>A: Abort request
        A->>S: Cancel active stream
        S-->>L: Close model stream
    end
```

### Streaming Workflow

1. The user submits a message.
2. The backend validates the request.
3. AgentOS determines the execution route.
4. Conversation-specific context is retrieved.
5. The selected agent prepares the model prompt.
6. Ollama generates response chunks.
7. FastAPI delivers incremental events.
8. The browser progressively renders the response.
9. Eligible completed interactions are saved.
10. Execution metadata and statistics are updated.

### Generation Cancellation

Users can interrupt an active AI response through
the Stop button.

The cancellation workflow supports:

- Browser request cancellation
- Backend client disconnection detection
- Active stream termination
- Partial response display
- Preserved Markdown formatting
- Protection against saving incomplete responses
- Restoration of chat controls

Cancelled responses remain temporarily visible in
the current interface and are excluded from completed
conversation history when interrupted before persistence.

---

## Project Structure

```text
AgentOS/
│
├── agents/
│   ├── base_agent.py
│   ├── general_agent.py
│   ├── coding_agent.py
│   ├── research_agent.py
│   └── planning_agent.py
│
├── api/
│   └── server.py
│
├── core/
│   ├── config.py
│   ├── llm.py
│   ├── router.py
│   ├── tool_router.py
│   └── agent_service.py
│
├── memory/
│   ├── chat_memory.py
│   └── conversation_store.py
│
├── tools/
│   ├── base_tool.py
│   ├── calculator.py
│   ├── file_reader.py
│   ├── file_writer.py
│   ├── system_info.py
│   └── tool_manager.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── tests/
│   ├── test_conversation_memory.py
│   ├── test_service_conversations.py
│   ├── test_memory_isolation.py
│   └── test_streaming.py
│
├── data/
├── workspace/
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

The data and workspace directories contain local
runtime information and are excluded from version
control.

---

## Installation

### 1. Prerequisites

Install the following software.

- Python 3.12
- Git
- Ollama
- A modern web browser

### 2. Clone the Repository

```bash
git clone https://github.com/sahil-muneer/AgentOS.git
cd AgentOS
```

### 3. Create a Virtual Environment

Windows PowerShell

```powershell
python -m venv .venv
```

### 4. Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5. Install the AI Model

Ensure Ollama is running.

```powershell
ollama pull qwen2.5:3b
```

Verify the installed model.

```powershell
ollama list
```

### 6. Start the Backend Server

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.server:app --reload
```

### 7. Open AgentOS

| Service | URL |
|---------|-----|
| Web Interface | http://127.0.0.1:8000/app/ |
| API Documentation | http://127.0.0.1:8000/docs |
| System Status | http://127.0.0.1:8000/api/status |
| Health Check | http://127.0.0.1:8000/api/health |

---

## Configuration

Application settings are maintained in `core/config.py`.

| Setting | Default Value |
|---------|---------------|
| Application Name | AgentOS |
| Application Version | 0.7.0 |
| AI Model | qwen2.5:3b |
| Ollama Host | http://localhost:11434 |
| Database | SQLite |
| Database File | data/agentos.db |
| Legacy History | data/chat_history.json |

Model configuration can be adjusted according to
available hardware and application requirements.

---

## Example Prompts

### General Agent

```text
Explain the importance of communication skills.
```

### Coding Agent

```text
Write a Python program to calculate factorial.
```

### Research Agent

```text
Explain the difference between AI and machine learning.
```

### Planning Agent

```text
Create a 30-day Python learning roadmap.
```

### Calculator Tool

```text
Calculate 250 * 4
```

### Real-Time Streaming

```text
Explain Python programming using headings, bullet points
and multiple code examples.
```

The generated response appears progressively in the
chat interface. Select Stop to interrupt generation.

### Conversation Memory

Send the following messages in the same conversation.

```text
My name is Sahil.
```

```text
My favourite programming language is Python.
```

Then ask:

```text
What is my name?
```

```text
What is my favourite programming language?
```

Create a new conversation to verify that these facts
remain isolated from other conversations.

---

## REST API Endpoints

### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Application information |
| GET | /api/health | Backend health |
| GET | /api/status | System statistics |

### Agents and Tools

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/agents | Available agents |
| GET | /api/tools | Available tools |

### Chat

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/chat | Standard chat response |
| POST | /api/chat/stream | Real-time streaming response |

### Conversations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/conversations | Create conversation |
| GET | /api/conversations | List conversations |
| GET | /api/conversations/{id} | Retrieve conversation |
| PATCH | /api/conversations/{id} | Rename conversation |
| DELETE | /api/conversations/{id} | Delete conversation |

### Memory

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/conversations/{id}/memory | Retrieve conversation memory |

---

## Example API Request

Create a conversation using `POST /api/conversations`.

```json
{
    "title": "Python Preparation"
}
```

Use the returned conversation UUID in the chat request.

### Standard Chat

**POST** `/api/chat`

```json
{
    "message": "Explain Python functions.",
    "conversation_id": "YOUR_CONVERSATION_UUID"
}
```

### Streaming Chat

**POST** `/api/chat/stream`

```json
{
    "message": "Explain Python programming with examples.",
    "conversation_id": "YOUR_CONVERSATION_UUID"
}
```

Replace `YOUR_CONVERSATION_UUID` with an existing
conversation identifier.

### Streaming Response Format

The streaming endpoint uses newline-delimited JSON
with the following content type.

```text
application/x-ndjson
```

Each line contains an individual JSON event.

| Event | Purpose |
|-------|---------|
| status | Reports routing and generation progress |
| delta | Contains incremental response text |
| done | Contains the completed result and metadata |
| error | Reports execution or generation failure |

### Example Streaming Events

The following example shows a shortened event sequence.

```json
{"type":"status","stage":"routing"}
{"type":"status","stage":"generating","agent":"Coding Agent"}
{"type":"delta","text":"Python "}
{"type":"delta","text":"is a programming language."}
{"type":"done","success":true,"response":"Python is a programming language."}
```

The final completion event may include agent information,
execution statistics and memory persistence metadata.

Direct memory queries and local tools can return a
completion event without intermediate text chunks.

### Request Validation

| HTTP Status | Meaning |
|-------------|---------|
| 200 | Request accepted |
| 400 | Invalid message content |
| 404 | Conversation not found |
| 409 | Conversation already processing a request |
| 422 | Request validation failed |

Errors occurring after streaming begins are communicated
through stream error events.

---

## Memory Architecture

AgentOS supports two storage mechanisms.

### SQLite Conversation Memory

- Dedicated conversation identifiers
- Persistent message storage
- Conversation-specific user facts
- Message timestamps
- Response metadata
- Independent conversation histories
- Completed streaming response storage

### Legacy JSON Memory

- Backward compatibility
- Legacy conversation storage
- Support for requests without a conversation ID

### Memory Isolation

Each SQLite conversation retrieves facts from its
own conversation context.

Information stored in one conversation should remain
isolated from other conversations.

The automated test suite includes regression tests
for conversation memory isolation.

### Streaming Memory Protection

During AI generation, response chunks are collected
temporarily.

Completed responses are validated before persistence.

Interrupted, empty and incomplete AI responses are
excluded from successful conversation storage.

This prevents partially generated answers from becoming
part of future conversation context.

---

## Execution Statistics

AgentOS provides a dashboard displaying application
and session information.

| Metric | Description |
|--------|-------------|
| AI Agents | Number of available AI agents |
| Local Tools | Number of registered local tools |
| Session Tasks | Tasks recorded during the current session |
| Execution Success | Successful execution percentage |
| Saved Messages | Messages stored in the database |
| AI Time | AI response generation duration |
| Total Time | Overall request execution duration |

Session statistics reset when the backend restarts.

Execution success measures task completion and does
not guarantee factual accuracy of AI-generated content.

---

## Privacy and Security

- Local AI inference through Ollama
- Local SQLite conversation storage
- Private runtime data excluded from Git
- Parameterised database queries
- Input validation through Pydantic
- HTML sanitization for rendered responses
- Selective storage of tool interactions
- Conversation-specific memory isolation
- Incomplete response protection
- Concurrent request protection

Calculator interactions can be saved in conversation
history.

File reading, file writing and system information
tool interactions are excluded from persistent
conversation history.

The application is currently designed for trusted
local use. Authentication and multi-user access
controls are not implemented.

Avoid exposing the backend directly to the public
internet.

---

## Automated Testing

AgentOS uses Python's unittest framework for
automated regression testing.

### Run the Complete Test Suite

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

### Run Streaming Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_streaming.py" -v
```

### Latest Recorded Test Results

| Test Suite | Tests Passed |
|------------|--------------|
| Conversation Memory | 12 |
| Service Conversations | 10 |
| Memory Isolation | 7 |
| Real-Time Streaming | 9 |
| **Total** | **38** |

| Metric | Result |
|--------|--------|
| Total Automated Tests | 38 |
| Passed | 38 |
| Failed | 0 |
| Errors | 0 |
| Recorded Execution Time | 50.349 seconds |
| Test Pass Rate | 100% |

Execution time may vary depending on hardware and
the development environment.

### Conversation and Memory Coverage

- Database initialization
- Conversation creation
- Message persistence
- Conversation isolation
- User fact extraction
- Memory retrieval
- Conversation renaming
- Conversation deletion
- Invalid conversation handling
- Private tool storage protection
- Execution statistics
- Cross-conversation memory leakage prevention

### Streaming Test Coverage

- Incremental response events
- Unicode response handling
- Single conversation turn persistence
- Incomplete stream detection
- Empty response handling
- Streaming memory isolation
- Private tool protection
- Standard chat API compatibility
- Request validation
- Concurrent request rejection
- Generation cancellation

Streaming regression tests use temporary SQLite
databases and simulated Ollama responses.

---

## Manual Validation

The following features were tested through the local
web interface during v0.7.0 development.

| Test | Status |
|------|--------|
| Real-time AI streaming | Passed |
| Stop generation | Passed |
| Cancellation persistence protection | Passed |
| Calculator compatibility | Passed |
| Persistent conversation memory | Passed |
| Conversation memory isolation | Passed |
| Stopped response Markdown formatting | Passed |

---

## Version History

### v0.7.0 — Real-Time AI Streaming and Generation Control

- Real-time AI responses
- Asynchronous Ollama communication
- Streaming REST API endpoint
- Progressive response rendering
- Stop generation functionality
- Client disconnection handling
- Interrupted response protection
- Live Markdown formatting
- Concurrent request protection
- Streaming-compatible persistent memory
- Nine additional automated tests

### v0.6.0 — Persistent Multi-Conversation Intelligence

- SQLite persistent conversation storage
- Multiple independent conversations
- Conversation management REST APIs
- Conversation-specific memory
- Memory isolation improvements
- Direct memory query handling
- Chat history sidebar
- Conversation search
- Rename and delete functionality
- Automatic conversation titles
- Conversation restoration
- Automated memory regression tests

### v0.5.0 — Web Interface and Backend Integration

- FastAPI backend
- Interactive web interface
- REST API integration
- Agent and tool dashboard
- Execution statistics

### v0.4.0 — Local Tool Integration

- Calculator
- File Reader
- File Writer
- System Information
- Tool routing and management

### v0.3.0 — Persistent Memory

- Persistent chat history
- User fact extraction
- Context-aware responses
- JSON-based memory storage

---

## Current Limitations

- Designed primarily for local single-user operation
- AI response quality depends on the installed model
- Long responses depend on configured generation limits
- Response generation speed depends on local hardware
- Research responses rely on model knowledge
- No integrated live web search
- User fact extraction supports limited patterns
- Session statistics reset after a backend restart
- Concurrent request protection is process-local
- Some frontend libraries are loaded through external CDNs
- Local database contents are not encrypted by the application
- Authentication and multi-user access controls are pending

---

## Future Roadmap

Potential future improvements include:

- Document upload and analysis
- PDF and text document processing
- Retrieval-Augmented Generation (RAG)
- Semantic memory search
- Vector database integration
- Agent collaboration
- Advanced tool orchestration
- Live web search integration
- User authentication
- Model selection
- Conversation export
- Response regeneration
- Improved mobile responsiveness
- Fully offline frontend dependencies

---

## Author

**Sahil Muneer Nowsheri**

Developer of AgentOS

Mission AgentOS 2027

GitHub: [sahil-muneer](https://github.com/sahil-muneer)

---

## Project Status

**Active Development**

Current Version: **0.7.0**

Development Focus: **Real-Time AI Streaming and Generation Control**