
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.file_writer import FileWriterTool


writer = FileWriterTool()

with TemporaryDirectory() as temp_dir:

    root = Path(temp_dir)

    writer.workspace = root / "workspace"
    writer.workspace.mkdir()

    workspace = writer.workspace

    (workspace / "existing.txt").write_text(
        "Original content",
        encoding="utf-8"
    )

    test_cases = [
        (
            "Create text file",
            "hello.txt",
            "Hello from AgentOS!",
            True
        ),
        (
            "Create Markdown file",
            "notes.md",
            "# AgentOS Documentation",
            True
        ),
        (
            "Create Python file",
            "program.py",
            'print("Hello AgentOS")',
            True
        ),
        (
            "Create JSON file",
            "student.json",
            '{"name": "Sahil"}',
            True
        ),
        (
            "Create nested file",
            "reports/report.txt",
            "AgentOS Report",
            True
        ),
        (
            "Empty filename",
            "",
            "Test",
            False
        ),
        (
            "Path traversal",
            "../outside.txt",
            "Blocked",
            False
        ),
        (
            "Absolute path",
            str(root / "outside.txt"),
            "Blocked",
            False
        ),
        (
            "Unsupported extension",
            "program.exe",
            "Blocked",
            False
        ),
        (
            "Overwrite existing file",
            "existing.txt",
            "Modified content",
            False
        ),
        (
            "Excessive file size",
            "large.txt",
            "A" * (101 * 1024),
            False
        ),
        (
            "Invalid content type",
            "invalid.txt",
            12345,
            False
        )
    ]

    passed = 0

    print("=" * 65)
    print("AGENTOS - FILE WRITER TOOL TEST")
    print("=" * 65)

    for index, (
        name,
        filename,
        content,
        expected
    ) in enumerate(test_cases, start=1):

        result = writer.execute(
            filename=filename,
            content=content
        )

        correct = result["success"] == expected

        if expected and correct:

            created_file = workspace / filename

            correct = (
                created_file.exists()
                and created_file.read_text(
                    encoding="utf-8"
                ) == content
            )

        if name == "Overwrite existing file":

            correct = correct and (
                (workspace / "existing.txt").read_text(
                    encoding="utf-8"
                ) == "Original content"
            )

        if name in ("Path traversal", "Absolute path"):

            correct = correct and not (
                root / "outside.txt"
            ).exists()

        if correct:
            passed += 1
            status = "PASS"
        else:
            status = "FAIL"

        print(f"\nTest {index}: {name}")
        print(f"Result: {result}")
        print(f"Status: {status}")

    print("\n" + "=" * 65)
    print(f"Total Tests: {len(test_cases)}")
    print(f"Passed: {passed}")
    print(f"Failed: {len(test_cases) - passed}")
    print(
        f"Success Rate: "
        f"{passed / len(test_cases) * 100:.2f}%"
    )
    print("=" * 65)

    if passed != len(test_cases):
        raise SystemExit(1)
