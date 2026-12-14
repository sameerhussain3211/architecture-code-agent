
import pytest

from tools.file_tools import FileTools


@pytest.fixture
def file_tools(tmp_path):

    return FileTools(tmp_path / "workspace")


def test_targeted_edit(file_tools):

    file_tools.write_file(
        "main.py",
        "x = 5\ny = 20\n"
    )

    result = file_tools.edit_file(
        "main.py",
        "x = 5",
        "x = 10"
    )

    assert result["success"] is True
    assert result["changed"] is True

    assert file_tools.read_file(
        "main.py"
    ) == "x = 10\ny = 20\n"


def test_multiline_edit(file_tools):

    file_tools.write_file(
        "main.py",
        "def score():\n    return 5\n"
    )

    file_tools.edit_file(
        "main.py",
        "def score():\n    return 5",
        "def score():\n    return 10"
    )

    assert file_tools.read_file(
        "main.py"
    ) == "def score():\n    return 10\n"


def test_missing_old_text(file_tools):

    file_tools.write_file(
        "main.py",
        "x = 5"
    )

    with pytest.raises(ValueError):

        file_tools.edit_file(
            "main.py",
            "x = 100",
            "x = 10"
        )

    assert file_tools.read_file(
        "main.py"
    ) == "x = 5"


def test_ambiguous_match(file_tools):

    original = "x = 5\nx = 5\n"

    file_tools.write_file(
        "main.py",
        original
    )

    with pytest.raises(ValueError):

        file_tools.edit_file(
            "main.py",
            "x = 5",
            "x = 10"
        )

    assert file_tools.read_file(
        "main.py"
    ) == original


def test_missing_file(file_tools):

    with pytest.raises(FileNotFoundError):

        file_tools.edit_file(
            "missing.py",
            "old",
            "new"
        )


def test_empty_old_text(file_tools):

    file_tools.write_file(
        "main.py",
        "hello"
    )

    with pytest.raises(ValueError):

        file_tools.edit_file(
            "main.py",
            "",
            "new"
        )


def test_no_change(file_tools):

    file_tools.write_file(
        "main.py",
        "x = 5"
    )

    result = file_tools.edit_file(
        "main.py",
        "x = 5",
        "x = 5"
    )

    assert result["success"] is True
    assert result["changed"] is False


def test_delete_text(file_tools):

    file_tools.write_file(
        "main.py",
        "keep\nremove\n"
    )

    result = file_tools.edit_file(
        "main.py",
        "remove\n",
        ""
    )

    assert result["changed"] is True

    assert file_tools.read_file(
        "main.py"
    ) == "keep\n"


def test_path_traversal(file_tools):

    outside_file = (
        file_tools.workspace.parent
        / "outside.txt"
    )

    outside_file.write_text(
        "private",
        encoding="utf-8"
    )

    with pytest.raises(PermissionError):

        file_tools.edit_file(
            "../outside.txt",
            "private",
            "modified"
        )

    assert outside_file.read_text(
        encoding="utf-8"
    ) == "private"


def test_invalid_argument_type(file_tools):

    file_tools.write_file(
        "main.py",
        "x = 5"
    )

    with pytest.raises(TypeError):

        file_tools.edit_file(
            "main.py",
            5,
            "10"
        )

    with pytest.raises(TypeError):

        file_tools.edit_file(
            "main.py",
            "x = 5",
            10
        )


def test_nested_file(file_tools):

    file_tools.write_file(
        "src/models/game.py",
        "score = 0"
    )

    result = file_tools.edit_file(
        "src/models/game.py",
        "score = 0",
        "score = 10"
    )

    assert result["changed"] is True

    assert file_tools.read_file(
        "src/models/game.py"
    ) == "score = 10"


def test_unicode_content(file_tools):

    file_tools.write_file(
        "message.txt",
        "Welcome 🚀"
    )

    file_tools.edit_file(
        "message.txt",
        "Welcome",
        "Space Fractions"
    )

    assert file_tools.read_file(
        "message.txt"
    ) == "Space Fractions 🚀"
