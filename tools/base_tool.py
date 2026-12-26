
from abc import ABC, abstractmethod


class BaseTool(ABC):

    def __init__(self, name, description):
        self.name = name
        self.description = description

    @abstractmethod
    def execute(self, **kwargs):
        """Execute the tool."""
        pass

    def get_info(self):
        return {
            "name": self.name,
            "description": self.description
        }

    def success(self, result):
        return {
            "success": True,
            "tool": self.name,
            "result": result
        }

    def failure(self, error):
        return {
            "success": False,
            "tool": self.name,
            "error": str(error)
        }
