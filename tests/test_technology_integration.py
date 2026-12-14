
import json

from unittest.mock import patch

import pytest

from tools.command_tools import CommandTools
from agent.agent import CodingAgent


def create_file(workspace, filename, content=""):

    path = workspace / filename

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.write_text(
        content,
        encoding="utf-8"
    )

    return path


@pytest.fixture
def commands(tmp_path):

    return CommandTools(tmp_path)


@pytest.fixture
def javascript_commands(commands):

    backend = commands._javascript_backend()

    if not backend.runtime.is_linux:
        pytest.skip("Linux sandbox required.")

    if not backend.bwrap_path:
        pytest.skip("Bubblewrap unavailable.")

    if not backend.runtime.is_node_available():
        pytest.skip("Node.js unavailable.")

    return commands


def test_detect_technology(commands, tmp_path):

    create_file(
        tmp_path,
        "main.js",
        "const value = 10;"
    )

    result = commands.detect_technology()

    assert result["primary_language"] == "javascript"


def test_python_syntax_preserved(commands, tmp_path):

    create_file(
        tmp_path,
        "main.py",
        "value = 10"
    )

    result = commands.check_syntax()

    assert result["success"] is True

    assert result["checked_files"] == 1


def test_javascript_syntax_dispatch(
    javascript_commands,
    tmp_path
):

    create_file(
        tmp_path,
        "main.js",
        "const value = 10;"
    )

    result = javascript_commands.check_syntax()

    assert result["success"], result

    assert result["checked_files"] == 1

    assert "javascript" in result["language_results"]


def test_mixed_language_syntax(
    javascript_commands,
    tmp_path
):

    create_file(
        tmp_path,
        "main.py",
        "value = 10"
    )

    create_file(
        tmp_path,
        "main.js",
        "const value = 10;"
    )

    result = javascript_commands.check_syntax()

    assert result["success"], result

    assert result["checked_files"] == 2

    assert "python" in result["language_results"]

    assert "javascript" in result["language_results"]


def test_mixed_language_syntax_failure(
    javascript_commands,
    tmp_path
):

    create_file(
        tmp_path,
        "main.py",
        "value = 10"
    )

    create_file(
        tmp_path,
        "main.js",
        "const = ;"
    )

    result = javascript_commands.check_syntax()

    assert result["success"] is False

    assert result["error_count"] == 1

    assert result["language_results"]["python"][
        "success"
    ] is True

    assert result["language_results"]["javascript"][
        "success"
    ] is False


def test_javascript_execution_dispatch(
    javascript_commands,
    tmp_path
):

    create_file(
        tmp_path,
        "hello.js",
        'console.log("Agent JavaScript works");'
    )

    result = javascript_commands.run_javascript_file(
        "hello.js"
    )

    assert result["success"], result

    assert "Agent JavaScript works" in result["stdout"]


def test_javascript_test_dispatch(
    javascript_commands,
    tmp_path
):

    create_file(
        tmp_path,
        "package.json",
        json.dumps({
            "scripts": {
                "test": "node --test"
            }
        })
    )

    create_file(
        tmp_path,
        "calculator.test.js",
        """
const test = require('node:test');
const assert = require('node:assert/strict');

test('addition', () => {
    assert.equal(2 + 3, 5);
});
"""
    )

    result = javascript_commands.run_tests()

    assert result["success"], result

    assert "javascript" in result["language_results"]

    assert "addition" in result["stdout"]


def test_python_test_dispatch(commands, tmp_path):

    create_file(
        tmp_path,
        "test_calculator.py",
        "def test_add(): assert 2 + 3 == 5"
    )

    expected = {
        "success": True,
        "return_code": 0,
        "stdout": "1 passed",
        "stderr": ""
    }

    with patch.object(
        commands,
        "_run_python_tests",
        return_value=expected
    ) as mocked:

        result = commands.run_tests()

        mocked.assert_called_once_with(".", 120)

    assert result == expected


def test_mixed_test_dispatch(commands, tmp_path):

    create_file(
        tmp_path,
        "test_main.py",
        "def test_main(): assert True"
    )

    create_file(
        tmp_path,
        "main.test.js",
        "console.log('test');"
    )

    python_result = {
        "success": True,
        "return_code": 0,
        "stdout": "Python tests passed",
        "stderr": ""
    }

    javascript_result = {
        "success": False,
        "return_code": 1,
        "stdout": "",
        "stderr": "JavaScript tests failed"
    }

    with (
        patch.object(
            commands,
            "_run_python_tests",
            return_value=python_result
        ),
        patch(
            "tools.command_tools.JavaScriptBackend.run_tests",
            return_value=javascript_result
        )
    ):

        result = commands.run_tests()

    assert result["success"] is False

    assert result["return_code"] == 1

    assert result["language_results"]["python"][
        "success"
    ] is True

    assert result["language_results"]["javascript"][
        "success"
    ] is False


def test_windows_permission_propagation(tmp_path):

    commands = CommandTools(
        tmp_path,
        allow_windows_execution=False
    )

    backend = commands._javascript_backend()

    assert backend.allow_windows_execution is False

    permitted_commands = CommandTools(
        tmp_path,
        allow_windows_execution=True
    )

    permitted_backend = (
        permitted_commands._javascript_backend()
    )

    assert (
        permitted_backend.allow_windows_execution
        is True
    )


def test_agent_tool_registration(tmp_path):

    with patch("agent.agent.DeepSeekClient"):

        agent = CodingAgent(tmp_path)

    expected_tools = {
        "list_files",
        "read_file",
        "write_file",
        "edit_file",
        "detect_technology",
        "run_python_file",
        "run_javascript_file",
        "check_syntax",
        "run_tests"
    }

    registered_tools = {
        tool["function"]["name"]
        for tool in agent.tools
    }

    assert registered_tools == expected_tools

    assert set(agent.tool_map) == expected_tools

    for name in expected_tools:

        assert callable(agent.tool_map[name])


def test_agent_technology_tool(tmp_path):

    create_file(
        tmp_path,
        "main.js",
        "const value = 10;"
    )

    with patch("agent.agent.DeepSeekClient"):

        agent = CodingAgent(tmp_path)

    result = agent.tool_map["detect_technology"]()

    assert result["primary_language"] == "javascript"


def test_agent_javascript_tool(
    javascript_commands,
    tmp_path
):

    create_file(
        tmp_path,
        "hello.js",
        'console.log("Agent tool works");'
    )

    with patch("agent.agent.DeepSeekClient"):

        agent = CodingAgent(tmp_path)

    result = agent.tool_map["run_javascript_file"](
        file_path="hello.js"
    )

    assert result["success"], result

    assert "Agent tool works" in result["stdout"]
