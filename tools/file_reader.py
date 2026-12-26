
from pathlib import Path

from tools.base_tool import BaseTool


class FileReaderTool(BaseTool):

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
            name="file_reader",
            description="Read text files from the AgentOS workspace."
        )

        self.workspace = (
            Path(__file__).resolve().parent.parent / "workspace"
        )

        self.workspace.mkdir(parents=True, exist_ok=True)

    def execute(self, filename=""):

        try:

            if not isinstance(filename, str):
                return self.failure("Filename must be text.")

            filename = filename.strip()

            if not filename:
                return self.failure("Filename cannot be empty.")

            requested_path = Path(filename)

            if requested_path.anchor or ":" in filename:
                return self.failure(
                    "Absolute paths are not allowed."
                )

            workspace = self.workspace.resolve()

            file_path = (workspace / requested_path).resolve()

            if not file_path.is_relative_to(workspace):
                return self.failure(
                    "Access outside the workspace is not allowed."
                )

            if file_path.suffix.lower() not in self.ALLOWED_EXTENSIONS:
                return self.failure(
                    "Unsupported file type."
                )

            if not file_path.exists():
                return self.failure("File does not exist.")

            if not file_path.is_file():
                return self.failure("The path is not a file.")

            with file_path.open("rb") as file:
                raw_content = file.read(self.MAX_FILE_SIZE + 1)

            if len(raw_content) > self.MAX_FILE_SIZE:
                return self.failure(
                    "File exceeds the 100 KB size limit."
                )

            content = raw_content.decode("utf-8-sig")

            return self.success({
                "filename": str(file_path.relative_to(workspace)),
                "size_bytes": len(raw_content),
                "characters": len(content),
                "lines": len(content.splitlines()),
                "content": content
            })

        except UnicodeDecodeError:
            return self.failure(
                "The file is not valid UTF-8 text."
            )

        except Exception as error:
            return self.failure(error)
