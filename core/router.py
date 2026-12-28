"""
AgentOS - Intelligent Agent Router

Advanced Memory Routing and
Multi-Agent Task Classification

Developed by Sahil Muneer Nowsheri
"""

from core.llm import LLMEngine

from agents.base_agent import BaseAgent

from agents.general_agent import GeneralAgent

from agents.coding_agent import CodingAgent

from agents.research_agent import ResearchAgent

from agents.planning_agent import PlanningAgent


class AgentRouter:

    def __init__(self):

        self.engine = LLMEngine()

        self.agents = {

            "general": GeneralAgent(),

            "coding": CodingAgent(),

            "research": ResearchAgent(),

            "planning": PlanningAgent()

        }

    # ==========================================
    # INTELLIGENT TASK CLASSIFICATION
    # ==========================================

    def classify_task(
        self,
        task,
        history=None
    ):

        # Direct routing for memory questions.
        # Avoid unnecessary LLM classification.

        if BaseAgent.is_memory_question(task):

            return "general"

        # AI-based task classification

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

        # Include only relevant conversation messages.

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

        messages.append({

            "role": "user",

            "content": task

        })

        result = self.engine.generate(messages)

        if result.get("success"):

            category = (

                result.get("response", "")

                .strip()

                .lower()

                .strip("`.* \n")

            )

            if category in self.agents:

                return category

        # Default fallback

        return "general"

    # ==========================================
    # ROUTE USER REQUEST
    # ==========================================

    def route(
        self,
        task,
        history=None
    ):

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

        # Pass only current conversation history.

        result = selected_agent.execute(

            task,

            history

        )

        result["category"] = category

        return result

    # ==========================================
    # LIST REGISTERED AGENTS
    # ==========================================

    def list_agents(self):

        return [

            agent.get_info()

            for agent in self.agents.values()

        ]