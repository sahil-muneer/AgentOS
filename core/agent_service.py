"""
AgentOS - Advanced Agent Service
Multi-Conversation AI and Tool Execution Engine

Developed by Sahil Muneer Nowsheri
"""
from contextlib import aclosing

import anyio

from agents.base_agent import BaseAgent
import time
import json

from threading import RLock

from core.router import AgentRouter
from core.tool_router import ToolRouter

from tools.tool_manager import ToolManager

from memory.chat_memory import ChatMemory
from memory.conversation_store import ConversationStore

from core.config import (
    APP_NAME,
    APP_VERSION,
    DEVELOPER,
    MODEL_NAME
)


class AgentService:

    def __init__(self, store=None):

        # Initialize AI agents

        self.router = AgentRouter()

        # Initialize local tools

        self.tool_router = ToolRouter()

        self.tool_manager = ToolManager()

        # Legacy JSON memory

        self.memory = ChatMemory()

        # SQLite conversation storage

        self.store = (
            store
            if store is not None
            else ConversationStore()
        )

        # Thread synchronization

        self._lock = RLock()

        # Session statistics

        self.session_tasks = 0

        self.successful_tasks = 0

        self.failed_tasks = 0

        # Agent and tool statistics

        self.agent_tasks = 0

        self.tool_tasks = 0

        self.successful_tool_tasks = 0

        self.failed_tool_tasks = 0

    # ==========================================
    # GET CONVERSATION MEMORY
    # ==========================================

    def get_conversation_memory(
        self,
        conversation_id=None
    ):

        if conversation_id is None:

            return self.memory

        return ChatMemory(

            conversation_id=conversation_id,

            store=self.store

        )

    # ==========================================
    # BUILD AI MEMORY CONTEXT
    # ==========================================

    def build_memory_context(
        self,
        conversation_id=None
    ):

        memory = self.get_conversation_memory(
            conversation_id
        )

        # ChatMemory already includes user facts
        # and recent conversation messages.

        history = memory.get_recent_messages()

        return list(history)

    # ==========================================
    # CREATE CONVERSATION
    # ==========================================

    def create_conversation(
        self,
        title="New Chat"
    ):

        with self._lock:

            return self.store.create_conversation(
                title
            )

    # ==========================================
    # LIST CONVERSATIONS
    # ==========================================

    def list_conversations(self):

        with self._lock:

            return self.store.list_conversations()

    # ==========================================
    # GET SINGLE CONVERSATION
    # ==========================================

    def get_conversation(
        self,
        conversation_id
    ):

        with self._lock:

            conversation = self.store.get_conversation(
                conversation_id
            )

            if conversation is None:

                return None

            conversation["messages"] = (
                self.store.get_messages(
                    conversation_id
                )
            )

            return conversation

    # ==========================================
    # RENAME CONVERSATION
    # ==========================================

    def rename_conversation(
        self,
        conversation_id,
        new_title
    ):

        with self._lock:

            return self.store.rename_conversation(

                conversation_id,

                new_title

            )

    # ==========================================
    # DELETE CONVERSATION
    # ==========================================

    def delete_conversation(
        self,
        conversation_id
    ):

        with self._lock:

            return self.store.delete_conversation(
                conversation_id
            )

    # ==========================================
    # CHECK CONVERSATION
    # ==========================================

    def conversation_exists(
        self,
        conversation_id
    ):

        with self._lock:

            return self.store.conversation_exists(
                conversation_id
            )

    # ==========================================
    # FORMAT TOOL RESULTS
    # ==========================================

    def format_tool_result(
        self,
        tool_name,
        result
    ):

        if tool_name == "calculator":

            if isinstance(result, dict):

                return (

                    f"Expression: "
                    f"{result.get('expression', '')}\n"

                    f"Answer: "
                    f"{result.get('answer')}"

                )

        if isinstance(result, (dict, list)):

            return json.dumps(

                result,

                indent=4,

                ensure_ascii=False,

                default=str

            )

        return str(result)

    # ==========================================
    # PROCESS USER REQUEST
    # ==========================================

    def process_request(
        self,
        user_input,
        conversation_id=None
    ):

        with self._lock:

            # Validate input type

            if not isinstance(user_input, str):

                return {

                    "success": False,

                    "error": "Input must be a string."

                }

            user_input = user_input.strip()

            # Validate empty input

            if not user_input:

                return {

                    "success": False,

                    "error": "Input cannot be empty."

                }

            # Validate input length

            if len(user_input) > 10000:

                return {

                    "success": False,

                    "error": (
                        "Input cannot exceed "
                        "10000 characters."
                    )

                }

            # Reject interface commands

            if user_input.startswith("/"):

                return {

                    "success": False,

                    "error": (
                        "Use interface commands separately."
                    )

                }

            # Validate conversation ID

            if conversation_id is not None:

                if (
                    not isinstance(conversation_id, str)
                    or not conversation_id.strip()
                    or not self.store.conversation_exists(
                        conversation_id
                    )
                ):

                    return {

                        "success": False,

                        "error": "Conversation not found."

                    }

            # Begin task execution

            self.session_tasks += 1

            start_time = time.perf_counter()

            execution_mode = "unknown"

            try:

                tool_request = self.tool_router.route(
                    user_input
                )

                # Local tool execution

                if tool_request is not None:

                    execution_mode = "tool"

                    self.tool_tasks += 1

                    result = self.execute_tool_request(

                        tool_request,

                        user_input

                    )

                # AI agent execution

                else:

                    execution_mode = "agent"

                    self.agent_tasks += 1

                    result = self.execute_agent_request(

                        user_input,

                        conversation_id

                    )

            except Exception:

                result = {

                    "success": False,

                    "execution_mode": execution_mode,

                    "error": "Unexpected execution error."

                }

            # Calculate execution time
            return self._finish_turn(
                user_input,
                conversation_id,
                result,
                start_time,
                execution_mode
            )

    # ==========================================
    # SHARED RESPONSE COMPLETION
    # ==========================================

    def _finish_turn(
        self,
        user_input,
        conversation_id,
        result,
        start_time,
        execution_mode
    ):

        with self._lock:

            result["total_execution_time"] = round(

                time.perf_counter() - start_time,

                4

            )

            result["conversation_id"] = conversation_id

            # Save successful conversations

            result["memory_saved"] = False

            if result.get("success"):

                try:

                    result["memory_saved"] = (
                        self.save_conversation_turn(

                            conversation_id,

                            user_input,

                            result

                        )
                    )

                except Exception:

                    result["memory_warning"] = (

                        "Response generated successfully, "
                        "but conversation could not be saved."

                    )

            # Update execution statistics

            if result.get("success"):

                self.successful_tasks += 1

                if execution_mode == "tool":

                    self.successful_tool_tasks += 1

            else:

                self.failed_tasks += 1

                if execution_mode == "tool":

                    self.failed_tool_tasks += 1

            return result
    # ==========================================
    # REAL-TIME STREAMING REQUEST
    # ==========================================

    async def stream_request(
        self,
        message,
        conversation_id=None
    ):

        """
        Process a streaming request.

        Only successfully completed AI responses
        are passed to persistent memory.
        """

        # Validate user input

        if not isinstance(message, str):

            yield {
                "type": "error",
                "success": False,
                "error": "Input must be a string."
            }

            return

        message = message.strip()

        if not message:

            yield {
                "type": "error",
                "success": False,
                "error": "Input cannot be empty."
            }

            return

        if len(message) > 10000:

            yield {
                "type": "error",
                "success": False,
                "error": "Input cannot exceed 10000 characters."
            }

            return

        if message.startswith("/"):

            yield {
                "type": "error",
                "success": False,
                "error": "Use interface commands separately."
            }

            return

        # Validate conversation

        if conversation_id is not None:

            exists = await anyio.to_thread.run_sync(
                self.conversation_exists,
                conversation_id
            )

            if not exists:

                yield {
                    "type": "error",
                    "success": False,
                    "error": "Conversation not found."
                }

                return

        start_time = time.perf_counter()

        # Detect local tool requests

        tool_request = self.tool_router.route(
            message
        )

        # Direct execution for tools and memory

        if (
            tool_request is not None
            or BaseAgent.is_memory_question(message)
        ):

            result = await anyio.to_thread.run_sync(
                self.process_request,
                message,
                conversation_id
            )

            yield {
                "type": (
                    "done"
                    if result.get("success")
                    else "error"
                ),
                **result
            }

            return

        # Prepare streaming result

        result = {
            "execution_mode": "agent",
            "success": False
        }

        try:

            # Notify frontend about routing

            yield {
                "type": "status",
                "stage": "routing"
            }

            # Retrieve isolated conversation history

            history = await anyio.to_thread.run_sync(
                self.build_memory_context,
                conversation_id
            )

            # Select the appropriate AI agent

            category, agent = (
                await self.router.select_stream_agent(
                    message,
                    history
                )
            )

            # Notify frontend about generation

            yield {
                "type": "status",
                "stage": "generating",
                "agent": agent.name
            }

            generation_start = time.perf_counter()

            chunks = []

            # Prepare agent-specific messages

            messages = agent.build_messages(
                message,
                history
            )

            # Stream AI response

            async with aclosing(
                agent.engine.stream(messages)
            ) as stream:

                async for chunk in stream:

                    chunks.append(chunk)

                    yield {
                        "type": "delta",
                        "text": chunk
                    }

            # Assemble complete response

            answer = "".join(chunks)

            if not answer.strip():

                raise ValueError(
                    "Empty AI response."
                )

            # Check for pending cancellation
            # before saving the completed answer

            await anyio.lowlevel.checkpoint()

            # Prepare successful response

            result.update({
                "success": True,
                "response": answer,
                "agent": agent.name,
                "category": category,
                "model": agent.engine.model,
                "response_time": round(
                    time.perf_counter()
                    - generation_start,
                    2
                )
            })

        except Exception:

            result["error"] = (
                "Generation interrupted. "
                "Check Ollama and try again."
            )

        # Save completed response and update statistics

        final_result = await anyio.to_thread.run_sync(
            self._finish_stream,
            message,
            conversation_id,
            result,
            start_time
        )

        # Send final event

        yield {
            "type": (
                "done"
                if final_result.get("success")
                else "error"
            ),
            **final_result
        }

    # ==========================================
    # COMPLETE STREAMING REQUEST
    # ==========================================

    def _finish_stream(
        self,
        message,
        conversation_id,
        result,
        start_time
    ):

        with self._lock:

            self.session_tasks += 1
            self.agent_tasks += 1

            return self._finish_turn(
                message,
                conversation_id,
                result,
                start_time,
                "agent"
            )
    # ==========================================
    # SAVE CONVERSATION TURN
    # ==========================================

    def save_conversation_turn(
        self,
        conversation_id,
        user_input,
        result
    ):

        if not result.get("success"):

            return False

        execution_mode = result.get(
            "execution_mode"
        )

        # Privacy protection
        # Avoid storing file contents,
        # file operations and system information.

        if execution_mode == "tool":

            if result.get("tool") != "calculator":

                return False

        memory = self.get_conversation_memory(
            conversation_id
        )

        # Save only selected response metadata

        metadata = {

            "success": True,

            "execution_mode": execution_mode,

            "model": result.get("model"),

            "total_execution_time": result.get(
                "total_execution_time"
            )

        }

        if execution_mode == "agent":

            metadata["agent"] = result.get(
                "agent"
            )

            metadata["category"] = result.get(
                "category"
            )

            if result.get("response_time") is not None:

                metadata["response_time"] = result.get(
                    "response_time"
                )

        elif execution_mode == "tool":

            metadata["tool"] = result.get(
                "tool"
            )

        return memory.save_turn(

            user_message=user_input,

            assistant_message=result["response"],

            metadata=metadata

        )

    # ==========================================
    # EXECUTE LOCAL TOOL
    # ==========================================

    def execute_tool_request(
        self,
        tool_request,
        user_input
    ):

        tool_name = tool_request["tool"]

        arguments = tool_request["arguments"]

        result = self.tool_manager.execute_tool(

            tool_name,

            **arguments

        )

        if not result.get("success"):

            return {

                "success": False,

                "execution_mode": "tool",

                "tool": tool_name,

                "model": "Not required",

                "error": result.get(

                    "error",

                    "Unknown tool error."

                )

            }

        answer = self.format_tool_result(

            tool_name,

            result.get("result")

        )

        return {

            "success": True,

            "execution_mode": "tool",

            "tool": tool_name,

            "response": answer,

            "model": "Not required"

        }

    # ==========================================
    # EXECUTE AI AGENT
    # ==========================================

    def execute_agent_request(
        self,
        user_input,
        conversation_id=None
    ):

        history = self.build_memory_context(
            conversation_id
        )

        result = self.router.route(

            user_input,

            history

        )

        if not result.get("success"):

            return {

                "success": False,

                "execution_mode": "agent",

                "error": result.get(

                    "response",

                    "Agent execution failed."

                )

            }

        return {

            "success": True,

            "execution_mode": "agent",

            "agent": result.get("agent"),

            "category": result.get("category"),

            "response": result["response"],

            "model": result.get("model"),

            "response_time": result.get(
                "response_time"
            )

        }

    # ==========================================
    # GET AVAILABLE AGENTS
    # ==========================================

    def get_agents(self):

        with self._lock:

            return self.router.list_agents()

    # ==========================================
    # GET AVAILABLE TOOLS
    # ==========================================

    def get_tools(self):

        with self._lock:

            return self.tool_manager.list_tools()

    # ==========================================
    # GET CONVERSATION HISTORY
    # ==========================================

    def get_history(
        self,
        conversation_id=None
    ):

        with self._lock:

            memory = self.get_conversation_memory(
                conversation_id
            )

            return memory.get_history()

    # ==========================================
    # GET MEMORY INFORMATION
    # ==========================================

    def get_memory(
        self,
        conversation_id=None
    ):

        with self._lock:

            memory = self.get_conversation_memory(
                conversation_id
            )

            return {

                "conversation_id": conversation_id,

                "facts": memory.get_user_facts(),

                "saved_messages": (
                    memory.count_messages()
                ),

                "storage_type": (

                    "SQLite"

                    if conversation_id is not None

                    else "JSON"

                )

            }

    # ==========================================
    # CLEAR LEGACY MEMORY
    # ==========================================

    def clear_memory(self):

        with self._lock:

            self.memory.clear_memory()

            return {

                "success": True,

                "message": "Legacy memory cleared."

            }

    # ==========================================
    # SYSTEM STATUS
    # ==========================================

    def get_status(self):

        with self._lock:

            success_rate = 0.0

            tool_success_rate = 0.0

            if self.session_tasks > 0:

                success_rate = (

                    self.successful_tasks
                    / self.session_tasks

                ) * 100

            if self.tool_tasks > 0:

                tool_success_rate = (

                    self.successful_tool_tasks
                    / self.tool_tasks

                ) * 100

            legacy_messages = (
                self.memory.count_messages()
            )

            database_messages = (
                self.store.count_messages()
            )

            return {

                "application": APP_NAME,

                "version": APP_VERSION,

                "developer": DEVELOPER,

                "model": MODEL_NAME,

                "execution_mode": (
                    "Local AI + Local Tools"
                ),

                "available_agents": len(
                    self.router.agents
                ),

                "available_tools": (
                    self.tool_manager.tool_count()
                ),

                "saved_messages": (

                    legacy_messages
                    + database_messages

                ),

                "legacy_messages": legacy_messages,

                "database_messages": database_messages,

                "total_conversations": (
                    self.store.count_conversations()
                ),

                "database": "SQLite",

                "statistics": {

                    "session_tasks": self.session_tasks,

                    "successful_tasks": (
                        self.successful_tasks
                    ),

                    "failed_tasks": (
                        self.failed_tasks
                    ),

                    "success_rate": round(
                        success_rate,
                        2
                    ),

                    "agent_tasks": self.agent_tasks,

                    "tool_tasks": self.tool_tasks,

                    "successful_tool_tasks": (
                        self.successful_tool_tasks
                    ),

                    "failed_tool_tasks": (
                        self.failed_tool_tasks
                    ),

                    "tool_success_rate": round(
                        tool_success_rate,
                        2
                    )

                }

            }