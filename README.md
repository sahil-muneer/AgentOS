# AgentOS

### Intelligent Multi-Agent AI Workspace

![Version](https://img.shields.io/badge/version-0.8.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-yellow)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![Ollama](https://img.shields.io/badge/AI-Ollama-purple)
![Streaming](https://img.shields.io/badge/Streaming-Enabled-brightgreen)
![RAG](https://img.shields.io/badge/RAG-Enabled-orange)
![Tests](https://img.shields.io/badge/Tests-128%20Passed-success)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)

AgentOS is a locally hosted multi-agent AI workspace that combines
specialised AI agents, intelligent task routing, real-time response
streaming, persistent conversation memory, local tool execution
and document intelligence.

Built with Python, FastAPI, Ollama and SQLite, AgentOS enables
users to interact with local language models and ask questions
about their documents through a unified web interface.

**Current Version:** 0.8.0

**Developer:** Sahil Muneer Nowsheri

**Project:** Mission AgentOS 2027

---

## Table of Contents

- [Overview](#overview)
- [What's New in v0.8.0](#whats-new-in-v080)
- [Key Features](#key-features)
- [AI Agents](#ai-agents)
- [Local Tools](#local-tools)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Document Intelligence](#document-intelligence)
- [Real-Time Streaming](#real-time-streaming)
- [Memory Architecture](#memory-architecture)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [REST API](#rest-api)
- [Automated Testing](#automated-testing)
- [Manual Validation](#manual-validation)
- [Privacy and Security](#privacy-and-security)
- [Current Limitations](#current-limitations)
- [Future Roadmap](#future-roadmap)
- [Version History](#version-history)
- [Author](#author)

---

## Overview

AgentOS provides a unified workspace for general assistance,
programming, research, planning, local tool execution and
document-based question answering.

The system automatically routes supported requests to an
appropriate AI agent, local tool or memory handler.

Users can also upload documents and enable document mode
to retrieve relevant information with supporting evidence.

Each persistent conversation maintains its own message
history, user facts and indexed documents.

### Project Objectives

- Provide local AI inference without requiring paid AI APIs.
- Support specialised agents for different categories of tasks.
- Maintain persistent and independent conversations.
- Enable real-time response streaming and cancellation.
- Retrieve relevant information from uploaded documents.
- Provide traceable document answers with source citations.
- Maintain a modular and testable software architecture.

---

## What's New in v0.8.0

### Document Intelligence

- PDF and TXT document uploads
- Document validation and text extraction
- Page-aware document processing
- Overlapping text chunking
- Local embedding generation
- Persistent vector storage using SQLite
- Semantic similarity search
- Retrieval-Augmented Generation (RAG)
- Evidence-based document answers
- Source citations and expandable evidence
- Conversation-specific document isolation
- Document listing and deletion
- Document question-answering API
- Document interaction history
- Duplicate evidence filtering
- Document mode controls in the web interface
- 90 additional automated regression tests

The complete automated test suite now contains 128 tests.

---

## Key Features

### Multi-Agent Architecture

- Automatic task classification
- Specialised AI agents
- Agent-specific system prompts
- Context-aware responses
- Shared agent execution interface
- Streaming-compatible agent execution

### Document Intelligence

- Local PDF and text document processing
- Semantic document retrieval
- Question answering with supporting excerpts
- Document-level and page-level references
- Expandable evidence cards
- Conversation-specific document storage
- Handling of insufficient document evidence

### Real-Time AI Streaming

- Progressive AI response generation
- Asynchronous Ollama communication
- Incremental response delivery
- Live Markdown rendering
- Syntax highlighting
- Generation status indicators
- Stop generation functionality
- Interrupted response handling
- Stream completion validation

### Persistent Conversation Management

- SQLite database integration
- Multiple independent conversations
- Conversation creation, renaming and deletion
- Conversation search
- Automatic conversation titles
- Message history restoration
- Conversation-specific memory
- User fact extraction
- Direct memory query handling
- Document answer and citation persistence

### Web Interface

- Dark-themed workspace
- Interactive chat interface
- Conversation history sidebar
- Document upload controls
- Document question-answering mode
- Expandable source evidence
- Markdown rendering
- Code syntax highlighting
- Copy code functionality
- Backend connectivity indicator
- Agent and tool information
- Session execution statistics

### Local AI Inference

- Ollama integration
- Qwen2.5 3B language model
- Nomic Embed Text embedding model
- Configurable model parameters
- Local response generation
- Local embedding generation
- No paid cloud AI API required

---

## AI Agents

AgentOS currently includes four specialised AI agents.

| Agent | Responsibility |
|-------|----------------|
| General Agent | General assistance and personal queries |
| Coding Agent | Programming, debugging and code generation |
| Research Agent | Topic explanations and knowledge synthesis |
| Planning Agent | Schedules, roadmaps and task planning |

The Agent Router classifies incoming requests and selects
an appropriate agent.

Each agent uses a specialised system prompt to guide
response generation.

---

## Local Tools

AgentOS includes four local execution tools.

| Tool | Function |
|------|----------|
| Calculator | Evaluates supported mathematical expressions |
| File Reader | Reads supported local workspace files |
| File Writer | Writes supported local workspace files |
| System Information | Retrieves system information |

Recognised tool requests can execute without language
model inference.

Tool results are compatible with standard and streaming
chat endpoints.

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| Programming Language | Python 3.12 |
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| AI Runtime | Ollama |
| Language Model | Qwen2.5 3B |
| Embedding Model | Nomic Embed Text |
| Database | SQLite |
| Vector Storage | SQLite with JSON-encoded embeddings |
| Similarity Search | Cosine Similarity |
| Document Question Answering | Extractive RAG |
| PDF Processing | pypdf |
| File Uploads | python-multipart |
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
| Automated Testing | Python unittest |
| Version Control | Git and GitHub |

---

## System Architecture

AgentOS separates the user interface, API layer, agent
execution, document processing and persistent storage.

```mermaid
flowchart TD

    A[User] --> B[Web Interface]
    B --> C[FastAPI Server]

    C --> D[Agent Service]
    C --> E[Document API]

    D --> F[Tool Router]
    D --> G[Agent Router]
    D <--> H[Conversation Memory]

    F --> I[Tool Manager]
    I --> J[Local Tools]

    G --> K[Specialised AI Agents]
    K --> L[LLM Engine]

    E --> M[Document Processing]
    M --> N[Embedding Engine]
    N --> O[Vector Store]

    E --> P[RAG Engine]
    P --> Q[Retrieval Engine]
    Q --> O
    Q --> N

    P --> L

    L --> R[Ollama]
    N --> R

    R --> S[Qwen2.5 3B]
    R --> T[Nomic Embed Text]

    H --> U[(SQLite Database)]
    O --> U
    E --> U
```

### Request Processing

1. The user submits a message through the web interface.
2. FastAPI validates the request.
3. AgentOS identifies the selected execution mode.
4. Standard requests are routed to agents, tools or memory.
5. Document requests are processed through the RAG engine.
6. Relevant conversation context or document evidence is retrieved.
7. The result is returned to the user.
8. Eligible completed interactions are stored in SQLite.

---

## Document Intelligence

AgentOS supports document-based question answering using
local embeddings, semantic retrieval and evidence selection.

Users can upload documents to a conversation and ask
questions about their contents.

### Supported Document Formats

| Format | Support |
|--------|---------|
| PDF with selectable text | Supported |
| UTF-8 TXT | Supported |
| Scanned PDF requiring OCR | Unsupported |
| Encrypted PDF | Unsupported |
| DOCX | Planned |
| Image files | Unsupported |

### Document Processing Limits

| Parameter | Current Value |
|-----------|---------------|
| Maximum file size | 10 MB |
| Maximum PDF pages | 200 |
| Maximum extracted characters | 500,000 |
| Chunk size | 200 words |
| Chunk overlap | 40 words |
| Embedding batch size | 8 |
| Retrieval Top K | 3 |
| Minimum similarity | 0.5808 |
| Maximum question length | 2,000 characters |

### Document Ingestion Pipeline

```mermaid
flowchart TD

    A[Upload PDF or TXT] --> B[Validate Document]

    B --> C[Extract Text]

    C --> D[Preserve Page Metadata]

    D --> E[Create Overlapping Chunks]

    E --> F[Generate Embeddings]

    F --> G[Nomic Embed Text]

    G --> H[Store Chunks and Vectors]

    H --> I[(SQLite Database)]

    I --> J[Document Ready for Questions]
```

The document reader extracts supported text and preserves
PDF page numbers.

The chunker divides extracted text into overlapping passages
to retain context across chunk boundaries.

The embedding engine converts these passages into numerical
vectors using the locally running embedding model.

Document metadata, extracted chunks and embedding vectors
are stored in SQLite.

### Retrieval-Augmented Generation

```mermaid
flowchart TD

    A[Document Question] --> B[Generate Query Embedding]

    B --> C[Load Conversation Vectors]

    C --> D[Calculate Cosine Similarity]

    D --> E[Rank Document Chunks]

    E --> F{Relevant Chunks Found?}

    F -->|No| G[Return No Matching Passage]

    F -->|Yes| H[Extract Numbered Evidence]

    H --> I[Filter Duplicate Evidence]

    I --> J[Select Relevant Evidence]

    J --> K[Validate Evidence References]

    K --> L{Sufficient Evidence?}

    L -->|Yes| M[Answer with Citations]

    L -->|No| N[Return Insufficient Evidence]
```

### Semantic Retrieval

The retrieval engine compares a question embedding with
stored document embeddings using cosine similarity.

It then selects the highest-ranked chunks that meet the
configured similarity threshold.

Retrieval is restricted to documents belonging to the
selected conversation and the relevant embedding model.

### Evidence-Based Answers

AgentOS uses an extractive approach to document question
answering.

Retrieved passages are divided into numbered evidence
excerpts. The system selects relevant excerpts and validates
their evidence references before constructing an answer.

Supported queries can also use direct extraction rules for
structured information.

Each citation can contain the following metadata.

- Source ID
- Evidence ID
- Document ID
- Filename
- Page number
- Chunk ID
- Similarity score
- Original evidence text

### Example Document Question

**Question**

```text
What projects has the candidate worked on?
```

**Illustrative response**

```text
Smart Attendance System [Source 1, Evidence 4]

IoT-Based Energy Monitoring System [Source 2, Evidence 9]
```

Users can expand the evidence section to inspect the
original supporting excerpts.

### Document Response Status

| Status | Meaning |
|--------|---------|
| `ok` | Supporting evidence was selected |
| `no_match` | No passage met the retrieval requirements |
| `insufficient` | Retrieved evidence was insufficient |
| `invalid_output` | Model output failed validation |

Document answers depend on retrieval quality, document
structure and evidence selection accuracy.

### Document Management

- Upload documents within a conversation.
- List indexed documents.
- Ask questions about uploaded documents.
- Inspect supporting evidence.
- Delete indexed documents.
- Switch between document mode and regular chat.

Deleting a document removes its indexed content while
previously saved answers and citations remain available
in conversation history.

---

## Real-Time Streaming

AgentOS supports progressive response generation through
asynchronous communication between Ollama, FastAPI and
the browser.

```mermaid
sequenceDiagram

    participant W as Web Interface
    participant A as FastAPI
    participant S as Agent Service
    participant L as Ollama
    participant D as SQLite

    W->>A: Submit streaming request
    A->>S: Process message
    S->>D: Retrieve conversation context
    S->>L: Generate response

    loop Response generation
        L-->>S: Response chunk
        S-->>A: Delta event
        A-->>W: NDJSON event
    end

    alt Generation completed
        S->>D: Save eligible conversation turn
        S-->>A: Completion event
        A-->>W: Final response and metadata
    else Generation cancelled
        W->>A: Abort request
        A->>S: Cancel active stream
        S-->>L: Close model stream
    end
```

### Generation Cancellation

Users can interrupt active AI generation using the
Stop button.

The cancellation workflow supports:

- Browser request cancellation
- Backend client disconnection detection
- Active stream termination
- Partial response display
- Markdown formatting preservation
- Protection against incomplete response persistence
- Restoration of chat controls

Interrupted responses are excluded from completed
conversation history when cancelled before persistence.

Document question answering currently returns a complete
response through a separate endpoint.

---

## Memory Architecture

### SQLite Conversation Memory

AgentOS uses SQLite to maintain persistent conversations.

- Unique conversation identifiers
- Persistent message storage
- Conversation-specific user facts
- Message timestamps
- Response metadata
- Document metadata
- Document chunks and embeddings
- Saved document citations
- Completed streaming responses

### Legacy JSON Memory

Legacy JSON storage supports backward compatibility
for supported requests without conversation identifiers.

### Conversation Isolation

Each SQLite conversation maintains its own context,
user facts and associated documents.

Document interactions are separated from regular chat
context and user fact extraction.

Automated regression tests cover conversation memory
and document retrieval isolation.

### Storage Behaviour

| Interaction | Persistence |
|-------------|-------------|
| Completed AI response | Supported |
| Calculator interaction | Supported |
| Document question and answer | Supported |
| Document source evidence | Supported |
| Interrupted AI response | Excluded before persistence |
| File reading interaction | Excluded |
| File writing interaction | Excluded |
| System information interaction | Excluded |

---

## Project Structure

```text
AgentOS/
    agents/
        base_agent.py
        general_agent.py
        coding_agent.py
        research_agent.py
        planning_agent.py

    api/
        server.py
        document_routes.py

    core/
        config.py
        llm.py
        router.py
        tool_router.py
        agent_service.py

    documents/
        __init__.py
        document_reader.py
        document_chunker.py
        embedding_engine.py
        vector_store.py
        retrieval_engine.py
        rag_engine.py

    memory/
        chat_memory.py
        conversation_store.py

    tools/
        base_tool.py
        calculator.py
        file_reader.py
        file_writer.py
        system_info.py
        tool_manager.py

    frontend/
        index.html
        style.css
        script.js

    tests/
        test_conversation_memory.py
        test_service_conversations.py
        test_memory_isolation.py
        test_streaming.py
        test_document_processing.py
        test_vector_retrieval.py
        test_rag_engine.py
        test_document_api.py

    data/
    workspace/

    main.py
    requirements.txt
    .gitignore
    README.md
```

The `data/` and `workspace/` directories contain local
runtime information and should remain outside version control.

---

## Installation

### 1. Prerequisites

Install the following software.

- Python 3.12
- Git
- Ollama
- A modern web browser

The following instructions use Windows PowerShell.

### 2. Clone the Repository

```powershell
git clone https://github.com/sahil-muneer/AgentOS.git
cd AgentOS
```

### 3. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 4. Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Verify dependency compatibility.

```powershell
.\.venv\Scripts\python.exe -m pip check
```

### 5. Install AI Models

Ensure Ollama is running.

Install the language model.

```powershell
ollama pull qwen2.5:3b
```

Install the embedding model.

```powershell
ollama pull nomic-embed-text
```

Verify the installed models.

```powershell
ollama list
```

### 6. Start the Backend Server

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.server:app --reload --port 8001
```

### 7. Open AgentOS

| Service | URL |
|---------|-----|
| Web Interface | http://127.0.0.1:8001/app/ |
| API Documentation | http://127.0.0.1:8001/docs |
| System Status | http://127.0.0.1:8001/api/status |
| Health Check | http://127.0.0.1:8001/api/health |

---

## Configuration

Application settings are maintained in `core/config.py`.

| Setting | Default Value |
|---------|---------------|
| Application Name | AgentOS |
| Application Version | 0.8.0 |
| Language Model | qwen2.5:3b |
| Embedding Model | nomic-embed-text |
| Ollama Host | http://localhost:11434 |
| Temperature | 0.3 |
| Context Window | 4096 |
| Embedding Timeout | 120 seconds |
| Embedding Batch Size | 8 |
| Retrieval Top K | 3 |
| Minimum Similarity | 0.5808 |
| Database | SQLite |
| Database File | data/agentos.db |
| Legacy History | data/chat_history.json |

Model and retrieval settings can be adjusted according
to available hardware and document characteristics.

---

## Usage Examples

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

Select Stop to interrupt generation.

### Conversation Memory

Send the following messages in the same conversation.

```text
My name is Sahil.
```

```text
My favourite programming language is Python.
```

Then ask the following questions.

```text
What is my name?
```

```text
What is my favourite programming language?
```

Create another conversation to check memory isolation.

### Document Question Answering

1. Create or select a conversation.
2. Select the attachment button.
3. Upload a supported PDF or TXT file.
4. Enable "Ask questions about uploaded documents".
5. Submit a document-related question.
6. Expand the evidence section to inspect supporting excerpts.

Example resume questions include:

```text
What is the candidate's CGPA?
```

```text
What projects has the candidate worked on?
```

```text
Explain the candidate's projects.
```

```text
What programming languages does the candidate know?
```

To check how the system handles missing information,
ask a question whose answer is absent from the document.

```text
What is the candidate's expected annual salary?
```

---

## REST API

Interactive API documentation is available at `/docs`
when the backend is running.

### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Application information |
| GET | `/api/health` | Backend health |
| GET | `/api/status` | System statistics |
| GET | `/api/agents` | Available agents |
| GET | `/api/tools` | Available tools |

### Chat

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Standard chat response |
| POST | `/api/chat/stream` | Streaming chat response |

### Conversations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/conversations` | Create conversation |
| GET | `/api/conversations` | List conversations |
| GET | `/api/conversations/{conversation_id}` | Retrieve conversation |
| PATCH | `/api/conversations/{conversation_id}` | Rename conversation |
| DELETE | `/api/conversations/{conversation_id}` | Delete conversation |
| GET | `/api/conversations/{conversation_id}/memory` | Retrieve memory |

### Documents

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/conversations/{conversation_id}/documents` | Upload document |
| GET | `/api/conversations/{conversation_id}/documents` | List documents |
| DELETE | `/api/conversations/{conversation_id}/documents/{document_id}` | Delete document |
| POST | `/api/conversations/{conversation_id}/documents/ask` | Ask document question |

### Create a Conversation

**POST** `/api/conversations`

```json
{
    "title": "Python Preparation"
}
```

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

### Document Upload

**POST** `/api/conversations/{conversation_id}/documents`

Content type is `multipart/form-data`.

| Field | Type | Required |
|-------|------|----------|
| file | PDF or TXT | Yes |

### Document Question

**POST** `/api/conversations/{conversation_id}/documents/ask`

```json
{
    "question": "What projects are mentioned in the document?"
}
```

The response includes answer text, retrieval status,
source evidence, source count and memory persistence
information.

### Streaming Response Format

The streaming endpoint uses newline-delimited JSON.

```text
application/x-ndjson
```

| Event | Purpose |
|-------|---------|
| `status` | Routing and generation progress |
| `delta` | Incremental response text |
| `done` | Completed result and metadata |
| `error` | Execution or generation failure |

Example shortened event sequence:

```text
{"type":"status","stage":"routing"}
{"type":"status","stage":"generating","agent":"Coding Agent"}
{"type":"delta","text":"Python "}
{"type":"delta","text":"is a programming language."}
{"type":"done","success":true,"response":"Python is a programming language."}
```

Direct memory queries and local tools can return a
completion event without intermediate response chunks.

### HTTP Status Codes

| Status | Meaning |
|--------|---------|
| 200 | Request processed |
| 201 | Resource created |
| 400 | Invalid request content |
| 404 | Resource not found |
| 409 | Conflicting active operation |
| 422 | Request validation failed |

Document retrieval outcomes are also communicated
through the response status field.

Errors occurring after streaming begins are communicated
through stream error events.

---

## Execution Statistics

The AgentOS dashboard displays application and session
information.

| Metric | Description |
|--------|-------------|
| AI Agents | Available AI agents |
| Local Tools | Registered local tools |
| Session Tasks | Tasks recorded during the current session |
| Execution Success | Successful execution percentage |
| Saved Messages | Messages stored in the database |
| AI Time | AI generation duration |
| Total Time | Overall request execution duration |

Session statistics reset when the backend restarts.

Execution success measures task completion and does
not guarantee factual accuracy.

---

## Automated Testing

AgentOS uses Python's unittest framework for automated
regression testing.

### Run the Complete Test Suite

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

### Run Document Processing Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_document_processing.py" -v
```

### Run Vector Retrieval Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_vector_retrieval.py" -v
```

### Run RAG Engine Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_rag_engine.py" -v
```

### Run Document API Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_document_api.py" -v
```

### Latest Recorded Test Results

| Test Suite | Tests Passed |
|------------|-------------:|
| Conversation Memory | 12 |
| Service Conversations | 10 |
| Memory Isolation | 7 |
| Real-Time Streaming | 9 |
| Document Processing | 18 |
| Vector Retrieval | 17 |
| RAG Engine | 36 |
| Document API | 19 |
| **Total** | **128** |

| Metric | Result |
|--------|--------|
| Total Automated Tests | 128 |
| Passed | 128 |
| Failed | 0 |
| Errors | 0 |
| Recorded Execution Time | 57.197 seconds |
| Test Pass Rate | 100% |

Execution time may vary depending on hardware and
the development environment.

### Test Coverage Areas

#### Conversation and Memory

- Database initialization
- Conversation creation
- Message persistence
- Conversation isolation
- User fact extraction
- Conversation renaming and deletion
- Private tool storage protection
- Invalid conversation handling

#### Streaming

- Incremental response events
- Unicode response handling
- Incomplete stream detection
- Empty response handling
- Streaming memory isolation
- Request validation
- Concurrent request rejection
- Generation cancellation

#### Document Processing

- PDF text extraction
- TXT document processing
- File size validation
- Page count validation
- Character limits
- Blank and encrypted PDF handling
- Document chunking
- Page metadata preservation

#### Vector Retrieval

- Embedding validation
- Vector persistence
- Similarity ranking
- Top-K retrieval
- Similarity threshold handling
- Deterministic ordering
- Conversation isolation
- Document deletion behaviour

#### RAG Engine

- Evidence extraction
- Source preservation
- Project extraction
- Duplicate evidence handling
- Insufficient evidence handling
- Invalid model output handling
- Missing conversation handling
- Empty question validation

#### Document API

- Document upload and listing
- Invalid document handling
- Oversized upload handling
- Document deletion
- Document question answering
- Model failure handling
- Conversation isolation
- Memory persistence warnings

The automated tests use temporary databases, synthetic
documents and simulated model responses where appropriate.

Passing regression tests demonstrate the tested software
behaviour. Document answer accuracy requires separate
evaluation using representative real-world documents.

---

## Manual Validation

### Real-Time Streaming

| Feature | Result |
|---------|--------|
| Progressive AI responses | Passed |
| Stop generation | Passed |
| Cancellation persistence protection | Passed |
| Calculator compatibility | Passed |
| Persistent conversation memory | Passed |
| Conversation memory isolation | Passed |
| Interrupted response formatting | Passed |

### Document Intelligence

| Feature | Result |
|---------|--------|
| PDF upload | Passed |
| Document text extraction | Passed |
| Document chunking | Passed |
| Local embedding generation | Passed |
| Semantic retrieval | Passed |
| Resume CGPA extraction | Passed |
| Project title extraction | Passed |
| Detailed project retrieval | Passed |
| Source citations | Passed |
| Expandable evidence cards | Passed |
| Duplicate overlap filtering | Passed |
| Missing information handling | Passed |
| Conversation-specific document isolation | Passed |
| Document deletion | Passed |
| Saved document answer restoration | Passed |
| Regular chat compatibility | Passed |

These results were recorded during local development
using the tested documents and model configuration.

---

## Privacy and Security

AgentOS is designed for trusted local use.

- Local language model inference
- Local embedding generation
- Local SQLite conversation storage
- Conversation-specific document retrieval
- Parameterised database queries
- Request validation through Pydantic
- Document size and format validation
- HTML sanitization for rendered responses
- Selective storage of tool interactions
- Incomplete response protection
- Concurrent request protection

### Document Privacy

Extracted document text, embeddings, document metadata
and saved citations can contain sensitive information.

Deleting an indexed document does not remove previously
saved answers and evidence from conversation history.

Delete the associated conversation when its saved
history must also be removed.

Keep private documents, database files, virtual
environments and local runtime data outside public
Git repositories.

### Deployment Considerations

Authentication and multi-user access controls are
currently unavailable.

The application database is not encrypted by AgentOS.

Keep the backend accessible only to trusted local users.
Avoid exposing it directly to the public internet.

---

## Current Limitations

- Designed primarily for local single-user operation.
- AI response quality depends on the installed model.
- Generation speed depends on local hardware.
- Research responses rely on existing model knowledge.
- Live web search is unavailable.
- User fact extraction supports limited patterns.
- Document processing currently supports PDF and TXT.
- Scanned documents require external OCR processing.
- Document answer quality depends on extraction and retrieval.
- Complex document layouts can affect evidence selection.
- Document question answering currently uses complete responses.
- Vector retrieval scans matching stored embeddings.
- Retrieval thresholds may require tuning for different documents.
- Session statistics reset after backend restarts.
- Concurrent request protection is process-local.
- Some frontend libraries are loaded through external CDNs.
- Application-level database encryption is unavailable.
- Authentication and multi-user access controls are pending.

---

## Future Roadmap

Potential improvements include:

### Document Intelligence

- Multi-document comparison
- DOCX document support
- OCR support for scanned documents
- Hybrid keyword and semantic retrieval
- Retrieval reranking
- Document summarisation
- Document response streaming
- Larger-scale vector indexing
- Automated retrieval quality evaluation

### Agent Intelligence

- Multi-agent collaboration
- Complex task decomposition
- Advanced tool orchestration
- Semantic memory search
- Live web search integration
- Dynamic model selection

### User Experience

- Conversation export
- Response regeneration
- Improved mobile responsiveness
- Customisable workspace settings
- Fully offline frontend dependencies

### Infrastructure

- User authentication
- Multi-user access controls
- Database migration management
- Automated CI testing
- Deployment automation

---

## Version History

### v0.8.0 — Document Intelligence

- PDF and TXT document uploads
- Local document processing
- Page-aware text chunking
- Local embedding generation
- Persistent vector storage
- Semantic similarity retrieval
- Extractive RAG engine
- Evidence-based document answers
- Source citations
- Document management APIs
- Conversation-specific document isolation
- Expandable evidence interface
- 90 additional automated tests

### v0.7.0 — Real-Time AI Streaming

- Real-time AI response generation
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
- Independent conversations
- Conversation management APIs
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

## Author

**Sahil Muneer Nowsheri**

Developer of AgentOS

Mission AgentOS 2027

[GitHub Profile](https://github.com/sahil-muneer)

---

## Project Status

**Active Development**

| Property | Value |
|----------|-------|
| Current Version | 0.8.0 |
| Development Focus | Document Intelligence |
| AI Agents | 4 |
| Local Tools | 4 |
| AI Models | 2 |
| Automated Tests Passed | 128 |
| Primary Database | SQLite |
| AI Inference | Local |

AgentOS is an ongoing software engineering project exploring
multi-agent systems, local AI inference, persistent memory,
semantic retrieval and evidence-based document intelligence.