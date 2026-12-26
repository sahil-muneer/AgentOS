
from tools.calculator import CalculatorTool


calculator = CalculatorTool()

test_cases = [
    ("25 + 15", True, 40),
    ("100 - 35", True, 65),
    ("25 * 4", True, 100),
    ("144 / 12", True, 12),
    ("2 ^ 10", True, 1024),
    ("17 % 5", True, 2),
    ("(25 + 15) * 3", True, 120),
    ("10 / 0", False, None),
    ("hello", False, None),
    ("__import__('os')", False, None),
    ("2 ** 10000", False, None),
    ("", False, None)
]

passed = 0

print("=" * 65)
print("AGENTOS - CALCULATOR TOOL TEST")
print("=" * 65)

for index, (expression, expected_success, expected_answer) in enumerate(
    test_cases, start=1
):

    result = calculator.execute(expression)

    correct = result["success"] == expected_success

    if expected_success and correct:
        correct = result["result"]["answer"] == expected_answer

    if correct:
        passed += 1
        status = "PASS"
    else:
        status = "FAIL"

    print(f"\nTest {index}: {expression!r}")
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
