
import json
import pytest

from tools.file_tools import FileTools
from agent.context_manager import ContextManager


MARKER = (
    "[Historical tool argument omitted: "
    "4200 characters. "
    "This is a compressed record, "
    "not executable source code.]"
)


def test_normal_source_write(tmp_path):
    tools = FileTools(tmp_path)

    tools.write_file(
        "main.js",
        "console.log('Hello');"
    )

    assert tools.read_file("main.js") == (
        "console.log('Hello');"
    )


def test_reject_compressed_new_file(tmp_path):
    tools = FileTools(tmp_path)

    with pytest.raises(ValueError):
        tools.write_file("main.js", MARKER)

    assert not (tmp_path / "main.js").exists()


def test_protect_existing_file(tmp_path):
    tools = FileTools(tmp_path)

    original = "const value = 10;"

    tools.write_file("main.js", original)

    with pytest.raises(ValueError):
        tools.write_file("main.js", MARKER)

    assert tools.read_file("main.js") == original


def test_reject_compressed_edit(tmp_path):
    tools = FileTools(tmp_path)

    tools.write_file("main.js", "const value = 10;")

    with pytest.raises(ValueError):
        tools.edit_file(
            "main.js",
            "const value = 10;",
            MARKER
        )

    assert tools.read_file("main.js") == (
        "const value = 10;"
    )


def test_reject_truncated_output(tmp_path):
    tools = FileTools(tmp_path)

    with pytest.raises(ValueError):
        tools.write_file(
            "main.py",
            "print('start')\n"
            "... OUTPUT TRUNCATED ...\n"
            "print('end')"
        )


def test_reject_truncated_context(tmp_path):
    tools = FileTools(tmp_path)

    with pytest.raises(ValueError):
        tools.write_file(
            "main.js",
            "const x = 1;\n"
            "... 500 characters omitted ...\n"
            "console.log(x);"
        )


def test_repair_existing_corrupted_file(tmp_path):
    tools = FileTools(tmp_path)

    # Simulate corruption from an older agent version.
    (tmp_path / "main.js").write_text(
        MARKER,
        encoding="utf-8"
    )

    result = tools.edit_file(
        "main.js",
        MARKER,
        "console.log('Repaired');"
    )

    assert result["success"] is True
    assert result["changed"] is True

    assert tools.read_file("main.js") == (
        "console.log('Repaired');"
    )


def test_preserve_historical_source_arguments():
    manager = ContextManager(
        recent_source_calls=0
    )

    source = "console.log('Hello');\n" * 100

    messages = [
        {
            "role": "assistant",
            "tool_calls": [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {
                        "name": "write_file",
                        "arguments": json.dumps({
                            "file_path": "main.js",
                            "content": source
                        })
                    }
                }
            ]
        },
        {
            "role": "tool",
            "tool_call_id": "call_1",
            "content": "File written successfully."
        }
    ]

    prepared = manager.prepare_messages(messages)

    arguments = json.loads(
        prepared[0]["tool_calls"][0]
        ["function"]["arguments"]
    )

    assert arguments["content"] == source


def test_tool_output_compression_still_works():
    manager = ContextManager(
        max_tool_output_chars=100
    )

    messages = [
        {
            "role": "tool",
            "tool_call_id": "call_1",
            "content": "A" * 5000
        }
    ]

    prepared = manager.prepare_messages(messages)

    assert len(prepared[0]["content"]) < 5000
    assert len(messages[0]["content"]) == 5000
