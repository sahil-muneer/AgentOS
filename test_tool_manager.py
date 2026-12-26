
from tools.tool_manager import ToolManager


manager = ToolManager()

print("=" * 65)
print("AGENTOS - TOOL MANAGER TEST")
print("=" * 65)

print("\nREGISTERED TOOLS:\n")

for tool in manager.list_tools():
    print(tool)


calculator_result = manager.execute_tool(
    "calculator",
    expression="25 * 4 + 10"
)

system_result = manager.execute_tool(
    "system_info"
)

invalid_tool = manager.execute_tool(
    "unknown_tool"
)

invalid_calculation = manager.execute_tool(
    "calculator",
    expression="10 / 0"
)

missing_file = manager.execute_tool(
    "file_reader",
    filename=""
)


test_cases = [
    (
        "Four tools registered",
        manager.tool_count() == 4
    ),
    (
        "Calculator registered",
        manager.has_tool("calculator")
    ),
    (
        "File Reader registered",
        manager.has_tool("file_reader")
    ),
    (
        "File Writer registered",
        manager.has_tool("file_writer")
    ),
    (
        "System Information registered",
        manager.has_tool("system_info")
    ),
    (
        "Retrieve existing tool",
        manager.get_tool("calculator") is not None
    ),
    (
        "Retrieve unknown tool",
        manager.get_tool("unknown_tool") is None
    ),
    (
        "List all tools",
        len(manager.list_tools()) == 4
    ),
    (
        "Calculator execution",
        calculator_result.get("success") is True
        and isinstance(
            calculator_result.get("result"), dict
        )
        and calculator_result["result"].get("answer") == 110
    ),
    (
        "System Information execution",
        system_result.get("success") is True
    ),
    (
        "Unknown tool handling",
        invalid_tool.get("success") is False
    ),
    (
        "Invalid calculation handling",
        invalid_calculation.get("success") is False
    ),
    (
        "Invalid filename handling",
        missing_file.get("success") is False
    )
]


passed = 0

print("\nTEST RESULTS")

for index, (name, condition) in enumerate(
    test_cases,
    start=1
):

    if condition:
        passed += 1
        status = "PASS"
    else:
        status = "FAIL"

    print(f"\nTest {index}: {name}")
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
