from core.router import AgentRouter

router = AgentRouter()

test_cases = [
    ("Hello, how are you?", "general"),
    ("Write a Python program to add two numbers.", "coding"),
    ("Explain how artificial intelligence works.", "research"),
    ("Create a seven-day study schedule.", "planning"),
    ("Fix a syntax error in my JavaScript code.", "coding"),
    ("Create a roadmap for learning web development.", "planning"),
    ("Explain the difference between AI and ML.", "research"),
    ("What is my name?", "general")
]

passed = 0

print("=" * 60)
print("       AGENTOS - MASTER ROUTER TEST")
print("=" * 60)

for index, (task, expected) in enumerate(test_cases, start=1):
    actual = router.classify_task(task)
    success = actual == expected

    if success:
        passed += 1

    print(f"\nTest {index}")
    print("Task:", task)
    print("Expected:", expected)
    print("Actual:", actual)
    print("Status:", "PASSED" if success else "FAILED")
    print("-" * 60)

total = len(test_cases)
accuracy = passed / total * 100

print("\n" + "=" * 60)
print("          FINAL ROUTER RESULTS")
print("=" * 60)
print("Total Tests:", total)
print("Passed:", passed)
print("Failed:", total - passed)
print(f"Routing Accuracy: {accuracy:.2f}%")
print("=" * 60)