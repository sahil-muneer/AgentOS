from core.agent_service import AgentService


def show_help():

    print("\nAVAILABLE COMMANDS")
    print("-" * 50)

    print("/help    - Show available commands")
    print("/agents  - List available AI agents")
    print("/tools   - List available tools")
    print("/history - View conversation history")
    print("/memory  - View saved user facts")
    print("/clear   - Clear saved memory")
    print("/status  - View system status")
    print("/exit    - Close AgentOS")


def show_banner(service):

    status = service.get_status()

    print("=" * 60)
    print("                    AGENTOS")
    print("       INTELLIGENT MULTI-AGENT AI SYSTEM")
    print(f"               VERSION {status['version']}")
    print(f"              Developed by {status['developer']}")
    print("=" * 60)

    print("\nModel:", status["model"])
    print("Execution:", status["execution_mode"])
    print("Available Agents:", status["available_agents"])
    print("Available Tools:", status["available_tools"])
    print("Saved Messages:", status["saved_messages"])

    show_help()


def show_agents(service):

    print("\nAVAILABLE AI AGENTS")
    print("=" * 50)

    agents = service.get_agents()

    for index, agent in enumerate(agents, start=1):

        print(f"\n{index}. {agent['name']}")
        print("Description:", agent["description"])

    print("\nTotal Agents:", len(agents))
    print("=" * 50)


def show_tools(service):

    print("\nAGENTOS - AVAILABLE TOOLS")
    print("=" * 50)

    tools = service.get_tools()

    for index, tool in enumerate(tools, start=1):

        print(f"\n{index}. {tool.get('name', 'Unknown')}")

        print(
            "Description:",
            tool.get("description", "Not available")
        )

    print("\nTotal Tools:", len(tools))
    print("=" * 50)


def show_history(service):

    history = service.get_history()

    if not history:

        print("\nNo saved conversation history.")
        return

    print("\nCONVERSATION HISTORY")
    print("=" * 60)

    for message in history:

        role = message["role"].upper()
        content = message["content"]

        print(f"\n{role}: {content}")

    print("=" * 60)


def show_memory(service):

    memory = service.get_memory()

    print("\nAGENTOS - PERSISTENT MEMORY")
    print("=" * 50)

    facts = memory["facts"]

    if not facts:

        print("No user facts saved yet.")

    else:

        for key, value in facts.items():

            print(f"{key}: {value}")

    print("\nSaved Messages:", memory["saved_messages"])
    print("=" * 50)


def show_status(service):

    status = service.get_status()
    stats = status["statistics"]

    print("\nAGENTOS SYSTEM STATUS")
    print("=" * 50)

    print("Application:", status["application"])
    print("Version:", status["version"])
    print("Developer:", status["developer"])
    print("AI Model:", status["model"])
    print("Execution Mode:", status["execution_mode"])

    print("Available Agents:", status["available_agents"])
    print("Available Tools:", status["available_tools"])
    print("Saved Messages:", status["saved_messages"])

    print("\nSESSION STATISTICS")
    print("-" * 50)

    print("Session Tasks:", stats["session_tasks"])
    print("Successful Tasks:", stats["successful_tasks"])
    print("Failed Tasks:", stats["failed_tasks"])

    print(
        f"Success Rate: {stats['success_rate']:.2f}%"
    )

    print("\nEXECUTION STATISTICS")
    print("-" * 50)

    print("AI Agent Tasks:", stats["agent_tasks"])
    print("Tool Tasks:", stats["tool_tasks"])

    print(
        "Successful Tool Tasks:",
        stats["successful_tool_tasks"]
    )

    print(
        "Failed Tool Tasks:",
        stats["failed_tool_tasks"]
    )

    print(
        f"Tool Success Rate: "
        f"{stats['tool_success_rate']:.2f}%"
    )

    print("=" * 50)


def display_result(result):

    print("\n" + "=" * 60)

    execution_mode = result.get(
        "execution_mode",
        "unknown"
    )

    if execution_mode == "tool":

        print("Tool:", result.get("tool", "Unknown"))
        print("Execution Mode: Local Tool")

    elif execution_mode == "agent":

        print("Agent:", result.get("agent", "Unknown"))
        print("Category:", result.get("category", "Unknown"))
        print("Execution Mode: AI Agent")

    print("-" * 60)

    if result.get("success"):

        print("\n" + str(result.get("response", "")))
        print("\nStatus: SUCCESS")

    else:

        print(
            "\nError:",
            result.get("error", "Unknown execution error.")
        )

        print("\nStatus: FAILED")

    print("-" * 60)

    if result.get("model") is not None:

        print("Model:", result["model"])

    if result.get("response_time") is not None:

        print(
            "Agent Response Time:",
            result["response_time"],
            "seconds"
        )

    if result.get("total_execution_time") is not None:

        print(
            "Total Execution Time:",
            result["total_execution_time"],
            "seconds"
        )

    print("=" * 60)


def main():

    service = AgentService()

    show_banner(service)

    commands = {
        "/help": show_help,
        "/agents": lambda: show_agents(service),
        "/tools": lambda: show_tools(service),
        "/history": lambda: show_history(service),
        "/memory": lambda: show_memory(service),
        "/status": lambda: show_status(service)
    }

    while True:

        try:

            user_input = input("\nYou: ").strip()

            if not user_input:

                continue

            command = user_input.lower()

            if command == "/exit":

                print("\nAgentOS: Goodbye! See you soon.")
                break

            if command == "/clear":

                confirmation = input(
                    "Delete saved history? (y/n): "
                ).strip().lower()

                if confirmation == "y":

                    result = service.clear_memory()
                    print(result["message"])

                else:

                    print("Operation cancelled.")

                continue

            if command in commands:

                commands[command]()
                continue

            if command.startswith("/"):

                print(
                    "Unknown command. "
                    "Type /help for available commands."
                )

                continue

            print("\n[AgentOS] Analyzing request...")

            result = service.process_request(user_input)

            display_result(result)

        except KeyboardInterrupt:

            print("\nAgentOS stopped by user.")
            break

        except EOFError:

            print("\nAgentOS closed.")
            break

        except Exception as error:

            print("\nUnexpected error:", error)


if __name__ == "__main__":

    main()