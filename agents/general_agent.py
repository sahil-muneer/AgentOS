
from agents.base_agent import BaseAgent


class GeneralAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            name="General Agent",
            description="General AI assistance and conversation.",
            system_prompt=(
                "You are the General Agent of AgentOS, "
                "an AI application developed by Sahil. "
                "Answer general questions and assist users. "
                "Use conversation history when relevant. "
                "Be helpful, accurate and concise. "
                "Do not claim capabilities you do not have."
            )
        )
