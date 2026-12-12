
import os
import json
import tempfile

from pathlib import Path

from tools.command_tools import CommandTools


def main():

    print(
        "========== SANDBOX INTEGRATION TEST =========="
    )

    with tempfile.TemporaryDirectory(
        prefix="sandbox_integration_"
    ) as temp_directory:

        root = Path(temp_directory)

        workspace = root / "workspace"

        workspace.mkdir()

        commands = CommandTools(workspace)

        # ======================================
        # TEST 1: PYTHON EXECUTION
        # ======================================

        hello_file = workspace / "hello.py"

        hello_file.write_text(
            'print("Hello from isolated Python")',
            encoding="utf-8"
        )

        result = commands.run_python_file(
            "hello.py"
        )

        print(json.dumps(result, indent=2))

        assert result["success"]

        assert (
            "Hello from isolated Python"
            in result["stdout"]
        )

        print("Python execution: PASSED")

        # ======================================
        # TEST 2: WORKSPACE WRITE ACCESS
        # ======================================

        write_file = workspace / "write_test.py"

        write_file.write_text(
            """
from pathlib import Path

Path("output.txt").write_text(
    "Sandbox write successful",
    encoding="utf-8"
)
""",
            encoding="utf-8"
        )

        result = commands.run_python_file(
            "write_test.py"
        )

        assert result["success"], result

        assert (
            workspace / "output.txt"
        ).read_text(
            encoding="utf-8"
        ) == "Sandbox write successful"

        print("Workspace write access: PASSED")

        # ======================================
        # TEST 3: HOST FILE ISOLATION
        # ======================================

        private_file = root / "private.txt"

        private_file.write_text(
            "Private host data",
            encoding="utf-8"
        )

        isolation_file = (
            workspace / "isolation_test.py"
        )

        isolation_file.write_text(
            f"""
from pathlib import Path

private_file = Path({str(private_file)!r})

try:

    private_file.read_text()

except OSError:

    print("Host file access blocked")

else:

    raise AssertionError(
        "Host file was accessible"
    )
""",
            encoding="utf-8"
        )

        result = commands.run_python_file(
            "isolation_test.py"
        )

        assert result["success"], result

        assert (
            "Host file access blocked"
            in result["stdout"]
        )

        print("Host filesystem isolation: PASSED")

        # ======================================
        # TEST 4: API KEY ISOLATION
        # ======================================

        environment_file = (
            workspace / "environment_test.py"
        )

        environment_file.write_text(
            """
import os

assert "DEEPSEEK_API_KEY" not in os.environ

print("API key unavailable")
""",
            encoding="utf-8"
        )

        previous_key = os.environ.get(
            "DEEPSEEK_API_KEY"
        )

        try:

            os.environ["DEEPSEEK_API_KEY"] = (
                "fake-integration-test-key"
            )

            result = commands.run_python_file(
                "environment_test.py"
            )

        finally:

            if previous_key is None:

                os.environ.pop(
                    "DEEPSEEK_API_KEY",
                    None
                )

            else:

                os.environ["DEEPSEEK_API_KEY"] = (
                    previous_key
                )

        assert result["success"], result

        assert (
            "API key unavailable"
            in result["stdout"]
        )

        print("API key isolation: PASSED")

        # ======================================
        # TEST 5: NETWORK ISOLATION
        # ======================================

        network_file = (
            workspace / "network_test.py"
        )

        network_file.write_text(
            """
import socket

try:

    with socket.create_connection(
        ("1.1.1.1", 443),
        timeout=3
    ):
        pass

except OSError:

    print("Network access blocked")

else:

    raise AssertionError(
        "External network was accessible"
    )
""",
            encoding="utf-8"
        )

        result = commands.run_python_file(
            "network_test.py"
        )

        assert result["success"], result

        assert (
            "Network access blocked"
            in result["stdout"]
        )

        print("Network isolation: PASSED")

        # ======================================
        # TEST 6: PYTEST EXECUTION
        # ======================================

        tests_directory = workspace / "tests"

        tests_directory.mkdir()

        test_file = (
            tests_directory / "test_math.py"
        )

        test_file.write_text(
            """
def test_addition():

    assert 2 + 3 == 5


def test_fraction():

    from fractions import Fraction

    assert (
        Fraction(1, 2) + Fraction(1, 4)
        == Fraction(3, 4)
    )
""",
            encoding="utf-8"
        )

        result = commands.run_tests("tests")

        print(json.dumps(result, indent=2))

        assert result["success"], result

        assert "2 passed" in result["stdout"]

        print("Pytest execution: PASSED")

        # ======================================
        # TEST 7: SYNTAX CHECKING
        # ======================================

        result = commands.check_syntax()

        assert result["success"], result

        print("Syntax checking: PASSED")

        # ======================================
        # TEST 8: EXECUTION TIMEOUT
        # ======================================

        timeout_file = workspace / "timeout.py"

        timeout_file.write_text(
            """
import time

time.sleep(60)
""",
            encoding="utf-8"
        )

        result = commands.run_python_file(
            "timeout.py",
            timeout=2
        )

        assert not result["success"]

        assert "timed out" in result["stderr"]

        print("Execution timeout: PASSED")

        # ======================================
        # TEST 9: NO UNSAFE FALLBACK
        # ======================================

        original_bwrap_path = commands.bwrap_path

        try:

            commands.bwrap_path = None

            result = commands.run_python_file(
                "hello.py"
            )

            assert not result["success"]

            assert "Bubblewrap" in result["stderr"]

        finally:

            commands.bwrap_path = (
                original_bwrap_path
            )

        print("Unsafe fallback prevention: PASSED")

        # ======================================
        # TEST 10: PATH TRAVERSAL
        # ======================================

        try:

            commands.run_python_file(
                "../private.txt"
            )

        except PermissionError:

            print("Path traversal protection: PASSED")

        else:

            raise AssertionError(
                "Path traversal was not blocked"
            )

    print(
        "\nAll 10 sandbox integration tests passed!"
    )

    print("Actual API cost: $0.00")


if __name__ == "__main__":

    main()
