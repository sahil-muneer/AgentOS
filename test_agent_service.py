from unittest.mock import MagicMock, patch

from core.agent_service import AgentService


def run_tests():

    passed = 0
    failed = 0

    with patch("core.agent_service.ChatMemory") as mock_memory:

        memory = mock_memory.return_value

        memory.get_recent_messages.return_value = []
        memory.get_user_facts.return_value = {}
        memory.get_history.return_value = []
        memory.count_messages.return_value = 0

        service = AgentService()

        def check(name, condition):

            nonlocal passed, failed

            print(f"\nTest {passed + failed + 1}: {name}")

            if condition:
                passed += 1
                print("Status: PASS")
            else:
                failed += 1
                print("Status: FAIL")

        print("=" * 60)
        print("AGENTOS - SERVICE LAYER TESTING")
        print("=" * 60)

        # Test 1: Initialization
        check(
            "Service initialization",
            isinstance(service, AgentService)
        )

        # Test 2: Application name
        status = service.get_status()

        check(
            "Application name",
            status["application"] == "AgentOS"
        )

        # Test 3: Agent count
        check(
            "Available agents",
            status["available_agents"] == 4
        )

        # Test 4: Tool count
        check(
            "Available tools",
            status["available_tools"] == 4
        )

        # Test 5: Initial statistics
        check(
            "Initial session statistics",
            status["statistics"]["session_tasks"] == 0
        )

        # Test 6: Calculator
        result = service.process_request(
            "Calculate 100 * 5"
        )

        check(
            "Calculator execution",
            result.get("success") is True
            and "Answer: 500" in result.get("response", "")
        )

        # Test 7: Automatic tool routing
        check(
            "Automatic tool routing",
            result.get("execution_mode") == "tool"
            and result.get("tool") == "calculator"
        )

        # Test 8: Local execution
        check(
            "Execution without AI model",
            result.get("model") == "Not required"
        )

        # Test 9: Execution time
        check(
            "Execution time tracking",
            result.get("total_execution_time", -1) >= 0
        )

        # Test 10: Invalid calculation
        result = service.process_request(
            "Calculate 10 / 0"
        )

        check(
            "Division by zero handling",
            result.get("success") is False
        )

        # Test 11: Empty input
        result = service.process_request("")

        check(
            "Empty input handling",
            result.get("success") is False
        )

        # Test 12: Invalid input type
        result = service.process_request(None)

        check(
            "Invalid input type handling",
            result.get("success") is False
        )

        # Test 13: Interface command
        result = service.process_request("/help")

        check(
            "Interface command separation",
            result.get("success") is False
        )

        # Test 14: Session statistics
        stats = service.get_status()["statistics"]

        check(
            "Session task tracking",
            stats["session_tasks"] == 2
        )

        # Test 15: Successful tasks
        check(
            "Successful task tracking",
            stats["successful_tasks"] == 1
        )

        # Test 16: Failed tasks
        check(
            "Failed task tracking",
            stats["failed_tasks"] == 1
        )

        # Test 17: Success rate
        check(
            "Success rate calculation",
            stats["success_rate"] == 50.0
        )

        # Test 18: Agent execution with mock
        service.router.route = MagicMock(
            return_value={
                "success": True,
                "agent": "General Agent",
                "category": "general",
                "response": "Hello from AgentOS!",
                "model": "qwen2.5:3b",
                "response_time": 0.1
            }
        )

        result = service.process_request("Hello")

        check(
            "AI agent execution path",
            result.get("success") is True
            and result.get("execution_mode") == "agent"
        )

        # Test 19: Memory integration
        check(
            "Conversation memory integration",
            memory.add_message.call_count == 4
        )

        # Test 20: Memory status
        result = service.get_memory()

        check(
            "Memory status retrieval",
            "facts" in result
            and "saved_messages" in result
        )

        # Test 21: History retrieval
        check(
            "Conversation history retrieval",
            service.get_history() == []
        )

        # Test 22: Safe memory clearing
        result = service.clear_memory()

        check(
            "Memory clearing with mock",
            result.get("success") is True
            and memory.clear_memory.called
        )

        # Test 23: Agent listing
        check(
            "Agent listing",
            len(service.get_agents()) == 4
        )

        # Test 24: Tool listing
        check(
            "Tool listing",
            len(service.get_tools()) == 4
        )

    total = passed + failed

    success_rate = (
        passed / total * 100 if total else 0
    )

    print("\n" + "=" * 60)
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {success_rate:.2f}%")
    print("=" * 60)

    return failed


if __name__ == "__main__":
    raise SystemExit(1 if run_tests() else 0)