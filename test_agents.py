
from agents.general_agent import GeneralAgent
from agents.coding_agent import CodingAgent
from agents.research_agent import ResearchAgent
from agents.planning_agent import PlanningAgent


agents = [
    (
        GeneralAgent(),
        "Introduce yourself in two sentences."
    ),
    (
        CodingAgent(),
        "Write a Python program to add two numbers."
    ),
    (
        ResearchAgent(),
        "Explain artificial intelligence in three points."
    ),
    (
        PlanningAgent(),
        "Create a three-day Python learning plan."
    )
]


print("=" * 60)
print("       AGENTOS - MULTI-AGENT TEST")
print("=" * 60)

passed = 0

for agent, task in agents:

    print("\n" + "=" * 60)
    print("Agent:", agent.name)
    print("Task:", task)
    print("-" * 60)

    result = agent.execute(task)

    if result["success"]:
        passed += 1
        print("Status: PASSED")
        print("\nResponse:")
        print(result["response"])

    else:
        print("Status: FAILED")
        print("Error:", result["response"])

    print(
        "\nResponse Time:",
        result["response_time"],
        "seconds"
    )


print("\n" + "=" * 60)
print("          FINAL TEST RESULTS")
print("=" * 60)
print("Total Agents:", len(agents))
print("Passed:", passed)
print("Failed:", len(agents) - passed)
print("=" * 60)
