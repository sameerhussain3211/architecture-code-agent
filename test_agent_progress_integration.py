
import json
import tempfile

from pathlib import Path
from unittest.mock import patch

from openai.types.chat import ChatCompletionMessage

from agent.agent import CodingAgent


class MockResponse:

    def __init__(self, message):

        self.choices = [
            type(
                "Choice",
                (),
                {
                    "message": message,
                    "finish_reason": (
                        "tool_calls"
                        if message.tool_calls
                        else "stop"
                    )
                }
            )()
        ]


class MockDeepSeekClient:

    def __init__(self, responses):

        self.responses = responses
        self.request_count = 0
        self.received_messages = []

    def chat(self, messages, **kwargs):

        self.received_messages.append(messages)

        if self.request_count >= len(self.responses):
            raise AssertionError(
                "Unexpected additional API request"
            )

        response = self.responses[self.request_count]

        self.request_count += 1

        return response


def tool_response(tool_name, arguments, call_id):

    message = ChatCompletionMessage(
        role="assistant",
        content=None,
        tool_calls=[
            {
                "id": call_id,
                "type": "function",
                "function": {
                    "name": tool_name,
                    "arguments": json.dumps(arguments)
                }
            }
        ]
    )

    return MockResponse(message)


def final_response(content):

    return MockResponse(
        ChatCompletionMessage(
            role="assistant",
            content=content
        )
    )


def create_agent(workspace, responses):

    client = MockDeepSeekClient(responses)

    with patch(
        "agent.agent.DeepSeekClient",
        return_value=client
    ):

        agent = CodingAgent(
            workspace=workspace
        )

    return agent, client


def check_tool_integrity(messages):

    pending = set()

    for message in messages:

        role = message.get("role")

        if role == "assistant":

            if pending:
                return False

            for call in message.get("tool_calls") or []:
                pending.add(call["id"])

        elif role == "tool":

            call_id = message.get("tool_call_id")

            if call_id not in pending:
                return False

            pending.remove(call_id)

        elif pending:

            return False

    return not pending


def main():

    checks = {}

    with tempfile.TemporaryDirectory() as directory:

        workspace = Path(directory)

        source = workspace / "main.py"

        source.write_text(
            "print('Original')\n",
            encoding="utf-8"
        )

        # ==========================================
        # TEST 1: Repeated file reading
        # ==========================================

        responses = [
            tool_response(
                "read_file",
                {"file_path": "main.py"},
                f"read_{i}"
            )
            for i in range(4)
        ]

        responses.append(
            final_response("Inspection completed.")
        )

        agent, client = create_agent(
            workspace,
            responses
        )

        report = agent.run(
            "Inspect main.py.",
            max_steps=10
        )

        checks["Repeated reading blocked"] = (
            agent.progress_monitor.blocked_calls == 1
        )

        checks["Blocked operation recorded"] = any(
            item.get("blocked", False)
            for item in agent.tool_history
        )

        checks["Final report returned"] = (
            report == "Inspection completed."
        )

        checks["Progress warning delivered"] = any(
            "PROGRESS MONITOR WARNING" in
            str(message.get("content", ""))
            for message in client.received_messages[-1]
        )

        checks["Tool message integrity preserved"] = all(
            check_tool_integrity(messages)
            for messages in client.received_messages
        )

        # ==========================================
        # TEST 2: Actual source modification
        # ==========================================

        responses = [
            tool_response(
                "write_file",
                {
                    "file_path": "main.py",
                    "content": "print('Updated')\n"
                },
                "write_1"
            ),
            final_response("File updated.")
        ]

        agent, client = create_agent(
            workspace,
            responses
        )

        agent.run(
            "Update main.py.",
            max_steps=5
        )

        checks["Actual file modification completed"] = (
            source.read_text(encoding="utf-8")
            == "print('Updated')\n"
        )

        checks["Modification tracked"] = (
            "main.py"
            in agent.progress_monitor.modified_files
        )

        checks["Modification resets inactivity"] = (
            agent.progress_monitor.steps_without_progress
            == 0
        )

        # ==========================================
        # TEST 3: Identical file write
        # ==========================================

        responses = [
            tool_response(
                "write_file",
                {
                    "file_path": "main.py",
                    "content": "print('Updated')\n"
                },
                "same_write"
            ),
            final_response("No changes necessary.")
        ]

        agent, client = create_agent(
            workspace,
            responses
        )

        agent.run(
            "Inspect existing implementation.",
            max_steps=5
        )

        checks["Identical write not counted as progress"] = (
            not agent.progress_monitor.modified_files
            and
            agent.progress_monitor.steps_without_progress
            == 1
        )

        # ==========================================
        # TEST 4: New file creation
        # ==========================================

        responses = [
            tool_response(
                "write_file",
                {
                    "file_path": "helper.py",
                    "content": "VALUE = 10\n"
                },
                "new_file"
            ),
            final_response("Helper created.")
        ]

        agent, client = create_agent(
            workspace,
            responses
        )

        agent.run(
            "Create helper.py.",
            max_steps=5
        )

        checks["New file successfully created"] = (
            (workspace / "helper.py").exists()
        )

        checks["New file counted as progress"] = (
            "helper.py"
            in agent.progress_monitor.modified_files
        )

        # ==========================================
        # TEST 5: Infinite reading loop
        # ==========================================

        responses = [
            tool_response(
                "read_file",
                {"file_path": "main.py"},
                f"loop_{i}"
            )
            for i in range(20)
        ]

        agent, client = create_agent(
            workspace,
            responses
        )

        stopped = False

        try:

            agent.run(
                "Improve the project.",
                max_steps=20
            )

        except RuntimeError as error:

            stopped = (
                "progress monitor"
                in str(error).lower()
            )

        checks["Unproductive loop terminated"] = stopped

        checks["Stopped after eight requests"] = (
            client.request_count == 8
        )

        checks["Unnecessary requests prevented"] = (
            client.request_count < len(responses)
        )

        checks["Original source remains intact"] = (
            source.read_text(encoding="utf-8")
            == "print('Updated')\n"
        )

    print("\n" + "=" * 60)
    print("AGENT PROGRESS INTEGRATION TEST")
    print("=" * 60)

    for name, success in checks.items():

        status = "PASSED" if success else "FAILED"

        print(f"{name}: {status}")

    passed = sum(checks.values())

    print("\n========== FINAL SUMMARY ==========")

    print(f"Passed: {passed}/{len(checks)}")
    print(f"Failed: {len(checks) - passed}")
    print("Actual API cost: $0.00")

    assert all(checks.values())

    print(
        "\nALL AGENT PROGRESS INTEGRATION "
        "TESTS PASSED."
    )


if __name__ == "__main__":
    main()
