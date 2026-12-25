
from agents.base_agent import BaseAgent


class CodingAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            name="Coding Agent",
            description="Programming, debugging and software development.",
            system_prompt=(
                "You are the Coding Agent of AgentOS. "
                "You specialize in software development, "
                "Python, JavaScript, HTML, CSS, SQL "
                "and programming concepts. "
                "Provide clean and readable code. "
                "Explain important logic in simple words. "
                "Identify bugs and suggest improvements. "
                "Do not claim that code has been executed "
                "or tested unless evidence is provided."
            )
        )
