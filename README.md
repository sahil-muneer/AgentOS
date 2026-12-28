# AgentOS

### Intelligent Multi-Agent AI Workspace

![Version](https://img.shields.io/badge/version-0.6.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-yellow)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![Ollama](https://img.shields.io/badge/AI-Ollama-purple)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)

AgentOS is a locally hosted multi-agent AI workspace built
using Python, FastAPI, Ollama and SQLite.

It combines specialised AI agents, intelligent task routing,
local tool execution and persistent conversation management
through an interactive web interface.

**Version:** 0.6.0

**Developer:** Sahil Muneer Nowsheri

**Project:** Mission AgentOS 2027

---

## Overview

AgentOS provides a unified workspace where users can ask
questions, generate code, create learning plans, explore
topics and execute supported local tools.

The system automatically routes incoming requests to an
appropriate AI agent or local tool.

Each persistent conversation maintains its own message
history and user facts.

---

## Key Features

### Multi-Agent Architecture

- Intelligent task classification
- Automatic agent selection
- Specialised system prompts
- Context-aware responses
- Shared agent execution interface

### Local AI Inference

- Ollama integration
- Qwen2.5 3B language model
- Configurable model parameters
- Local response generation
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

### Web Interface

- Dark-themed workspace
- Interactive chat interface
- Conversation history sidebar
- Markdown rendering
- Syntax highlighting
- Copy code functionality
- Backend connectivity indicator
- Agent and tool information
- Session execution statistics

### Local Tool Execution

- Mathematical calculations
- File reading
- File writing
- System information retrieval
- Selective conversation persistence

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

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| Programming Language | Python |
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| AI Runtime | Ollama |
| Language Model | Qwen2.5 3B |
| Database | SQLite |
| Legacy Storage | JSON |
| Frontend | HTML, CSS, JavaScript |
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
```

Recognised memory queries can be answered directly
without invoking the language model.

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
│   └── test_memory_isolation.py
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

### Conversation Memory

```text
My name is Sahil and my favourite programming language is Python.
```

Followed by a question in the same conversation.

```text
What is my name and my favourite programming language?
```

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
| POST | /api/chat | Process a user request |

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

Create a conversation using POST /api/conversations.

```json
{
    "title": "Python Preparation"
}
```

Use the returned conversation UUID in POST /api/chat.

```json
{
    "message": "Explain Python functions.",
    "conversation_id": "YOUR_CONVERSATION_UUID"
}
```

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

### Legacy JSON Memory

- Backward compatibility
- Legacy conversation storage
- Support for requests without a conversation ID

### Memory Isolation

Each SQLite conversation retrieves facts from its
own message history.

Information stored in one conversation should remain
isolated from other conversations.

The automated test suite includes regression tests
for conversation memory isolation.

---

## Privacy and Security

- Local AI inference through Ollama
- Local SQLite conversation storage
- Private runtime data excluded from Git
- Parameterised database queries
- Input validation through Pydantic
- HTML sanitization for rendered responses
- Selective storage of tool interactions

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

Run the automated conversation test suite.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

### Latest Recorded Test Results

| Test Suite | Tests Passed |
|------------|--------------|
| Conversation Memory | 12 |
| Service Conversations | 10 |
| Memory Isolation | 7 |
| Total | 29 |

The test suite covers:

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

---

## Current Limitations

- Designed primarily for local single-user operation
- AI response quality depends on the installed model
- Research responses rely on model knowledge
- No integrated live web search
- User fact extraction supports limited patterns
- Session statistics reset after a backend restart
- Some frontend libraries are loaded through external CDNs
- Local database contents are not encrypted by the application

---

## Version 0.6.0 Highlights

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

---

## Future Roadmap

Potential future improvements include:

- Streaming AI responses
- Document upload and analysis
- Retrieval-Augmented Generation (RAG)
- Semantic memory search
- Vector database integration
- Agent collaboration
- Advanced tool orchestration
- User authentication
- Model selection
- Conversation export
- Improved mobile responsiveness
- Fully offline frontend dependencies

---

## Author

**Sahil Muneer Nowsheri**

Developer of AgentOS

Mission AgentOS 2027

---

## Project Status

Active Development

Current Version: 0.6.0