import os
import shutil
import subprocess
import tempfile

from pathlib import Path

from tools.runtime_manager import RuntimeManager
from tools.technology_detector import TechnologyDetector


class JavaScriptBackend:

    SUPPORTED_EXTENSIONS = {
        ".js",
        ".mjs",
        ".cjs"
    }

    def __init__(
        self,
        workspace,
        allow_windows_execution=False
    ):

        self.workspace = Path(workspace).resolve()

        self.runtime = RuntimeManager()

        self.allow_windows_execution = (
            allow_windows_execution is True
        )

        self.bwrap_path = shutil.which("bwrap")

    # ==========================================
    # WORKSPACE PATH VALIDATION
    # ==========================================

    def _get_safe_path(self, path):

        safe_path = (
            self.workspace / path
        ).resolve()

        if not safe_path.is_relative_to(
            self.workspace
        ):

            raise PermissionError(
                "Access outside workspace is not allowed."
            )

        return safe_path

    def _execution_path(self, path):

        safe_path = self._get_safe_path(path)

        if self.runtime.is_linux:

            relative = safe_path.relative_to(
                self.workspace
            )

            return (
                Path("/workspace") / relative
            ).as_posix()

        return str(safe_path)

    # ==========================================
    # STANDARD ERROR RESULT
    # ==========================================

    def _error_result(self, message):

        return {
            "success": False,
            "return_code": None,
            "stdout": "",
            "stderr": str(message)
        }

    # ==========================================
    # LINUX SANDBOX
    # ==========================================

    def _build_linux_command(self, arguments):

        if not self.bwrap_path:

            raise RuntimeError(
                "Bubblewrap is required for isolated "
                "JavaScript execution on Linux."
            )

        node = self.runtime.get_node_executable()

        runtime_directory = (
            self.runtime.get_node_runtime_directory()
        ).resolve()

        if (
            runtime_directory.is_relative_to(
                self.workspace
            )
            or self.workspace.is_relative_to(
                runtime_directory
            )
        ):

            raise RuntimeError(
                "Node.js runtime and workspace "
                "must not overlap."
            )

        command = [
            self.bwrap_path,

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

            "--bind",
            str(self.workspace),
            "/workspace",

            "--chdir", "/workspace",

            "--setenv", "HOME", "/tmp",
            "--setenv", "TMPDIR", "/tmp",
            "--setenv", "LANG", "C.UTF-8",
            "--setenv", "NODE_ENV", "test"
        ]

        if node.is_relative_to(Path("/usr")):

            sandbox_node = node.as_posix()

            sandbox_path = "/usr/bin"

        else:

            # Mount only the Node.js runtime,
            # not the user's home directory.

            if runtime_directory in {
                Path("/"),
                Path("/home"),
                Path("/root"),
                Path.home().resolve()
            }:

                raise RuntimeError(
                    "Unsafe Node.js runtime directory."
                )

            command.extend([
                "--ro-bind",
                str(runtime_directory),
                "/node"
            ])

            relative_node = node.relative_to(
                runtime_directory
            )

            sandbox_node = (
                Path("/node") / relative_node
            ).as_posix()

            sandbox_path = (
                str(Path(sandbox_node).parent)
                + ":/usr/bin"
            )

        command.extend([
            "--setenv", "PATH", sandbox_path,

            "--",

            sandbox_node,

            *arguments
        ])

        return command

    # ==========================================
    # WINDOWS EXECUTION
    # ==========================================

    def _build_windows_command(self, arguments):

        if not self.allow_windows_execution:

            raise PermissionError(
                "Windows execution requires explicit "
                "user permission because generated "
                "code is not sandboxed."
            )

        node = self.runtime.get_node_executable()

        return [
            str(node),
            *arguments
        ]

    def _get_windows_environment(
        self,
        temp_directory
    ):

        allowed_variables = {
            "SYSTEMROOT",
            "WINDIR",
            "SYSTEMDRIVE"
        }

        environment = {
            key: value
            for key, value in os.environ.items()
            if key.upper() in allowed_variables
        }

        node = self.runtime.get_node_executable()

        environment["PATH"] = str(node.parent)

        environment["NODE_ENV"] = "test"

        for variable in [
            "TEMP",
            "TMP",
            "HOME",
            "USERPROFILE",
            "APPDATA",
            "LOCALAPPDATA"
        ]:

            environment[variable] = str(
                temp_directory
            )

        return environment

    # ==========================================
    # LIMITED COMMAND OUTPUT
    # ==========================================

    def _read_output(self, file, limit=12000):

        file.seek(0, os.SEEK_END)

        size = file.tell()

        if size <= limit:

            file.seek(0)

            return file.read().decode(
                "utf-8",
                errors="replace"
            )

        half = limit // 2

        file.seek(0)

        beginning = file.read(half)

        file.seek(-half, os.SEEK_END)

        ending = file.read(half)

        return (
            beginning.decode(
                "utf-8",
                errors="replace"
            )
            + "\n... OUTPUT TRUNCATED ...\n"
            + ending.decode(
                "utf-8",
                errors="replace"
            )
        )

    # ==========================================
    # EXECUTE NODE.JS
    # ==========================================

    def _execute(self, arguments, timeout=60):

        try:

            if self.runtime.is_linux:

                command = self._build_linux_command(
                    arguments
                )

                print(
                    "[EXECUTION] JavaScript "
                    "Bubblewrap sandbox enabled."
                )

            elif self.runtime.is_windows:

                command = self._build_windows_command(
                    arguments
                )

                print(
                    "[WARNING] Windows JavaScript "
                    "execution is not sandboxed."
                )

            else:

                return self._error_result(
                    "JavaScript execution is not "
                    "supported on this platform."
                )

            with tempfile.TemporaryDirectory() as temp:

                if self.runtime.is_windows:

                    environment = (
                        self._get_windows_environment(
                            temp
                        )
                    )

                    creation_flags = getattr(
                        subprocess,
                        "CREATE_NO_WINDOW",
                        0
                    )

                else:

                    environment = {
                        "PATH": "/usr/bin:/bin",
                        "LANG": "C.UTF-8"
                    }

                    creation_flags = 0

                with tempfile.TemporaryFile() as stdout:

                    with tempfile.TemporaryFile() as stderr:

                        try:
                            result = subprocess.run(
                                command,
                                cwd=self.workspace,
                                stdout=stdout,
                                stderr=stderr,
                                stdin=subprocess.DEVNULL,
                                timeout=timeout,
                                env=environment,
                                shell=False,
                                creationflags=creation_flags
                            )

                        except subprocess.TimeoutExpired:

                            partial_stdout = self._read_output(stdout)
                            partial_stderr = self._read_output(stderr)

                            return {
                                "success": False,
                                "return_code": None,
                                "stdout": partial_stdout,
                                "stderr": (
                                    partial_stderr
                                    + "\nExecution timed out after "
                                    + str(timeout)
                                    + " seconds. Inspect partial output "
                                    "for failed assertions, unfinished "
                                    "async operations, open servers, "
                                    "timers or database connections."
                                ).strip()
                            }

                        return {
                            "success": (
                                result.returncode == 0
                            ),

                            "return_code": (
                                result.returncode
                            ),

                            "stdout": (
                                self._read_output(stdout)
                            ),

                            "stderr": (
                                self._read_output(stderr)
                            )
                        }

        except subprocess.TimeoutExpired:

            return self._error_result(
                f"Execution timed out after "
                f"{timeout} seconds."
            )

        except (
            OSError,
            RuntimeError,
            PermissionError
        ) as error:

            return self._error_result(error)

    # ==========================================
    # EXECUTE JAVASCRIPT FILE
    # ==========================================

    def run_javascript_file(
        self,
        file_path,
        timeout=30
    ):

        path = self._get_safe_path(file_path)

        if not path.is_file():

            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        if path.suffix.lower() not in (
            self.SUPPORTED_EXTENSIONS
        ):

            raise ValueError(
                "Only JavaScript files can be executed."
            )

        return self._execute(
            [self._execution_path(path)],
            timeout=timeout
        )

    # ==========================================
    # JAVASCRIPT SYNTAX CHECKING
    # ==========================================

    def check_syntax(self, directory="."):

        directory_path = self._get_safe_path(
            directory
        )

        if not directory_path.is_dir():

            raise NotADirectoryError(
                f"Directory not found: {directory}"
            )

        detector = TechnologyDetector(
            self.workspace
        )

        files = detector.collect_files()

        checked_files = 0

        errors = [
            {"file": name, "line": None, "error": "Unsupported source format; compiler verification is unavailable."}
            for name in files
            if Path(name).suffix.lower() in detector.UNSUPPORTED_EXTENSIONS
            and self._get_safe_path(name).is_relative_to(directory_path)
        ]

        if not self.runtime.is_node_available():

            return {
                "success": False,
                "checked_files": 0,
                "error_count": 1,
                "errors": [{
                    "file": None,
                    "line": None,
                    "error": "Node.js runtime unavailable."
                }]
            }

        for filename in files:

            path = self._get_safe_path(filename)

            if not path.is_relative_to(
                directory_path
            ):

                continue

            if path.suffix.lower() not in (
                self.SUPPORTED_EXTENSIONS
            ):

                continue

            result = self._execute(
                [
                    "--check",
                    self._execution_path(path)
                ],
                timeout=15
            )

            checked_files += 1

            if not result["success"]:

                errors.append({
                    "file": filename,
                    "line": None,
                    "error": (
                        result["stderr"]
                        or result["stdout"]
                        or "JavaScript syntax check failed."
                    )
                })

        return {
            "success": (
                checked_files > 0
                and not errors
            ),

            "checked_files": checked_files,

            "error_count": len(errors),

            "errors": errors
        }

    # ==========================================
    # AUTOMATED JAVASCRIPT TESTING
    # ==========================================

    def run_tests(
        self,
        directory=".",
        timeout=120
    ):

        directory_path = self._get_safe_path(
            directory
        )

        if not directory_path.is_dir():

            raise NotADirectoryError(
                f"Directory not found: {directory}"
            )

        detector = TechnologyDetector(
            self.workspace
        )

        technology = detector.detect()

        unsupported = [name for name in technology["unsupported_source_files"]
                       if self._get_safe_path(name).is_relative_to(directory_path)]
        if unsupported:
            return self._error_result("Unsupported source formats; tests cannot be fully verified: " + ", ".join(unsupported))

        javascript = technology["javascript"]

        if javascript["package_error"]:

            return self._error_result(
                javascript["package_error"]
            )

        test_files = [
            filename
            for filename in javascript["test_files"]
            if self._get_safe_path(
                filename
            ).is_relative_to(directory_path)
        ]

        if not test_files:

            return self._error_result(
                "No JavaScript test files detected."
            )

        runner = javascript["test_runner"]

        if runner == "jest":

            # Invoke Jest directly through Node.js.
            # Do not execute arbitrary npm scripts.

            jest = self._get_safe_path(
                "node_modules/jest/bin/jest.js"
            )

            if not jest.is_file():

                return self._error_result(
                    "Jest is not installed. "
                    "Install reviewed project dependencies "
                    "before running tests."
                )

            return self._execute(
                [
                    self._execution_path(jest),

                    "--runInBand",

                    "--ci",

                    "--runTestsByPath",

                    *[
                        self._execution_path(filename)
                        for filename in test_files
                    ]
                ],

                timeout=timeout
            )

        if runner in {"node:test", None}:

            return self._execute(
                [
                    "--test",

                    *[
                        self._execution_path(filename)
                        for filename in test_files
                    ]
                ],

                timeout=timeout
            )

        return self._error_result(
            f"Unsupported JavaScript test runner: "
            f"{runner}. Manual verification required."
        )
