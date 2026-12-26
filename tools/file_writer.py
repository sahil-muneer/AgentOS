
from pathlib import Path

from tools.base_tool import BaseTool


class FileWriterTool(BaseTool):

    ALLOWED_EXTENSIONS = {
        ".txt",
        ".md",
        ".csv",
        ".json",
        ".py",
        ".html",
        ".css",
        ".xml",
        ".yaml",
        ".yml"
    }

    MAX_FILE_SIZE = 100 * 1024

    def __init__(self):

        super().__init__(
            name="file_writer",
            description="Create text files inside the AgentOS workspace."
        )

        self.workspace = (
            Path(__file__).resolve().parent.parent / "workspace"
        )

        self.workspace.mkdir(
            parents=True,
            exist_ok=True
        )

    def execute(self, filename="", content=""):

        try:

            if not isinstance(filename, str):
                return self.failure(
                    "Filename must be text."
                )

            if not isinstance(content, str):
                return self.failure(
                    "Content must be text."
                )

            filename = filename.strip()

            if not filename:
                return self.failure(
                    "Filename cannot be empty."
                )

            requested_path = Path(filename)

            if requested_path.anchor or ":" in filename:
                return self.failure(
                    "Absolute paths are not allowed."
                )

            if ".." in requested_path.parts:
                return self.failure(
                    "Path traversal is not allowed."
                )

            workspace = self.workspace.resolve()

            file_path = (
                workspace / requested_path
            ).resolve()

            if not file_path.is_relative_to(workspace):
                return self.failure(
                    "Access outside the workspace is not allowed."
                )

            if file_path.suffix.lower() not in self.ALLOWED_EXTENSIONS:
                return self.failure(
                    "Unsupported file type."
                )

            if file_path.exists():
                return self.failure(
                    "File already exists. Overwriting is disabled."
                )

            encoded_content = content.encode("utf-8")

            if len(encoded_content) > self.MAX_FILE_SIZE:
                return self.failure(
                    "Content exceeds the 100 KB size limit."
                )

            file_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            with file_path.open("xb") as file:
                file.write(encoded_content)

            return self.success({
                "filename": str(
                    file_path.relative_to(workspace)
                ),
                "size_bytes": len(encoded_content),
                "characters": len(content),
                "lines": len(content.splitlines()),
                "message": "File created successfully."
            })

        except FileExistsError:
            return self.failure(
                "File already exists. Overwriting is disabled."
            )

        except Exception as error:
            return self.failure(error)
