
# AgentOS – Intelligent Multi-Agent AI System

AgentOS is a locally running, Python-based multi-agent AI system designed to intelligently route user requests to specialized AI agents, execute local tools, and maintain persistent conversation memory.

AgentOS combines local large language model inference with deterministic tool execution, enabling conversational assistance and practical task execution within a modular architecture.

## Current Version

**v0.4.0 – Intelligent Tool Integration Release**

Development Status: Pre-release / Actively Under Development

## Key Features

- Intelligent AI agent routing
- Four specialized AI agents
- Four integrated local tools
- Hybrid AI and local tool execution
- Centralized Tool Manager
- Intelligent Tool Router
- Local AI inference using Ollama
- Persistent conversation history
- User fact extraction and recall
- Dedicated memory response engine
- Session performance monitoring
- AI and tool execution statistics
- Response time tracking
- File access restrictions
- File overwrite protection
- Mathematical expression validation
- Interactive command-line interface
- Modular and extensible architecture

## Available AI Agents

| Agent | Purpose |
|---|---|
| General Agent | General questions and assistance |
| Coding Agent | Programming and coding assistance |
| Research Agent | Knowledge-based research assistance |
| Planning Agent | Task planning and structured guidance |

## Available Local Tools

| Tool | Purpose |
|---|---|
| Calculator | Perform validated mathematical calculations |
| File Reader | Read supported files inside the AgentOS workspace |
| File Writer | Create supported text files inside the AgentOS workspace |
| System Information | Retrieve local computer and system information |

Local tools execute directly without requiring an additional language model response.

## Technology Stack

- Python
- Ollama
- Qwen 2.5 (3B)
- Git and GitHub
- Visual Studio Code
- JSON-based local storage
- Regular expression-based tool routing

## System Architecture

```text
                     User Input
                         |
                    AgentOS CLI
                         |
                    Tool Router
                         |
              Is a local tool required?
                  /              \
                Yes               No
                 |                 |
           Tool Manager       Agent Router
                 |                 |
           Selected Tool     Selected AI Agent
                 |                 |
           Local Execution   Memory Engine / LLM
                 |                 |
                 +--------+--------+
                          |
                    Final Response
                          |
              Session Statistics and Memory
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
│   ├── router.py
│   └── tool_router.py
├── memory/
│   └── chat_memory.py
├── tools/
│   ├── calculator.py
│   ├── file_reader.py
│   ├── file_writer.py
│   ├── system_info.py
│   └── tool_manager.py
├── main.py
├── test_agents.py
├── test_engine.py
├── test_memory.py
├── test_router.py
├── test_calculator.py
├── test_file_reader.py
├── test_file_writer.py
├── test_system_info.py
├── test_tool_manager.py
├── test_tool_router.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### Prerequisites

- Python (tested with Python 3.12.10)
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
| /tools | List available local tools |
| /history | View conversation history |
| /memory | View saved user facts |
| /clear | Clear saved memory |
| /status | View system and execution statistics |
| /exit | Close AgentOS |

## Usage Examples

### General Assistance

```text
Explain artificial intelligence.
```

### Coding Assistance

```text
Write a Python function to check prime numbers.
```

### Research Assistance

```text
Explain the advantages and disadvantages of renewable energy.
```

### Planning Assistance

```text
Create a 7-day Python study plan.
```

### Calculator

```text
Calculate 25 * 4 + 10
```

Expected answer:

```text
110
```

Direct mathematical expressions are also supported.

```text
(50 + 25) * 2
```

### File Writer

```text
Create demo.txt containing Hello from AgentOS.
```

### File Reader

```text
Read demo.txt
```

### System Information

```text
Show my system information
```

### Persistent Memory Recall

```text
My name is Sahil.
```

After restarting AgentOS:

```text
What is my name?
```

Expected response:

```text
Your name is Sahil.
```

## Tool Management

The Tool Manager provides a centralized interface for registering, discovering, and executing local tools.

The Tool Router identifies supported tool-related requests and extracts the required arguments.

Requests that do not match supported local tool patterns are forwarded to the AI Agent Router.

This hybrid approach avoids unnecessary language model inference for supported deterministic operations.

## Persistent Memory

AgentOS stores conversation history locally and extracts supported user facts, such as names and favourite programming languages.

The memory engine enables supported personal fact recall across application restarts without requiring an additional language model response.

## Security and Input Validation

AgentOS implements basic safeguards for local tool execution:

- Mathematical expression validation
- Division-by-zero handling
- Exponent size restrictions
- Workspace-based file access restrictions
- Path traversal protection
- Supported file extension validation
- 100 KB file size limit
- UTF-8 text validation
- Existing file overwrite prevention
- Invalid argument handling
- Unknown tool handling

These safeguards are intended to reduce unsafe or unintended operations. They do not represent a comprehensive security audit.

## Performance Improvements

Version 0.4.0 introduces:

- Direct local tool execution without additional LLM inference
- Separate AI agent and tool execution statistics
- Tool execution time tracking
- Increased maximum AI output token limit from 512 to 1024
- Improved response completeness in development testing

Local tool execution times depend on the operation, hardware, and runtime environment.

## Automated Testing

The v0.4.0 development testing results are:

| Test Module | Total Tests | Passed | Failed |
|---|---:|---:|---:|
| Calculator | 12 | 12 | 0 |
| File Reader | 10 | 10 | 0 |
| File Writer | 12 | 12 | 0 |
| System Information | 12 | 12 | 0 |
| Tool Manager | 13 | 13 | 0 |
| Tool Router | 16 | 16 | 0 |
| **Total** | **75** | **75** | **0** |

**Automated tool test pass rate: 100% (75/75)**

### Run Tool Tests

```bash
python test_calculator.py
python test_file_reader.py
python test_file_writer.py
python test_system_info.py
python test_tool_manager.py
python test_tool_router.py
```

## Integration Testing

A development integration session included:

- Total session tasks: 13
- AI agent tasks: 5
- Local tool tasks: 8
- Successful task executions: 10
- Intentionally rejected invalid tool requests: 3

The rejected requests included division by zero, attempting to overwrite an existing file, and attempting to read a nonexistent file.

These requests were rejected as expected.

The application recorded a session execution success rate of 76.92%, which includes the intentionally invalid requests.

The automated test pass rate and session execution success rate are separate metrics and do not indicate overall AI accuracy, security, or reliability.

## Version History

### v0.4.0 – Intelligent Tool Integration Release

- Added four local execution tools
- Introduced centralized Tool Manager
- Introduced intelligent Tool Router
- Integrated AI and local tool execution
- Added tool-related execution statistics
- Implemented file access and input validation safeguards
- Completed 75 automated tool tests
- Increased maximum AI output token limit

### v0.3.0 – Persistent Memory Release

- Persistent conversation history
- User fact extraction and recall
- Dedicated memory response engine
- Four specialized AI agents
- Session performance monitoring
- Local AI inference

## Current Limitations

- Command-line interface only
- Limited natural language tool routing patterns
- Limited supported file formats
- No real-time internet research
- No autonomous multi-step tool orchestration
- AI response quality depends on the local language model
- Performance depends on available hardware

## Future Roadmap

- Web-based user interface
- Advanced memory management
- LLM-based tool selection
- Multi-agent collaboration
- Multi-step task execution
- Document processing
- External API integration
- Task automation
- Advanced error recovery
- Improved routing and performance
- Expanded automated testing

## Project Status

AgentOS is actively under development.

The current version is an early development milestone intended for experimentation, learning, and further improvement.

## Developer

**Sahil Muneer Nowsheri**

GitHub: https://github.com/sahil-muneer

Project Repository: https://github.com/sahil-muneer/AgentOS

---

AgentOS – Building a modular, intelligent and locally running AI assistant.
