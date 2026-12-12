
import json

from copy import deepcopy

from agent.context_manager import ContextManager


manager = ContextManager(
    max_tool_output_chars=12000,
    recent_tool_results=2,
    compressed_output_chars=1500
)


# Simulate a growing agent conversation

messages = [
    {
        "role": "system",
        "content": "You are an autonomous coding agent."
    },
    {
        "role": "user",
        "content": "Implement the supplied architecture."
    }
]


# Simulate 10 large tool responses

for index in range(10):

    tool_call_id = f"call_{index}"

    messages.append({
        "role": "assistant",
        "content": None,
        "tool_calls": [
            {
                "id": tool_call_id,
                "type": "function",
                "function": {
                    "name": "read_file",
                    "arguments": json.dumps({
                        "file_path": f"file_{index}.py"
                    })
                }
            }
        ]
    })

    messages.append({
        "role": "tool",
        "tool_call_id": tool_call_id,
        "content": (
            f"FILE {index} START\n"
            + "Example Python source code.\n" * 400
            + f"\nFILE {index} END"
        )
    })


original_copy = deepcopy(messages)


# Prepare compressed context

prepared = manager.prepare_messages(
    messages
)

statistics = manager.get_statistics(
    messages,
    prepared
)

print("========== CONTEXT STATISTICS ==========")

print(json.dumps(
    statistics,
    indent=2
))


# Verify original conversation is unchanged

assert messages == original_copy

print("\nOriginal conversation preservation: PASSED")


# Verify system and user messages are unchanged

assert prepared[0] == messages[0]
assert prepared[1] == messages[1]

print("System and user message preservation: PASSED")


# Verify message count remains unchanged

assert len(prepared) == len(messages)

print("Message count preservation: PASSED")


# Verify assistant tool calls and tool IDs

for original, compressed in zip(
    messages,
    prepared
):

    assert (
        original["role"]
        == compressed["role"]
    )

    if original["role"] == "assistant":

        assert (
            original["tool_calls"]
            == compressed["tool_calls"]
        )

    if original["role"] == "tool":

        assert (
            original["tool_call_id"]
            == compressed["tool_call_id"]
        )

print("Tool call integrity: PASSED")


# Verify older tool outputs were compressed

old_tool_results = [
    message
    for message in prepared
    if message["role"] == "tool"
][:-2]

for message in old_tool_results:

    assert len(message["content"]) < 1600

    assert "characters omitted" in message["content"]

print("Older tool output compression: PASSED")


# Verify recent outputs were preserved

original_recent = [
    message
    for message in messages
    if message["role"] == "tool"
][-2:]

prepared_recent = [
    message
    for message in prepared
    if message["role"] == "tool"
][-2:]

assert original_recent == prepared_recent

print("Recent tool output preservation: PASSED")


# Verify context reduction

assert statistics["reduction_percentage"] > 50

print("Context size reduction: PASSED")


print("\nAll context manager tests passed!")
