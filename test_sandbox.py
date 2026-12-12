
import subprocess
import tempfile
import sys
import os

from pathlib import Path


def main():

    print("========== SANDBOX TEST ==========")

    with tempfile.TemporaryDirectory(
        prefix="sandbox_test_"
    ) as temp_directory:

        root = Path(temp_directory)

        workspace = root / "workspace"
        workspace.mkdir()

        # Create a harmless file outside the workspace.
        # The sandbox must not be able to access it.

        secret_file = root / "private_file.txt"

        secret_file.write_text(
            "Sandbox isolation test",
            encoding="utf-8"
        )

        # Create Python code to execute inside the sandbox.

        test_code = """
import os
import socket

from pathlib import Path

# Test 1: Python execution

print("Python execution: PASSED")

# Test 2: Workspace write access

Path("sandbox_output.txt").write_text(
    "Workspace write successful",
    encoding="utf-8"
)

print("Workspace write access: PASSED")

# Test 3: Host filesystem isolation

private_file = Path(os.environ["TEST_PRIVATE_PATH"])

try:

    private_file.read_text(encoding="utf-8")

except OSError:

    print("Host filesystem isolation: PASSED")

else:

    raise AssertionError(
        "Host private file was accessible."
    )

# Test 4: API key isolation

assert "DEEPSEEK_API_KEY" not in os.environ

print("API key isolation: PASSED")

# Test 5: Network isolation

try:

    with socket.create_connection(
        ("1.1.1.1", 443),
        timeout=3
    ):
        pass

except OSError:

    print("External network connection blocked: PASSED")

else:

    raise AssertionError(
        "External network connection was available."
    )

# Test 6: Installed dependencies

import pytest

print("Pytest availability: PASSED")

# Test 7: Tkinter availability

import tkinter

print("Tkinter import: PASSED")

print("\\nAll sandbox checks passed!")
"""

        script = workspace / "sandbox_check.py"

        script.write_text(
            test_code,
            encoding="utf-8"
        )

        venv_path = Path(sys.prefix).resolve()

        command = [
            "bwrap",

            "--unshare-all",
            "--die-with-parent",
            "--new-session",

            "--clearenv",

            "--ro-bind", "/usr", "/usr",

            "--symlink", "usr/bin", "/bin",
            "--symlink", "usr/lib", "/lib",
            "--symlink", "usr/lib64", "/lib64",

            "--proc", "/proc",
            "--dev", "/dev",
            "--tmpfs", "/tmp",

            # Mount Python dependencies as read-only.

            "--ro-bind",
            str(venv_path),
            "/venv",

            # Mount only the generated workspace
            # with write permissions.

            "--bind",
            str(workspace),
            "/workspace",

            "--chdir", "/workspace",

            "--setenv", "PATH",
            "/venv/bin:/usr/bin",

            "--setenv", "HOME", "/tmp",

            "--setenv", "PYTHONIOENCODING", "utf-8",

            "--setenv", "PYTHONDONTWRITEBYTECODE", "1",

            "--setenv", "TEST_PRIVATE_PATH",
            str(secret_file),

            "--",

            "/venv/bin/python",

            "/workspace/sandbox_check.py"
        ]

        environment = os.environ.copy()

        # Use a fake secret, not your real API key.

        environment["DEEPSEEK_API_KEY"] = (
            "fake-sandbox-test-key"
        )

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=30,
            env=environment
        )

        print(result.stdout)

        if result.stderr:

            print("STDERR:")
            print(result.stderr)

        print("Return code:", result.returncode)

        assert result.returncode == 0, (
            "Sandbox execution failed."
        )

        assert (
            workspace / "sandbox_output.txt"
        ).is_file()

        assert secret_file.read_text(
            encoding="utf-8"
        ) == "Sandbox isolation test"

        print("Host-side verification: PASSED")

        print("\nSandbox test completed successfully.")

        print("Actual API cost: $0.00")


if __name__ == "__main__":

    main()
