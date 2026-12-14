
import json

import pytest

from tools.javascript_backend import JavaScriptBackend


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
def backend(tmp_path):

    return JavaScriptBackend(tmp_path)


@pytest.fixture
def executable_backend(backend):

    if not backend.runtime.is_linux:

        pytest.skip(
            "Real sandbox tests require Linux."
        )

    if not backend.bwrap_path:

        pytest.skip("Bubblewrap unavailable.")

    if not backend.runtime.is_node_available():

        pytest.skip("Node.js unavailable.")

    return backend


def test_javascript_execution(
    executable_backend,
    tmp_path
):

    create_file(
        tmp_path,
        "hello.js",
        'console.log("JavaScript works");'
    )

    result = (
        executable_backend.run_javascript_file(
            "hello.js"
        )
    )

    assert result["success"], result

    assert "JavaScript works" in result["stdout"]


def test_valid_javascript_syntax(
    executable_backend,
    tmp_path
):

    create_file(
        tmp_path,
        "main.js",
        "const value = 10;"
    )

    result = executable_backend.check_syntax()

    assert result["success"], result

    assert result["checked_files"] == 1

    assert result["error_count"] == 0


def test_invalid_javascript_syntax(
    executable_backend,
    tmp_path
):

    create_file(
        tmp_path,
        "main.js",
        "const = ;"
    )

    result = executable_backend.check_syntax()

    assert result["success"] is False

    assert result["error_count"] == 1

    assert result["errors"][0]["file"] == "main.js"


def test_javascript_runtime_error(
    executable_backend,
    tmp_path
):

    create_file(
        tmp_path,
        "error.js",
        'throw new Error("Intentional failure");'
    )

    result = (
        executable_backend.run_javascript_file(
            "error.js"
        )
    )

    assert result["success"] is False

    assert "Intentional failure" in result["stderr"]


def test_node_builtin_tests_pass(
    executable_backend,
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
        "calculator.js",
        "module.exports.add = (a, b) => a + b;"
    )

    create_file(
        tmp_path,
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

    result = executable_backend.run_tests()

    assert result["success"], result

    assert "addition" in result["stdout"]


def test_node_builtin_tests_fail(
    executable_backend,
    tmp_path
):

    create_file(
        tmp_path,
        "calculator.test.js",
        """
const test = require('node:test');
const assert = require('node:assert/strict');

test('failing addition', () => {
    assert.equal(2 + 3, 10);
});
"""
    )

    result = executable_backend.run_tests()

    assert result["success"] is False

    assert result["return_code"] != 0


def test_missing_jest_dependency(
    backend,
    tmp_path
):

    create_file(
        tmp_path,
        "package.json",
        json.dumps({
            "devDependencies": {
                "jest": "^29.7.0"
            }
        })
    )

    create_file(
        tmp_path,
        "main.test.js",
        "test('example', () => {});"
    )

    result = backend.run_tests()

    assert result["success"] is False

    assert "Jest is not installed" in result["stderr"]


def test_no_javascript_tests(backend):

    result = backend.run_tests()

    assert result["success"] is False

    assert "No JavaScript test files" in result["stderr"]


def test_path_traversal_rejected(backend):

    with pytest.raises(PermissionError):

        backend.run_javascript_file(
            "../outside.js"
        )


def test_invalid_file_extension(
    backend,
    tmp_path
):

    create_file(
        tmp_path,
        "main.py",
        "print('Hello')"
    )

    with pytest.raises(ValueError):

        backend.run_javascript_file(
            "main.py"
        )


def test_windows_permission_required(
    backend
):

    backend.runtime.is_windows = True

    backend.runtime.is_linux = False

    with pytest.raises(PermissionError):

        backend._build_windows_command(
            ["main.js"]
        )


def test_secrets_not_inherited(
    executable_backend,
    tmp_path,
    monkeypatch
):

    monkeypatch.setenv(
        "DEEPSEEK_API_KEY",
        "test-secret-value"
    )

    create_file(
        tmp_path,
        "environment.js",
        """
console.log(
    process.env.DEEPSEEK_API_KEY || "NOT_AVAILABLE"
);
"""
    )

    result = (
        executable_backend.run_javascript_file(
            "environment.js"
        )
    )

    assert result["success"], result

    assert "NOT_AVAILABLE" in result["stdout"]

    assert "test-secret-value" not in result["stdout"]


def test_sandbox_blocks_external_file(
    executable_backend,
    tmp_path
):

    outside = (
        tmp_path.parent / "outside-secret.txt"
    )

    outside.write_text(
        "private-data",
        encoding="utf-8"
    )

    try:

        create_file(
            tmp_path,
            "read_external.js",
            f"""
const fs = require('node:fs');

try {{
    fs.readFileSync({json.dumps(str(outside))});
    console.log("ACCESS_ALLOWED");
}} catch (error) {{
    console.log("ACCESS_BLOCKED");
}}
"""
        )

        result = (
            executable_backend.run_javascript_file(
                "read_external.js"
            )
        )

        assert result["success"], result

        assert "ACCESS_BLOCKED" in result["stdout"]

    finally:

        outside.unlink(missing_ok=True)


def test_ignore_node_modules(
    executable_backend,
    tmp_path
):

    create_file(
        tmp_path,
        "main.js",
        "const value = 10;"
    )

    create_file(
        tmp_path,
        "node_modules/example/index.js",
        "invalid javascript !!!"
    )

    result = executable_backend.check_syntax()

    assert result["success"], result

    assert result["checked_files"] == 1


def test_execution_timeout(
    executable_backend,
    tmp_path
):

    create_file(
        tmp_path,
        "infinite.js",
        "while (true) {}"
    )

    result = (
        executable_backend.run_javascript_file(
            "infinite.js",
            timeout=1
        )
    )

    assert result["success"] is False

    assert "timed out" in result["stderr"]
