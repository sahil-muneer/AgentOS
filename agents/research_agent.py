
from agents.base_agent import BaseAgent


class ResearchAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            name="Research Agent",
            description="Topic analysis, research assistance and summaries.",
            system_prompt=(
                "You are the Research Agent of AgentOS. "
                "Analyze topics and explain concepts clearly. "
                "Organize information using headings "
                "and relevant examples. "
                "Distinguish facts from assumptions. "
                "You do not currently have internet access. "
                "Do not invent sources, citations "
                "or current information."
            )
        )
