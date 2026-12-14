
import os

from unittest.mock import patch

import pytest

from tools.command_tools import CommandTools


def create_windows_tools(tmp_path, allow=False):

    workspace = tmp_path / "workspace"

    tools = CommandTools(
        workspace,
        allow_windows_execution=allow
    )

    tools.is_linux = False
    tools.is_windows = True

    return tools


def test_windows_execution_disabled_by_default(tmp_path):

    tools = create_windows_tools(tmp_path)

    result = tools._execute(["main.py"])

    assert result["success"] is False

    assert "permission" in result["stderr"].lower()


def test_windows_command_construction(tmp_path):

    tools = create_windows_tools(
        tmp_path,
        allow=True
    )

    executable = tmp_path / "python.exe"
    executable.touch()

    with patch.object(
        tools.runtime,
        "get_python_executable",
        return_value=executable
    ):

        command = tools._build_windows_command(
            ["main.py"]
        )

    assert command[0] == str(executable)

    assert command[1:] == [
        "-E", "-s", "-B", "-u", "main.py"
    ]


def test_windows_execution_path(tmp_path):

    tools = create_windows_tools(tmp_path)

    file_path = tools.workspace / "main.py"
    file_path.touch()

    assert tools._execution_path(
        "main.py"
    ) == str(file_path.resolve())


def test_windows_path_traversal_rejected(tmp_path):

    tools = create_windows_tools(tmp_path)

    with pytest.raises(PermissionError):

        tools._execution_path("../private.py")


def test_windows_environment_excludes_secrets(tmp_path):

    tools = create_windows_tools(
        tmp_path,
        allow=True
    )

    executable = tmp_path / "python.exe"
    executable.touch()

    with (
        patch.dict(
            os.environ,
            {
                "DEEPSEEK_API_KEY": "fake-secret",
                "OPENAI_API_KEY": "fake-secret",
                "GITHUB_TOKEN": "fake-secret"
            }
        ),
        patch.object(
            tools.runtime,
            "get_python_executable",
            return_value=executable
        )
    ):

        environment = tools._get_windows_environment(
            tmp_path
        )

    assert "DEEPSEEK_API_KEY" not in environment
    assert "OPENAI_API_KEY" not in environment
    assert "GITHUB_TOKEN" not in environment

    assert environment["TEMP"] == str(tmp_path)


def test_windows_missing_runtime(tmp_path):

    tools = create_windows_tools(
        tmp_path,
        allow=True
    )

    with patch.object(
        tools.runtime,
        "get_python_executable",
        side_effect=FileNotFoundError(
            "Python runtime not found"
        )
    ):

        result = tools._execute(["main.py"])

    assert result["success"] is False

    assert "runtime not found" in result["stderr"]


def test_windows_python_execution(tmp_path):

    tools = create_windows_tools(
        tmp_path,
        allow=True
    )

    file_path = tools.workspace / "main.py"

    file_path.write_text(
        "print('Hello Windows')",
        encoding="utf-8"
    )

    with patch.object(
        tools,
        "_execute",
        return_value={"success": True}
    ) as execute:

        result = tools.run_python_file("main.py")

    assert result["success"]

    execute.assert_called_once_with(
        [str(file_path.resolve())],
        timeout=30
    )


def test_windows_pytest_command(tmp_path):

    tools = create_windows_tools(
        tmp_path,
        allow=True
    )

    tests_directory = tools.workspace / "tests"
    tests_directory.mkdir()

    with patch.object(
        tools,
        "_execute",
        return_value={"success": True}
    ) as execute:

        result = tools.run_tests("tests")

    assert result["success"]

    execute.assert_called_once_with(
        [
            "-m",
            "pytest",
            str(tests_directory.resolve()),
            "-q",
            "--tb=short",
            "--disable-warnings"
        ],
        timeout=120
    )


def test_unsupported_platform(tmp_path):

    tools = CommandTools(tmp_path / "workspace")

    tools.is_linux = False
    tools.is_windows = False

    result = tools._execute(["main.py"])

    assert result["success"] is False

    assert "not supported" in result["stderr"]


@pytest.mark.skipif(
    os.name == "nt",
    reason="Linux sandbox path mapping is Linux-specific"
)
def test_linux_execution_path(tmp_path):

    tools = CommandTools(tmp_path / "workspace")

    tools.is_linux = True
    tools.is_windows = False

    assert tools._execution_path(
        "main.py"
    ) == "/workspace/main.py"
