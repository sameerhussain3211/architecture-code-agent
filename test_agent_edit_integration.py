
import json

from types import SimpleNamespace
from unittest.mock import patch

from agent.agent import CodingAgent


class MockDeepSeekClient:

    def __init__(self, responses):

        self.responses = iter(responses)
        self.requests = []

    def chat(self, **kwargs):

        self.requests.append(kwargs)

        return next(self.responses)


def tool_response(name, arguments, call_id="call_1"):

    message = SimpleNamespace(
        content=None,
        tool_calls=[
            SimpleNamespace(
                id=call_id,
                function=SimpleNamespace(
                    name=name,
                    arguments=json.dumps(arguments)
                )
            )
        ]
    )

    def model_dump(exclude_none=True):

        return {
            "role": "assistant",
            "tool_calls": [
                {
                    "id": call_id,
                    "type": "function",
                    "function": {
                        "name": name,
                        "arguments": json.dumps(arguments)
                    }
                }
            ]
        }

    message.model_dump = model_dump

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=message,
                finish_reason="tool_calls"
            )
        ]
    )


def final_response():

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="Task completed.",
                    tool_calls=None
                ),
                finish_reason="stop"
            )
        ]
    )


def create_agent(tmp_path, old_text, new_text):

    client = MockDeepSeekClient([
        tool_response(
            "edit_file",
            {
                "file_path": "main.py",
                "old_text": old_text,
                "new_text": new_text
            }
        ),
        final_response()
    ])

    with patch(
        "agent.agent.DeepSeekClient",
        return_value=client
    ):

        agent = CodingAgent(tmp_path)

    agent.files.write_file(
        "main.py",
        "score = 5\nlevel = 1\n"
    )

    return agent, client


def test_edit_tool_registered(tmp_path):

    agent, client = create_agent(
        tmp_path, "score = 5", "score = 10"
    )

    assert "edit_file" in agent.tool_map

    schemas = {
        tool["function"]["name"]: tool["function"]
        for tool in agent.tools
    }

    assert "edit_file" in schemas

    required = schemas["edit_file"]["parameters"]["required"]

    assert set(required) == {
        "file_path",
        "old_text",
        "new_text"
    }


def test_successful_agent_edit(tmp_path):

    agent, client = create_agent(
        tmp_path, "score = 5", "score = 10"
    )

    report = agent.run(
        "Update the score.",
        max_steps=5
    )

    assert report == "Task completed."

    assert agent.files.read_file("main.py") == (
        "score = 10\nlevel = 1\n"
    )

    assert agent.tool_history[0]["success"] is True
    assert agent.tool_history[0]["changed"] is True


def test_edit_counts_as_progress(tmp_path):

    agent, client = create_agent(
        tmp_path, "score = 5", "score = 10"
    )

    agent.run("Update the score.", max_steps=5)

    summary = agent.progress_monitor.get_summary()

    assert "main.py" in summary["modified_files"]

    assert summary["steps_without_progress"] == 0


def test_identical_edit_not_progress(tmp_path):

    agent, client = create_agent(
        tmp_path, "score = 5", "score = 5"
    )

    agent.run("Inspect the score.", max_steps=5)

    assert agent.tool_history[0]["success"] is True
    assert agent.tool_history[0]["changed"] is False

    summary = agent.progress_monitor.get_summary()

    assert summary["modified_files"] == []
    assert summary["steps_without_progress"] == 1


def test_failed_edit_not_progress(tmp_path):

    agent, client = create_agent(
        tmp_path, "score = 999", "score = 10"
    )

    agent.run("Attempt an invalid edit.", max_steps=5)

    assert agent.tool_history[0]["success"] is False
    assert agent.tool_history[0]["changed"] is False

    assert agent.files.read_file("main.py") == (
        "score = 5\nlevel = 1\n"
    )

    summary = agent.progress_monitor.get_summary()

    assert summary["modified_files"] == []
    assert summary["steps_without_progress"] == 1


def test_edit_result_returned_to_model(tmp_path):

    agent, client = create_agent(
        tmp_path, "score = 5", "score = 10"
    )

    agent.run("Update the score.", max_steps=5)

    assert len(client.requests) == 2

    messages = client.requests[1]["messages"]

    tool_messages = [
        message for message in messages
        if message.get("role") == "tool"
    ]

    assert len(tool_messages) == 1

    result = tool_messages[0]

    assert result["tool_call_id"] == "call_1"

    content = json.loads(result["content"])

    assert content["success"] is True
    assert content["changed"] is True
