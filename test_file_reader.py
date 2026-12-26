
from tempfile import TemporaryDirectory
from pathlib import Path

from tools.file_reader import FileReaderTool


reader = FileReaderTool()

with TemporaryDirectory() as temp_dir:

    root = Path(temp_dir)

    reader.workspace = root / "workspace"
    reader.workspace.mkdir()

    workspace = reader.workspace

    (workspace / "sample.txt").write_text(
        "Welcome to AgentOS.",
        encoding="utf-8"
    )

    (workspace / "notes.md").write_text(
        "# AgentOS Documentation",
        encoding="utf-8"
    )

    (workspace / "large.txt").write_text(
        "A" * (101 * 1024),
        encoding="utf-8"
    )

    (workspace / "blocked.exe").write_bytes(b"test")

    (workspace / "folder.txt").mkdir()

    (root / "outside.txt").write_text(
        "Private information",
        encoding="utf-8"
    )

    (workspace / "invalid.txt").write_bytes(b"\xff\xfe")

    test_cases = [
        ("Read text file", "sample.txt", True),
        ("Read Markdown file", "notes.md", True),
        ("Missing file", "missing.txt", False),
        ("Empty filename", "", False),
        ("Path traversal", "../outside.txt", False),
        ("Absolute path", str(root / "outside.txt"), False),
        ("Unsupported extension", "blocked.exe", False),
        ("Large file", "large.txt", False),
        ("Directory instead of file", "folder.txt", False),
        ("Invalid UTF-8", "invalid.txt", False)
    ]

    passed = 0

    print("=" * 65)
    print("AGENTOS - FILE READER TOOL TEST")
    print("=" * 65)

    for index, (name, filename, expected) in enumerate(
        test_cases, start=1
    ):

        result = reader.execute(filename)

        correct = result["success"] == expected

        if name == "Read text file" and correct:
            correct = (
                result["result"]["content"]
                == "Welcome to AgentOS."
            )

        if name == "Read Markdown file" and correct:
            correct = (
                result["result"]["content"]
                == "# AgentOS Documentation"
            )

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
    print(f"Success Rate: {passed / len(test_cases) * 100:.2f}%")
    print("=" * 65)

    if passed != len(test_cases):
        raise SystemExit(1)
