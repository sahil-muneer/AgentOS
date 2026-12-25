# AgentOS – Intelligent Multi-Agent AI System

AgentOS is a locally running, Python-based multi-agent AI system designed to intelligently route user requests to specialized AI agents while maintaining persistent conversation memory.

## Current Version

**v0.3.0 – Persistent Memory Release**

## Key Features

- Intelligent agent routing
- Four specialized AI agents
- Local AI inference using Ollama
- Persistent conversation history
- User fact extraction and recall
- Dedicated memory response engine
- Session performance monitoring
- Response time tracking
- Interactive command-line interface
- Modular and extensible architecture

## Available AI Agents

| Agent | Purpose |
|---|---|
| General Agent | General questions and assistance |
| Coding Agent | Programming and coding assistance |
| Research Agent | Knowledge-based research assistance |
| Planning Agent | Task planning and structured guidance |

## Technology Stack

- Python
- Ollama
- Qwen 2.5 (3B)
- Git and GitHub
- Visual Studio Code

## System Architecture

```text
User Input
    |
Agent Router
    |
Selected AI Agent
    |
Memory Engine / Local LLM
    |
Generated Response
    |
Persistent Conversation Storage
```

## Project Structure

```text
AgentOS/
├── agents/
│   ├── base_agent.py
│   ├── coding_agent.py
│   ├── general_agent.py
│   ├── planning_agent.py
│   └── research_agent.py
├── core/
│   ├── config.py
│   ├── llm.py
│   └── router.py
├── memory/
│   └── chat_memory.py
├── main.py
├── test_agents.py
├── test_engine.py
├── test_memory.py
├── test_router.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### Prerequisites

- Python
- Git
- Ollama

### Clone the Repository

```bash
git clone https://github.com/sahil-muneer/AgentOS.git
cd AgentOS
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

### Activate the Virtual Environment (Windows CMD)

```cmd
.venv\Scripts\activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Download the AI Model

```bash
ollama pull qwen2.5:3b
```

Ensure Ollama is running before launching AgentOS.

### Run AgentOS

```bash
python main.py
```

## Available Commands

| Command | Description |
|---|---|
| /help | Show available commands |
| /agents | List available AI agents |
| /history | View conversation history |
| /memory | View saved user facts |
| /clear | Clear saved memory |
| /status | View system status |
| /exit | Close AgentOS |

## Persistent Memory

AgentOS stores conversation history locally and extracts supported user facts, such as names and favourite programming languages.

The memory engine enables supported personal fact recall across application restarts without requiring an additional language model response.

## Testing and Performance

The current development session demonstrated:

- Successful tasks: 5 out of 5
- Failed tasks: 0
- Session execution success rate: 100%
- Memory recall tests: 2 out of 2 passed

These results represent specific development tests and do not indicate overall AI accuracy or reliability.

## Future Roadmap

- Web-based user interface
- Advanced memory management
- Tool integration
- Multi-agent collaboration
- Document processing
- Task automation
- Improved routing and performance

## Project Status

Actively under development.

## Developer

**Sahil Muneer Nowsheri**

GitHub: https://github.com/sahil-muneer

---

AgentOS – Building a modular, intelligent and locally running AI assistant.