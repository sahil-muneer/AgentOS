
from core.llm import LLMEngine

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

    def classify_task(self, task, history=None):

        system_prompt = """
You are the Master Router of AgentOS.

Classify the user's request into exactly one category:

general: greetings, personal conversation, general assistance.
coding: programming, debugging, software development.
research: explanations, topic analysis, summaries.
planning: schedules, roadmaps, study plans, task planning.

Use conversation history when relevant.

Return ONLY one word:
general, coding, research, or planning.

Do not provide explanations.
"""

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        if history:
            messages.extend(history[-4:])

        messages.append({
            "role": "user",
            "content": task
        })

        result = self.engine.generate(messages)

        if result["success"]:
            category = (
                result["response"]
                .strip()
                .lower()
                .strip("`.* \n")
            )

            if category in self.agents:
                return category

        return "general"

    def route(self, task, history=None):

        category = self.classify_task(task, history)

        selected_agent = self.agents[category]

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

    def list_agents(self):

        return [
            agent.get_info()
            for agent in self.agents.values()
        ]
