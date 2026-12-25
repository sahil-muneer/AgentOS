from memory.chat_memory import ChatMemory

memory = ChatMemory()

print("=" * 50)
print("       AGENTOS - MEMORY TEST")
print("=" * 50)

facts = memory.get_user_facts()

print("\nSaved messages:", memory.count_messages())

print("\nExtracted user facts:")

for key, value in facts.items():
    print(f"{key}: {value}")

tests = [
    ("Name recall", facts.get("Name") == "Sahil"),
    (
        "Language recall",
        facts.get("Favourite programming language", "")
        .lower() == "python"
    )
]

passed = 0

for name, success in tests:
    print(
        f"\n{name}: "
        f"{'PASSED' if success else 'FAILED'}"
    )

    if success:
        passed += 1

print("\n" + "=" * 50)
print("Total Tests:", len(tests))
print("Passed:", passed)
print("Failed:", len(tests) - passed)
print("=" * 50)