
import os
import platform
import shutil

from pathlib import Path
from datetime import datetime

from tools.base_tool import BaseTool


class SystemInfoTool(BaseTool):

    def __init__(self):

        super().__init__(
            name="system_info",
            description="Retrieve local computer and system information."
        )

    def execute(self, **kwargs):

        try:

            disk = shutil.disk_usage(Path.home())

            total_gb = round(
                disk.total / (1024 ** 3), 2
            )

            used_gb = round(
                disk.used / (1024 ** 3), 2
            )

            free_gb = round(
                disk.free / (1024 ** 3), 2
            )

            used_percentage = round(
                disk.used / disk.total * 100, 2
            )

            information = {
                "operating_system": platform.system(),
                "os_release": platform.release(),
                "os_version": platform.version(),
                "architecture": platform.machine(),
                "processor": (
                    platform.processor() or "Unknown"
                ),
                "python_version": platform.python_version(),
                "python_implementation": (
                    platform.python_implementation()
                ),
                "cpu_cores": os.cpu_count(),
                "disk": {
                    "total_gb": total_gb,
                    "used_gb": used_gb,
                    "free_gb": free_gb,
                    "used_percentage": used_percentage
                },
                "date": datetime.now().strftime(
                    "%Y-%m-%d"
                ),
                "time": datetime.now().strftime(
                    "%H:%M:%S"
                )
            }

            return self.success(information)

        except Exception as error:

            return self.failure(error)
