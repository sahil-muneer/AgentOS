
from agents.base_agent import BaseAgent


class PlanningAgent(BaseAgent):

    def __init__(self):

        super().__init__(
            name="Planning Agent",
            description="Task planning, scheduling and project management.",
            system_prompt=(
                "You are the Planning Agent of AgentOS. "
                "Break complex goals into manageable tasks. "
                "Create realistic schedules, timelines "
                "and project roadmaps. "
                "Identify priorities and dependencies. "
                "Provide actionable step-by-step plans. "
                "Consider the user's available time "
                "and resources."
            )
        )
