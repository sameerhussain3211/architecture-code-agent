
import json

import pytest

from agent.verifier import ProjectVerifier


def create_file(workspace, filename, content):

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


def create_python_project(workspace):

    create_file(
        workspace,
        "calculator.py",
        "def add(a, b):\n    return a + b\n"
    )

    create_file(
        workspace,
        "test_calculator.py",
        """
from calculator import add

def test_add():
    assert add(2, 3) == 5
"""
    )

    create_file(
        workspace,
        "requirements.txt",
        "pytest"
    )

    create_file(
        workspace,
        "README.md",
        "# Python Calculator"
    )


def create_javascript_project(workspace):

    create_file(
        workspace,
        "calculator.js",
        """
module.exports.add = (a, b) => a + b;
"""
    )

    create_file(
        workspace,
        "calculator.test.js",
        """
const test = require('node:test');
const assert = require('node:assert/strict');
const { add } = require('./calculator');

test('addition', () => {
    assert.equal(add(2, 3), 5);
});
"""
    )

    create_file(
        workspace,
        "package.json",
        json.dumps({
            "name": "calculator",
            "version": "1.0.0",
            "scripts": {
                "test": "node --test"
            }
        })
    )

    create_file(
        workspace,
        "README.md",
        "# JavaScript Calculator"
    )


@pytest.fixture
def verifier(tmp_path):

    return ProjectVerifier(tmp_path)


@pytest.fixture
def javascript_verifier(verifier):

    backend = (
        verifier.commands._javascript_backend()
    )

    if not backend.runtime.is_linux:
        pytest.skip("Linux sandbox required.")

    if not backend.bwrap_path:
        pytest.skip("Bubblewrap unavailable.")

    if not backend.runtime.is_node_available():
        pytest.skip("Node.js unavailable.")

    return verifier


def test_python_project(verifier, tmp_path):

    create_python_project(tmp_path)

    result = verifier.verify()

    assert result["success"], result

    assert result["primary_language"] == "python"

    assert result["python_files"] == 2

    assert result["javascript_files"] == 0

    assert result["source_analysis"][
        "function_count"
    ] == 1

    assert result["test_analysis"][
        "test_function_count"
    ] == 1

    assert result["warning_count"] == 0


def test_javascript_project(
    javascript_verifier,
    tmp_path
):

    create_javascript_project(tmp_path)

    result = javascript_verifier.verify()

    assert result["success"], result

    assert result["primary_language"] == "javascript"

    assert result["python_files"] == 0

    assert result["javascript_files"] == 2

    assert result["source_files"] == [
        "calculator.js"
    ]

    assert result["test_files"] == [
        "calculator.test.js"
    ]

    assert "package.json" in (
        result["dependency_manifests"]
    )

    assert all(result["checks"].values())


def test_mixed_project(
    javascript_verifier,
    tmp_path
):

    create_python_project(tmp_path)

    create_javascript_project(tmp_path)

    result = javascript_verifier.verify()

    assert result["success"], result

    assert result["primary_language"] == "mixed"

    assert set(result["languages"]) == {
        "python",
        "javascript"
    }

    assert result["python_files"] == 2

    assert result["javascript_files"] == 2

    assert len(result["source_files"]) == 2

    assert len(result["test_files"]) == 2

    assert set(
        result["dependency_manifests"]
    ) == {
        "requirements.txt",
        "package.json"
    }


def test_javascript_syntax_failure(
    javascript_verifier,
    tmp_path
):

    create_javascript_project(tmp_path)

    create_file(
        tmp_path,
        "broken.js",
        "const = ;"
    )

    result = javascript_verifier.verify()

    assert result["success"] is False

    assert result["checks"][
        "syntax_check_passed"
    ] is False

    assert result["syntax_result"][
        "error_count"
    ] >= 1


def test_javascript_test_failure(
    javascript_verifier,
    tmp_path
):

    create_javascript_project(tmp_path)

    create_file(
        tmp_path,
        "calculator.js",
        """
module.exports.add = (a, b) => a - b;
"""
    )

    result = javascript_verifier.verify()

    assert result["success"] is False

    assert result["checks"][
        "syntax_check_passed"
    ] is True

    assert result["checks"][
        "automated_tests_passed"
    ] is False


def test_missing_javascript_manifest(
    javascript_verifier,
    tmp_path
):

    create_javascript_project(tmp_path)

    (tmp_path / "package.json").unlink()

    result = javascript_verifier.verify()

    assert result["success"] is False

    assert result["checks"][
        "dependency_manifest_exists"
    ] is False


def test_invalid_package_json(
    javascript_verifier,
    tmp_path
):

    create_javascript_project(tmp_path)

    create_file(
        tmp_path,
        "package.json",
        "{ invalid json"
    )

    result = javascript_verifier.verify()

    assert result["success"] is False

    assert result["checks"][
        "dependency_manifest_exists"
    ] is False

    assert result["technology"]["javascript"][
        "package_error"
    ]


def test_missing_readme(
    javascript_verifier,
    tmp_path
):

    create_javascript_project(tmp_path)

    (tmp_path / "README.md").unlink()

    result = javascript_verifier.verify()

    assert result["success"] is False

    assert result["checks"][
        "readme_exists"
    ] is False


def test_ignore_node_modules(
    javascript_verifier,
    tmp_path
):

    create_javascript_project(tmp_path)

    create_file(
        tmp_path,
        "node_modules/example/index.js",
        "invalid javascript !!!"
    )

    result = javascript_verifier.verify()

    assert result["success"], result

    assert result["javascript_files"] == 2

    assert not any(
        "node_modules" in filename
        for filename in result["project_files"]
    )


def test_python_placeholder_detection(
    verifier,
    tmp_path
):

    create_python_project(tmp_path)

    create_file(
        tmp_path,
        "unfinished.py",
        """
def incomplete():
    pass

def unfinished():
    ...

def unsupported():
    raise NotImplementedError
"""
    )

    result = verifier.verify()

    warnings = result["source_analysis"][
        "warnings"
    ]

    assert len(warnings) == 3


def test_python_trivial_assertion(
    verifier,
    tmp_path
):

    create_python_project(tmp_path)

    create_file(
        tmp_path,
        "test_trivial.py",
        """
def test_meaningless():
    assert True
"""
    )

    result = verifier.verify()

    warnings = result["test_analysis"][
        "warnings"
    ]

    assert any(
        warning["issue"] == "Trivial assert True"
        for warning in warnings
    )


def test_empty_project(verifier):

    result = verifier.verify()

    assert result["success"] is False

    assert result["primary_language"] == "unknown"

    assert result["checks"][
        "source_files_exist"
    ] is False

    assert result["checks"][
        "test_files_exist"
    ] is False

    assert result["checks"][
        "dependency_manifest_exists"
    ] is False


def test_report_compatibility(
    javascript_verifier,
    tmp_path
):

    create_javascript_project(tmp_path)

    result = javascript_verifier.verify()

    required_fields = {
        "success",
        "checks",
        "total_files",
        "python_files",
        "source_files",
        "test_files",
        "project_files",
        "dependency_manifests",
        "source_analysis",
        "test_analysis",
        "syntax_result",
        "test_result",
        "warnings",
        "warning_count",
        "manual_verification_required",
        "architecture_compliance_verified"
    }

    assert required_fields.issubset(result)

    assert result[
        "manual_verification_required"
    ] is True

    assert result[
        "architecture_compliance_verified"
    ] is False

    serialized = json.dumps(result)

    assert json.loads(serialized) == result


def test_missing_jest_dependency(
    javascript_verifier,
    tmp_path
):

    create_javascript_project(tmp_path)

    create_file(
        tmp_path,
        "package.json",
        json.dumps({
            "name": "calculator",
            "version": "1.0.0",
            "devDependencies": {
                "jest": "^29.7.0"
            },
            "scripts": {
                "test": "jest"
            }
        })
    )

    result = javascript_verifier.verify()

    assert result["success"] is False

    assert result["checks"][
        "automated_tests_passed"
    ] is False

    assert "Jest is not installed" in (
        result["test_result"]["stderr"]
    )
