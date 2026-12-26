
from core.tool_router import ToolRouter


router = ToolRouter()

test_cases = [
    ("Calculate 25 * 4 + 10", "calculator"),
    ("Compute 100 / 5", "calculator"),
    ("Evaluate 2 ** 8", "calculator"),
    ("50 + 25", "calculator"),
    ("Read notes.txt", "file_reader"),
    ("Read file report.md", "file_reader"),
    (
        "Create hello.txt containing Hello World",
        "file_writer"
    ),
    (
        "Write file demo.txt with content AgentOS",
        "file_writer"
    ),
    ("Show my system information", "system_info"),
    ("What is my Python version?", "system_info"),
    ("What is the current time?", "system_info"),
    ("Explain machine learning", None),
    ("Write a Python program", None),
    ("What is my name?", None),
    ("Create a study plan", None),
    ("", None)
]

passed = 0

print("=" * 65)
print("AGENTOS - TOOL ROUTER TEST")
print("=" * 65)

for index, (task, expected) in enumerate(
    test_cases,
    start=1
):

    result = router.route(task)

    actual = (
        result.get("tool")
        if result is not None
        else None
    )

    condition = actual == expected

    # Verify extracted arguments as well.

    if index == 1:
        condition = condition and (
            result["arguments"]["expression"]
            == "25 * 4 + 10"
        )

    if index == 5:
        condition = condition and (
            result["arguments"]["filename"]
            == "notes.txt"
        )

    if index == 7:
        condition = condition and (
            result["arguments"]["filename"]
            == "hello.txt"
            and result["arguments"]["content"]
            == "Hello World"
        )

    if condition:
        passed += 1
        status = "PASS"
    else:
        status = "FAIL"

    print(f"\nTest {index}: {task!r}")
    print(f"Expected: {expected}")
    print(f"Actual: {actual}")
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
