
from tools.calculator import CalculatorTool
from tools.file_reader import FileReaderTool
from tools.file_writer import FileWriterTool
from tools.system_info import SystemInfoTool


class ToolManager:

    def __init__(self):

        self.tools = {}

        self.register_tool(CalculatorTool())
        self.register_tool(FileReaderTool())
        self.register_tool(FileWriterTool())
        self.register_tool(SystemInfoTool())

    def register_tool(self, tool):

        if tool.name in self.tools:
            raise ValueError(
                f"Tool already registered: {tool.name}"
            )

        self.tools[tool.name] = tool

    def get_tool(self, tool_name):

        return self.tools.get(tool_name)

    def list_tools(self):

        return [
            tool.get_info()
            for tool in self.tools.values()
        ]

    def tool_count(self):

        return len(self.tools)

    def has_tool(self, tool_name):

        return tool_name in self.tools

    def execute_tool(self, tool_name, **kwargs):

        tool = self.get_tool(tool_name)

        if tool is None:

            return {
                "success": False,
                "tool": tool_name,
                "error": "Tool not found."
            }

        try:

            return tool.execute(**kwargs)

        except Exception as error:

            return {
                "success": False,
                "tool": tool_name,
                "error": str(error)
            }
