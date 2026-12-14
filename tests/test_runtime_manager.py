
import sys

from pathlib import Path
from unittest.mock import patch

import pytest

from tools.runtime_manager import RuntimeManager


def test_development_runtime():

    with patch.object(
        sys, "frozen", False, create=True
    ):

        manager = RuntimeManager()

        executable = manager.get_python_executable()

        assert executable == Path(
            sys.executable
        ).absolute()

        assert executable.is_file()


def test_development_application_directory():

    with patch.object(
        sys, "frozen", False, create=True
    ):

        manager = RuntimeManager()

        directory = (
            manager.get_application_directory()
        )

        expected = Path(
            __file__
        ).resolve().parent.parent

        assert directory == expected

        assert directory.is_dir()

        assert (
            manager.get_bundled_runtime_directory()
            == expected / "runtime"
        )


def test_runtime_information():

    with patch.object(
        sys, "frozen", False, create=True
    ):

        manager = RuntimeManager()

        information = (
            manager.get_runtime_information()
        )

        assert information["runtime_available"] is True

        assert information["python_executable"] == str(
            Path(sys.executable).absolute()
        )

        assert information["error"] is None

        assert information["is_frozen"] is False

        assert information["platform"] == sys.platform

        assert "node_available" in information

        assert "npm_available" in information


def test_frozen_windows_runtime(tmp_path):

    application = tmp_path / "CodingAgent.exe"

    application.touch()

    runtime_directory = tmp_path / "runtime"

    runtime_directory.mkdir()

    python_executable = (
        runtime_directory / "python.exe"
    )

    python_executable.touch()

    with (
        patch.object(
            sys, "platform", "win32"
        ),

        patch.object(
            sys, "frozen", True, create=True
        ),

        patch.object(
            sys, "executable", str(application)
        )
    ):

        manager = RuntimeManager()

        assert manager.is_windows is True

        assert manager.is_frozen is True

        assert (
            manager.get_application_directory()
            == tmp_path.resolve()
        )

        assert (
            manager.get_bundled_runtime_directory()
            == runtime_directory.resolve()
        )

        assert (
            manager.get_python_executable()
            == python_executable.resolve()
        )


def test_missing_bundled_runtime(tmp_path):

    application = tmp_path / "CodingAgent.exe"

    application.touch()

    with (
        patch.object(
            sys, "platform", "win32"
        ),

        patch.object(
            sys, "frozen", True, create=True
        ),

        patch.object(
            sys, "executable", str(application)
        )
    ):

        manager = RuntimeManager()

        with pytest.raises(
            FileNotFoundError,
            match="Python runtime not found"
        ):

            manager.get_python_executable()


def test_missing_runtime_information(tmp_path):

    application = tmp_path / "CodingAgent.exe"

    application.touch()

    with (
        patch.object(
            sys, "platform", "win32"
        ),

        patch.object(
            sys, "frozen", True, create=True
        ),

        patch.object(
            sys, "executable", str(application)
        ),

        # Mock executable discovery because this
        # Windows environment is simulated on Linux.

        patch(
            "tools.runtime_manager.shutil.which",
            return_value=None
        )
    ):

        manager = RuntimeManager()

        information = (
            manager.get_runtime_information()
        )

        # Python runtime information.

        assert information["runtime_available"] is False

        assert information["python_executable"] is None

        assert information["error"] is not None

        assert "Python runtime not found" in (
            information["error"]
        )

        # Node.js runtime information.

        assert information["node_available"] is False

        assert information["node_executable"] is None

        assert information["node_runtime_directory"] is None

        assert information["node_error"] is not None

        # npm runtime information.

        assert information["npm_available"] is False

        assert information["npm_executable"] is None

        assert information["npm_cli_script"] is None

        assert information["npm_error"] is not None

        # Platform information.

        assert information["is_windows"] is True

        assert information["is_linux"] is False

        assert information["is_frozen"] is True


def test_unsupported_frozen_platform(tmp_path):

    application = tmp_path / "CodingAgent"

    application.touch()

    with (
        patch.object(
            sys, "platform", "linux"
        ),

        patch.object(
            sys, "frozen", True, create=True
        ),

        patch.object(
            sys, "executable", str(application)
        )
    ):

        manager = RuntimeManager()

        with pytest.raises(
            RuntimeError,
            match="Bundled runtime execution"
        ):

            manager.get_python_executable()


def test_linux_platform_detection():

    with patch.object(
        sys, "platform", "linux"
    ):

        manager = RuntimeManager()

        assert manager.platform == "linux"

        assert manager.is_linux is True

        assert manager.is_windows is False


def test_windows_platform_detection():

    with patch.object(
        sys, "platform", "win32"
    ):

        manager = RuntimeManager()

        assert manager.platform == "win32"

        assert manager.is_windows is True

        assert manager.is_linux is False
