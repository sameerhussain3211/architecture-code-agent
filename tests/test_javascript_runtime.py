
from pathlib import Path

import pytest

from tools.runtime_manager import RuntimeManager


def create_file(path):

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.touch()

    return path


def configure_linux_runtime(
    tmp_path,
    monkeypatch
):

    runtime_directory = (
        tmp_path / "node_runtime"
    )

    node = create_file(
        runtime_directory / "bin" / "node"
    )

    npm = create_file(
        runtime_directory / "bin" / "npm"
    )

    npm_cli = create_file(
        runtime_directory
        / "lib"
        / "node_modules"
        / "npm"
        / "bin"
        / "npm-cli.js"
    )

    def fake_which(name):

        executables = {
            "node": str(node),
            "npm": str(npm)
        }

        return executables.get(name)

    monkeypatch.setattr(
        "tools.runtime_manager.shutil.which",
        fake_which
    )

    manager = RuntimeManager()

    manager.is_linux = True
    manager.is_windows = False

    return manager, node, npm, npm_cli


def test_detect_linux_node(
    tmp_path,
    monkeypatch
):

    manager, node, _, _ = (
        configure_linux_runtime(
            tmp_path,
            monkeypatch
        )
    )

    assert manager.get_node_executable() == (
        node.resolve()
    )

    assert manager.is_node_available() is True


def test_detect_linux_runtime_directory(
    tmp_path,
    monkeypatch
):

    manager, node, _, _ = (
        configure_linux_runtime(
            tmp_path,
            monkeypatch
        )
    )

    assert manager.get_node_runtime_directory() == (
        node.parent.parent.resolve()
    )


def test_detect_linux_npm(
    tmp_path,
    monkeypatch
):

    manager, _, npm, _ = (
        configure_linux_runtime(
            tmp_path,
            monkeypatch
        )
    )

    assert manager.get_npm_executable() == (
        npm.absolute()
    )


def test_detect_linux_npm_cli(
    tmp_path,
    monkeypatch
):

    manager, _, _, npm_cli = (
        configure_linux_runtime(
            tmp_path,
            monkeypatch
        )
    )

    assert manager.get_npm_cli_script() == (
        npm_cli.resolve()
    )

    assert manager.is_npm_available() is True


def test_missing_node(monkeypatch):

    monkeypatch.setattr(
        "tools.runtime_manager.shutil.which",
        lambda name: None
    )

    manager = RuntimeManager()

    with pytest.raises(FileNotFoundError):

        manager.get_node_executable()

    assert manager.is_node_available() is False


def test_missing_npm_cli(
    tmp_path,
    monkeypatch
):

    manager, _, _, npm_cli = (
        configure_linux_runtime(
            tmp_path,
            monkeypatch
        )
    )

    npm_cli.unlink()

    with pytest.raises(FileNotFoundError):

        manager.get_npm_cli_script()

    assert manager.is_npm_available() is False


def test_detect_windows_node(
    tmp_path,
    monkeypatch
):

    runtime_directory = (
        tmp_path / "nodejs"
    )

    node = create_file(
        runtime_directory / "node.exe"
    )

    monkeypatch.setattr(
        "tools.runtime_manager.shutil.which",
        lambda name: (
            str(node)
            if name == "node.exe"
            else None
        )
    )

    manager = RuntimeManager()

    manager.is_windows = True
    manager.is_linux = False

    assert manager.get_node_executable() == (
        node.resolve()
    )

    assert manager.get_node_runtime_directory() == (
        runtime_directory.resolve()
    )


def test_detect_windows_npm(
    tmp_path,
    monkeypatch
):

    runtime_directory = (
        tmp_path / "nodejs"
    )

    node = create_file(
        runtime_directory / "node.exe"
    )

    npm = create_file(
        runtime_directory / "npm.cmd"
    )

    npm_cli = create_file(
        runtime_directory
        / "node_modules"
        / "npm"
        / "bin"
        / "npm-cli.js"
    )

    monkeypatch.setattr(
        "tools.runtime_manager.shutil.which",
        lambda name: (
            str(node)
            if name == "node.exe"
            else None
        )
    )

    manager = RuntimeManager()

    manager.is_windows = True
    manager.is_linux = False

    assert manager.get_npm_executable() == (
        npm.absolute()
    )

    assert manager.get_npm_cli_script() == (
        npm_cli.resolve()
    )


def test_runtime_information(
    tmp_path,
    monkeypatch
):

    manager, node, npm, npm_cli = (
        configure_linux_runtime(
            tmp_path,
            monkeypatch
        )
    )

    information = (
        manager.get_runtime_information()
    )

    assert information["node_available"] is True
    assert information["npm_available"] is True

    assert information["node_executable"] == (
        str(node.resolve())
    )

    assert information["npm_executable"] == (
        str(npm.absolute())
    )

    assert information["npm_cli_script"] == (
        str(npm_cli.resolve())
    )

    # Existing Python runtime must remain available.

    assert information["runtime_available"] is True

    assert information["python_executable"] is not None


def test_missing_javascript_preserves_python(
    monkeypatch
):

    monkeypatch.setattr(
        "tools.runtime_manager.shutil.which",
        lambda name: None
    )

    manager = RuntimeManager()

    information = (
        manager.get_runtime_information()
    )

    assert information["node_available"] is False
    assert information["npm_available"] is False

    assert information["node_error"] is not None
    assert information["npm_error"] is not None

    assert information["runtime_available"] is True

    assert Path(
        information["python_executable"]
    ).is_file()
