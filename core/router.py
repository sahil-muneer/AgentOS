"""
AgentOS - Intelligent Agent Router
Standard and Streaming Agent Selection
Developed by Sahil Muneer Nowsheri
"""

from core.llm import LLMEngine

from agents.base_agent import BaseAgent
from agents.general_agent import GeneralAgent
from agents.coding_agent import CodingAgent
from agents.research_agent import ResearchAgent
from agents.planning_agent import PlanningAgent


class AgentRouter:

    # ==========================================
    # ROUTER INITIALIZATION
    # ==========================================

    def __init__(self):

        self.engine = LLMEngine()

        self.agents = {
            "general": GeneralAgent(),
            "coding": CodingAgent(),
            "research": ResearchAgent(),
            "planning": PlanningAgent()
        }

    # ==========================================
    # STANDARD TASK CLASSIFICATION
    # ==========================================

    def classify_task(self, task, history=None):

        # Bypass AI classification for memory queries

        if BaseAgent.is_memory_question(task):
            return "general"

        messages = self.classification_messages(
            task,
            history
        )

        result = self.engine.generate(messages)

        if result.get("success"):

            return self.category_for(
                result.get("response", "")
            )

        return "general"

    # ==========================================
    # CATEGORY VALIDATION
    # ==========================================

    def category_for(self, response):

        if not isinstance(response, str):
            return "general"

        category = (
            response
            .strip()
            .lower()
            .strip("`.* \n")
        )

        if category in self.agents:
            return category

        return "general"

    # ==========================================
    # SHARED CLASSIFICATION PROMPT
    # ==========================================

    @staticmethod
    def classification_messages(
        task,
        history=None
    ):

        system_prompt = """
You are the Master Router of AgentOS.

Classify the user's request into exactly one category.

Available categories:

general:
Greetings, personal conversation,
user preferences and general assistance.

coding:
Programming, debugging, software development,
algorithms and technical implementation.

research:
Explanations, topic analysis, comparisons,
knowledge-based questions and summaries.

planning:
Schedules, roadmaps, study plans,
task organization and structured planning.

Use relevant conversation history when necessary.

Return ONLY one word:

general
coding
research
planning

Do not provide explanations.
"""

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        # Include recent conversation context

        if history:

            recent_history = []

            for message in history:

                if not isinstance(message, dict):
                    continue

                role = message.get("role")
                content = message.get("content")

                if role not in ("user", "assistant"):
                    continue

                if not isinstance(content, str):
                    continue

                recent_history.append({
                    "role": role,
                    "content": content
                })

            messages.extend(
                recent_history[-4:]
            )

        # Current user request

        messages.append({
            "role": "user",
            "content": task
        })

        return messages

    # ==========================================
    # ASYNCHRONOUS STREAMING AGENT SELECTION
    # ==========================================

    async def select_stream_agent(
        self,
        task,
        history=None
    ):

        # Direct memory routing

        if BaseAgent.is_memory_question(task):

            return (
                "general",
                self.agents["general"]
            )

        # Build classification prompt

        messages = self.classification_messages(
            task,
            history
        )

        # Collect classification internally

        chunks = []

        async for chunk in self.engine.stream(
            messages
        ):

            chunks.append(chunk)

        # Validate returned category

        category = self.category_for(
            "".join(chunks)
        )

        selected_agent = self.agents[category]

        print(
            f"\n[Streaming Router] Selected: "
            f"{selected_agent.name}"
        )

        return category, selected_agent

    # ==========================================
    # STANDARD AGENT ROUTING
    # ==========================================

    def route(self, task, history=None):

        if history is None:
            history = []

        memory_request = (
            BaseAgent.is_memory_question(task)
        )

        category = self.classify_task(
            task,
            history
        )

        selected_agent = self.agents[category]

        if memory_request:

            print(
                "\n[Router] Direct Memory Routing"
            )

        print(
            f"\n[Router] Selected: "
            f"{selected_agent.name}"
        )

        result = selected_agent.execute(
            task,
            history
        )

        result["category"] = category

        return result

    # ==========================================
    # LIST AVAILABLE AGENTS
    # ==========================================

    def list_agents(self):

        return [
            agent.get_info()
            for agent in self.agents.values()
        ]