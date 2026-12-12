
import json
import tempfile

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from agent.agent import CodingAgent
from agent.budget_manager import BudgetManager
from agent.context_manager import ContextManager


# Create a fresh workspace

Path("generated_projects").mkdir(exist_ok=True)

workspace = tempfile.mkdtemp(
    prefix="context_integration_",
    dir="generated_projects"
)


# Initialize the agent

budget = BudgetManager(budget=0.10)

agent = CodingAgent(
    workspace=workspace,
    budget_manager=budget,
    api_key="mock-test-key"
)


# Use smaller limits to trigger compression
# during this controlled test.

agent.context_manager = ContextManager(
    max_tool_output_chars=12000,
    recent_tool_results=1,
    compressed_output_chars=500
)


# Create large source files

large_content = (
    "# Example Python source code\n" * 300
)

agent.files.write_file(
    "example_one.py",
    large_content
)

agent.files.write_file(
    "example_two.py",
    large_content
)


# Simulate an assistant message returned by the API

class MockMessage:

    def __init__(self, content=None, tool_calls=None):

        self.content = content
        self.tool_calls = tool_calls

    def model_dump(self, exclude_none=False):

        data = {
            "role": "assistant",
            "content": self.content
        }

        if self.tool_calls:

            data["tool_calls"] = [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": (
                            call.function.arguments
                        )
                    }
                }
                for call in self.tool_calls
            ]

        if exclude_none:

            data = {
                key: value
                for key, value in data.items()
                if value is not None
            }

        return data


def create_tool_response(call_id, filename):

    tool_call = SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name="read_file",
            arguments=json.dumps({
                "file_path": filename
            })
        )
    )

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason="tool_calls",
                message=MockMessage(
                    tool_calls=[tool_call]
                )
            )
        ]
    )


def create_final_response():

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                finish_reason="stop",
                message=MockMessage(
                    content="Mock task completed."
                )
            )
        ]
    )


# Simulate three API responses

mock_responses = [
    create_tool_response(
        "call_1",
        "example_one.py"
    ),
    create_tool_response(
        "call_2",
        "example_two.py"
    ),
    create_final_response()
]


print("========== CONTEXT INTEGRATION ==========")

with patch.object(
    agent.llm,
    "chat",
    side_effect=mock_responses
) as mock_chat:

    result = agent.run(
        "Inspect both example files.",
        max_steps=5
    )

    assert mock_chat.call_count == 3

    # Inspect the actual messages passed
    # to the mocked LLM client.

    final_messages = (
        mock_chat.call_args_list[-1]
        .kwargs["messages"]
    )


# Verify agent completion

assert result == "Mock task completed."

print("\nAgent execution: PASSED")


# Verify context history

assert len(agent.context_history) == 3

print("\n========== CONTEXT HISTORY ==========")

print(json.dumps(
    agent.context_history,
    indent=2
))


# Verify that context compression occurred

assert any(
    entry["characters_saved"] > 0
    for entry in agent.context_history
)

print("\nContext compression: PASSED")


# Verify the actual API input

tool_messages = [
    message
    for message in final_messages
    if message["role"] == "tool"
]

assert len(tool_messages) == 2

assert "characters omitted" in (
    tool_messages[0]["content"]
)

assert tool_messages[1]["content"] == large_content

print("Optimized API input: PASSED")


# Verify tool call relationships

assert tool_messages[0]["tool_call_id"] == "call_1"
assert tool_messages[1]["tool_call_id"] == "call_2"

print("Tool call integrity: PASSED")


# Verify original execution history is preserved

assert len(agent.tool_history) == 2

for entry in agent.tool_history:

    assert entry["result"] == large_content

print("Original tool history preservation: PASSED")


# Confirm no actual API credits were consumed

assert budget.get_summary()["requests"] == 0

assert (
    budget.get_summary()["estimated_cost_usd"] == 0
)

print("Zero API cost verification: PASSED")

print("\nAll context integration tests passed!")
