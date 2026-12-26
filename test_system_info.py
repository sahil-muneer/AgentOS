
import platform

from datetime import datetime

from tools.system_info import SystemInfoTool


tool = SystemInfoTool()

result = tool.execute()

data = result.get("result", {})

if not isinstance(data, dict):
    data = {}

disk = data.get("disk", {})

test_cases = [
    (
        "Successful execution",
        result.get("success") is True
    ),
    (
        "Correct tool name",
        result.get("tool") == "system_info"
    ),
    (
        "Operating system",
        data.get("operating_system") == platform.system()
    ),
    (
        "OS version",
        bool(data.get("os_version"))
    ),
    (
        "Processor architecture",
        bool(data.get("architecture"))
    ),
    (
        "Python version",
        data.get("python_version")
        == platform.python_version()
    ),
    (
        "CPU core count",
        isinstance(data.get("cpu_cores"), int)
        and data["cpu_cores"] > 0
    ),
    (
        "Total disk storage",
        disk.get("total_gb", 0) > 0
    ),
    (
        "Valid disk storage",
        disk.get("free_gb", -1) >= 0
        and disk.get("used_gb", -1) >= 0
        and abs(
            disk.get("total_gb", 0)
            - disk.get("used_gb", 0)
            - disk.get("free_gb", 0)
        ) <= 0.02
    ),
    (
        "Valid disk percentage",
        0 <= disk.get("used_percentage", -1) <= 100
    ),
    (
        "Current date",
        data.get("date")
        == datetime.now().strftime("%Y-%m-%d")
    ),
    (
        "Time information",
        bool(data.get("time"))
    )
]

passed = 0

print("=" * 65)
print("AGENTOS - SYSTEM INFORMATION TOOL TEST")
print("=" * 65)

print("\nSYSTEM INFORMATION:\n")

for key, value in data.items():
    print(f"{key}: {value}")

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
