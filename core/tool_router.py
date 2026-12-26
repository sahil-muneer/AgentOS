
import re


class ToolRouter:

    def __init__(self):

        self.system_requests = {
            "show my system information",
            "show system information",
            "show system info",
            "get system information",
            "what is my python version",
            "what is my operating system",
            "how much disk space do i have",
            "how many cpu cores do i have",
            "what is the current date",
            "what is the current time"
        }

    def route(self, task):

        if not isinstance(task, str):
            return None

        task = task.strip()

        if not task:
            return None

        normalized = task.lower().rstrip("?.")

        # System Information Tool

        if normalized in self.system_requests:

            return {
                "tool": "system_info",
                "arguments": {}
            }

        # Calculator Tool

        calculation = re.fullmatch(
            r"(?:calculate|compute|evaluate|solve)\s+(.+)",
            task,
            re.IGNORECASE
        )

        if calculation:

            expression = calculation.group(1).strip()

            return {
                "tool": "calculator",
                "arguments": {
                    "expression": expression
                }
            }

        # Direct mathematical expression

        if (
            re.fullmatch(r"[0-9\s+\-*/().%]+", task)
            and re.search(r"\d", task)
            and re.search(r"[+\-*/%]", task)
        ):

            return {
                "tool": "calculator",
                "arguments": {
                    "expression": task
                }
            }

        # File Reader Tool

        read_request = re.fullmatch(
            r'read\s+(?:file\s+)?["\']?'
            r'([^"\']+\.(?:txt|md|json|csv))["\']?',
            task,
            re.IGNORECASE
        )

        if read_request:

            filename = read_request.group(1).strip()

            return {
                "tool": "file_reader",
                "arguments": {
                    "filename": filename
                }
            }

        # File Writer Tool

        write_request = re.fullmatch(
            r'(?:create|write)\s+(?:file\s+)?'
            r'["\']?([^"\']+\.(?:txt|md|json|csv))'
            r'["\']?\s+(?:containing|with content)\s+(.+)',
            task,
            re.IGNORECASE | re.DOTALL
        )

        if write_request:

            filename = write_request.group(1).strip()
            content = write_request.group(2)

            return {
                "tool": "file_writer",
                "arguments": {
                    "filename": filename,
                    "content": content
                }
            }

        # Normal AI request

        return None
