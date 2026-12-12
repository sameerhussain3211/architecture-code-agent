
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

        assert executable.is_file()

        assert executable == Path(
            sys.executable
        ).absolute()


def test_development_application_directory():

    with patch.object(
        sys, "frozen", False, create=True
    ):

        manager = RuntimeManager()

        directory = manager.get_application_directory()

        assert directory.is_dir()

        assert (directory / "tools").is_dir()


def test_runtime_information():

    with patch.object(
        sys, "frozen", False, create=True
    ):

        manager = RuntimeManager()

        information = manager.get_runtime_information()

        assert information["runtime_available"]

        assert information["python_executable"]

        assert information["error"] is None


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
        patch.object(sys, "platform", "win32"),
        patch.object(
            sys, "frozen", True, create=True
        ),
        patch.object(
            sys, "executable", str(application)
        )
    ):

        manager = RuntimeManager()

        assert manager.is_windows

        assert manager.is_frozen

        assert (
            manager.get_python_executable()
            == python_executable
        )


def test_missing_bundled_runtime(tmp_path):

    application = tmp_path / "CodingAgent.exe"

    application.touch()

    with (
        patch.object(sys, "platform", "win32"),
        patch.object(
            sys, "frozen", True, create=True
        ),
        patch.object(
            sys, "executable", str(application)
        )
    ):

        manager = RuntimeManager()

        with pytest.raises(FileNotFoundError):

            manager.get_python_executable()


def test_missing_runtime_information(tmp_path):

    application = tmp_path / "CodingAgent.exe"

    application.touch()

    with (
        patch.object(sys, "platform", "win32"),
        patch.object(
            sys, "frozen", True, create=True
        ),
        patch.object(
            sys, "executable", str(application)
        )
    ):

        manager = RuntimeManager()

        information = manager.get_runtime_information()

        assert not information["runtime_available"]

        assert information["error"] is not None


def test_unsupported_frozen_platform():

    with (
        patch.object(sys, "platform", "darwin"),
        patch.object(
            sys, "frozen", True, create=True
        )
    ):

        manager = RuntimeManager()

        with pytest.raises(RuntimeError):

            manager.get_python_executable()


def test_linux_platform_detection():

    with patch.object(sys, "platform", "linux"):

        manager = RuntimeManager()

        assert manager.is_linux

        assert not manager.is_windows


def test_windows_platform_detection():

    with patch.object(sys, "platform", "win32"):

        manager = RuntimeManager()

        assert manager.is_windows

        assert not manager.is_linux
