
import json
from copy import deepcopy

from agent.context_manager import ContextManager


def make_call(call_id, name, arguments):

    return {
        "id": call_id,
        "type": "function",
        "function": {
            "name": name,
            "arguments": json.dumps(arguments)
        }
    }


def make_assistant(*calls):

    return {
        "role": "assistant",
        "content": None,
        "tool_calls": list(calls)
    }


def make_result(call_id, content="Success"):

    return {
        "role": "tool",
        "tool_call_id": call_id,
        "content": content
    }


def get_arguments(message, index=0):

    return json.loads(
        message["tool_calls"][index]
        ["function"]["arguments"]
    )


def make_manager():

    return ContextManager(
        recent_source_calls=1,
        compressed_source_chars=600
    )


def test_old_write_compressed():

    manager = make_manager()

    source = "print('hello')\n" * 1000

    messages = [
        make_assistant(
            make_call(
                "call_1",
                "write_file",
                {
                    "file_path": "main.py",
                    "content": source
                }
            )
        ),
        make_result("call_1"),
        make_assistant(
            make_call(
                "call_2",
                "write_file",
                {
                    "file_path": "helper.py",
                    "content": source
                }
            )
        ),
        make_result("call_2")
    ]

    prepared = manager.prepare_messages(messages)

    old = get_arguments(prepared[0])
    recent = get_arguments(prepared[2])

    assert len(old["content"]) < len(source)
    assert old["file_path"] == "main.py"
    assert recent["content"] == source


def test_old_edit_compressed():

    manager = ContextManager(
        recent_source_calls=0
    )

    messages = [
        make_assistant(
            make_call(
                "edit_1",
                "edit_file",
                {
                    "file_path": "main.py",
                    "old_text": "a" * 5000,
                    "new_text": "b" * 5000
                }
            )
        ),
        make_result("edit_1")
    ]

    prepared = manager.prepare_messages(messages)

    arguments = get_arguments(prepared[0])

    assert len(arguments["old_text"]) < 5000
    assert len(arguments["new_text"]) < 5000
    assert arguments["file_path"] == "main.py"


def test_original_history_unchanged():

    manager = ContextManager(
        recent_source_calls=0
    )

    messages = [
        make_assistant(
            make_call(
                "call_1",
                "write_file",
                {
                    "file_path": "main.py",
                    "content": "x" * 10000
                }
            )
        ),
        make_result("call_1")
    ]

    original = deepcopy(messages)

    manager.prepare_messages(messages)

    assert messages == original


def test_tool_call_integrity():

    manager = ContextManager(
        recent_source_calls=0
    )

    messages = [
        make_assistant(
            make_call(
                "call_1",
                "write_file",
                {
                    "file_path": "main.py",
                    "content": "x" * 10000
                }
            )
        ),
        make_result("call_1")
    ]

    prepared = manager.prepare_messages(messages)

    call = prepared[0]["tool_calls"][0]

    assert call["id"] == "call_1"
    assert call["type"] == "function"
    assert call["function"]["name"] == "write_file"

    assert prepared[1]["tool_call_id"] == call["id"]

    assert isinstance(
        get_arguments(prepared[0]),
        dict
    )

    assert len(prepared) == len(messages)


def test_incomplete_call_preserved():

    manager = ContextManager(
        recent_source_calls=0
    )

    messages = [
        make_assistant(
            make_call(
                "pending",
                "write_file",
                {
                    "file_path": "main.py",
                    "content": "x" * 10000
                }
            )
        )
    ]

    prepared = manager.prepare_messages(messages)

    assert prepared == messages


def test_small_source_preserved():

    manager = ContextManager(
        recent_source_calls=0
    )

    messages = [
        make_assistant(
            make_call(
                "small",
                "write_file",
                {
                    "file_path": "main.py",
                    "content": "print('Hello')"
                }
            )
        ),
        make_result("small")
    ]

    prepared = manager.prepare_messages(messages)

    assert prepared == messages


def test_non_source_calls_preserved():

    manager = ContextManager(
        recent_source_calls=0
    )

    messages = [
        make_assistant(
            make_call(
                "read_1",
                "read_file",
                {"file_path": "main.py"}
            )
        ),
        make_result("read_1", "print('Hello')")
    ]

    prepared = manager.prepare_messages(messages)

    assert prepared == messages


def test_failed_edit_outcome_preserved():

    manager = ContextManager(
        recent_source_calls=0
    )

    messages = [
        make_assistant(
            make_call(
                "edit_1",
                "edit_file",
                {
                    "file_path": "main.py",
                    "old_text": "x" * 5000,
                    "new_text": "y" * 5000
                }
            )
        ),
        make_result(
            "edit_1",
            "Tool error: ValueError: old_text not found"
        )
    ]

    prepared = manager.prepare_messages(messages)

    assert prepared[1] == messages[1]

    arguments = get_arguments(prepared[0])

    assert "omitted" in arguments["old_text"]


def test_multiple_calls_in_one_message():

    manager = make_manager()

    messages = [
        make_assistant(
            make_call(
                "call_1",
                "write_file",
                {
                    "file_path": "a.py",
                    "content": "a" * 5000
                }
            ),
            make_call(
                "call_2",
                "write_file",
                {
                    "file_path": "b.py",
                    "content": "b" * 5000
                }
            )
        ),
        make_result("call_1"),
        make_result("call_2")
    ]

    prepared = manager.prepare_messages(messages)

    first = get_arguments(prepared[0], 0)
    second = get_arguments(prepared[0], 1)

    assert len(first["content"]) < 5000
    assert second["content"] == "b" * 5000

    assert len(prepared[0]["tool_calls"]) == 2


def test_system_and_user_preserved():

    manager = make_manager()

    messages = [
        {
            "role": "system",
            "content": "System instructions"
        },
        {
            "role": "user",
            "content": "Generate a desktop game"
        }
    ]

    prepared = manager.prepare_messages(messages)

    assert prepared == messages


def test_large_generation_context_reduction():

    manager = ContextManager(
        recent_source_calls=4,
        compressed_source_chars=600
    )

    messages = [
        {
            "role": "system",
            "content": "You are a coding agent."
        },
        {
            "role": "user",
            "content": "Generate a complete game."
        }
    ]

    for index in range(20):

        call_id = f"call_{index}"

        messages.append(
            make_assistant(
                make_call(
                    call_id,
                    "write_file",
                    {
                        "file_path": f"file_{index}.py",
                        "content": "x" * 5000
                    }
                )
            )
        )

        messages.append(
            make_result(call_id)
        )

    prepared = manager.prepare_messages(messages)

    statistics = manager.get_statistics(
        messages,
        prepared
    )

    print("\nSOURCE CONTEXT STATISTICS")

    print(
        json.dumps(
            statistics,
            indent=2
        )
    )

    assert statistics["reduction_percentage"] > 60

    assert len(prepared) == len(messages)
