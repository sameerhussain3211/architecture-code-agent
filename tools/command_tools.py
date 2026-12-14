import os
import sys
import ast
import shutil
import subprocess
import tempfile

from pathlib import Path
from tools.runtime_manager import RuntimeManager
from tools.javascript_backend import JavaScriptBackend
from tools.technology_detector import TechnologyDetector


class CommandTools:


    def __init__(
        self,
        workspace,
        allow_windows_execution=False
    ):

        self.workspace = Path(workspace).resolve()

        self.workspace.mkdir(
            parents=True,
            exist_ok=True
        )

        self.runtime = RuntimeManager()

        self.is_linux = self.runtime.is_linux
        self.is_windows = self.runtime.is_windows

        self.allow_windows_execution = (
            allow_windows_execution is True
        )

        self.bwrap_path = shutil.which("bwrap")

    # ==========================================
    # WORKSPACE PATH VALIDATION
    # ==========================================

    def _get_safe_path(self, file_path):

        path = (
            self.workspace / file_path
        ).resolve()

        if not path.is_relative_to(self.workspace):

            raise PermissionError(
                "Access outside workspace is not allowed"
            )

        return path

    # ==========================================
    # LIMIT RETURNED COMMAND OUTPUT
    # ==========================================

    def _limit_output(self, output, limit=12000):

        if not output:
            return ""

        if len(output) <= limit:
            return output

        return (
            output[:limit // 2]
            + "\n... OUTPUT TRUNCATED ...\n"
            + output[-limit // 2:]
        )

    # ==========================================
    # CLEAR STALE PYTHON CACHE
    # ==========================================

    def _clear_python_cache(self):

        excluded_directories = {
            ".venv",
            "venv",
            ".git",
            "build",
            "dist"
        }

        for cache_dir in self.workspace.rglob(
            "__pycache__"
        ):

            relative_path = cache_dir.relative_to(
                self.workspace
            )

            if any(
                part in excluded_directories
                for part in relative_path.parts
            ):
                continue

            if cache_dir.is_symlink():
                continue

            safe_path = self._get_safe_path(
                relative_path
            )

            if safe_path.is_dir():

                shutil.rmtree(safe_path)

    # ==========================================
    # EXECUTION ENVIRONMENT
    # ==========================================

    def _get_environment(self):

        allowed_variables = {
            "PATH",
            "HOME",
            "USERPROFILE",
            "SYSTEMROOT",
            "WINDIR",
            "TEMP",
            "TMP",
            "TMPDIR",
            "LANG",
            "LC_ALL",
            "APPDATA",
            "LOCALAPPDATA"
        }

        environment = {
            key: value
            for key, value in os.environ.items()
            if key.upper() in allowed_variables
        }

        environment["PYTHONIOENCODING"] = "utf-8"

        environment["PYTHONUNBUFFERED"] = "1"

        environment["PYTHONDONTWRITEBYTECODE"] = "1"

        return environment

    # ==========================================
    # CONVERT HOST PATH TO SANDBOX PATH
    # ==========================================

    def _sandbox_path(self, path):

        safe_path = self._get_safe_path(path)

        relative_path = safe_path.relative_to(
            self.workspace
        )

        return (
            Path("/workspace") / relative_path
        ).as_posix()

    # ==========================================
    # BUILD BUBBLEWRAP COMMAND
    # ==========================================

    def _build_sandbox_command(self, arguments):

        if not self.bwrap_path:

            raise RuntimeError(
                "Bubblewrap is required for isolated "
                "Linux execution but was not found."
            )

        venv_path = Path(sys.prefix).resolve()

        if sys.prefix == sys.base_prefix:

            raise RuntimeError(
                "Sandbox execution requires an "
                "activated Python virtual environment."
            )

        # Prevent mounting the workspace and Python
        # environment over overlapping locations.

        if (
            venv_path.is_relative_to(self.workspace)
            or self.workspace.is_relative_to(venv_path)
        ):

            raise RuntimeError(
                "The workspace and virtual environment "
                "must not overlap."
            )

        return [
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

            # Read-only Python virtual environment.

            "--ro-bind",
            str(venv_path),
            "/venv",

            # Writable generated project workspace.

            "--bind",
            str(self.workspace),
            "/workspace",

            "--chdir", "/workspace",

            "--setenv", "PATH",
            "/venv/bin:/usr/bin",

            "--setenv", "HOME", "/tmp",

            "--setenv", "TMPDIR", "/tmp",

            "--setenv", "LANG", "C.UTF-8",

            "--setenv",
            "PYTHONIOENCODING",
            "utf-8",

            "--setenv",
            "PYTHONUNBUFFERED",
            "1",

            "--setenv",
            "PYTHONDONTWRITEBYTECODE",
            "1",

            "--setenv",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD",
            "1",

            "--",

            "/venv/bin/python",

            *arguments
        ]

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
    # READ LIMITED OUTPUT FROM TEMPORARY FILE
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
    # EXECUTE COMMAND
    # ==========================================


    def _execution_path(self, path):

        safe_path = self._get_safe_path(path)

        if self.is_linux:
            return self._sandbox_path(safe_path)

        return str(safe_path)

    def _build_windows_command(self, arguments):

        if not self.allow_windows_execution:

            raise PermissionError(
                "Windows execution requires explicit "
                "user permission because generated "
                "code is not sandboxed."
            )

        executable = self.runtime.get_python_executable()

        return [
            str(executable),
            "-E",
            "-s",
            "-B",
            "-u",
            *arguments
        ]

    def _get_windows_environment(self, temp_directory):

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

        executable = self.runtime.get_python_executable()

        environment["PATH"] = str(executable.parent)

        for variable in [
            "TEMP",
            "TMP",
            "HOME",
            "USERPROFILE",
            "APPDATA",
            "LOCALAPPDATA"
        ]:
            environment[variable] = str(temp_directory)

        environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

        return environment

    def _execute(self, arguments, timeout=60):

        try:

            if self.is_linux:

                command = self._build_sandbox_command(
                    arguments
                )

                print(
                    "[EXECUTION] Bubblewrap sandbox enabled."
                )

            elif self.is_windows:

                command = self._build_windows_command(
                    arguments
                )

                print(
                    "[EXECUTION] Windows execution enabled."
                )

                print(
                    "[WARNING] Generated code is not sandboxed."
                )

            else:

                return self._error_result(
                    "Execution is not supported "
                    "on this operating system."
                )

            self._clear_python_cache()

            with tempfile.TemporaryDirectory() as temp_dir:

                if self.is_windows:

                    environment = (
                        self._get_windows_environment(temp_dir)
                    )

                    creation_flags = getattr(
                        subprocess,
                        "CREATE_NO_WINDOW",
                        0
                    )

                else:

                    environment = self._get_environment()
                    creation_flags = 0

                with tempfile.TemporaryFile() as stdout_file:

                    with tempfile.TemporaryFile() as stderr_file:

                        result = subprocess.run(
                            command,
                            cwd=self.workspace,
                            stdout=stdout_file,
                            stderr=stderr_file,
                            stdin=subprocess.DEVNULL,
                            timeout=timeout,
                            env=environment,
                            shell=False,
                            creationflags=creation_flags
                        )

                        return {
                            "success": result.returncode == 0,
                            "return_code": result.returncode,
                            "stdout": self._read_output(stdout_file),
                            "stderr": self._read_output(stderr_file)
                        }

        except subprocess.TimeoutExpired:

            return self._error_result(
                f"Execution timed out after {timeout} seconds"
            )

        except (
            OSError,
            RuntimeError,
            PermissionError
        ) as error:

            return self._error_result(error)

    # ==========================================
    # RUN GENERATED PYTHON FILE
    # ==========================================


    def run_python_file(self, file_path, timeout=30):

        path = self._get_safe_path(file_path)

        if not path.is_file():

            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        if path.suffix.lower() != ".py":

            raise ValueError(
                "Only Python files can be executed"
            )

        return self._execute(
            [self._execution_path(path)],
            timeout=timeout
        )

    # ==========================================
    # RUN AUTOMATED TESTS
    # ==========================================


    def _run_python_tests(self, directory=".", timeout=120):

        path = self._get_safe_path(directory)

        if not path.is_dir():

            raise NotADirectoryError(
                f"Directory not found: {directory}"
            )

        return self._execute(
            [
                "-m",
                "pytest",
                self._execution_path(path),
                "-q",
                "--tb=short",
                "--disable-warnings"
            ],
            timeout=timeout
        )

    # ==========================================
    # STATIC PYTHON SYNTAX CHECKING
    # ==========================================

    def _check_python_syntax(self, directory="."):

        path = self._get_safe_path(directory)

        if not path.is_dir():

            raise NotADirectoryError(
                f"Directory not found: {directory}"
            )

        checked_files = 0

        errors = []

        excluded_directories = {
            ".venv",
            "venv",
            "__pycache__",
            ".git",
            "build",
            "dist"
        }

        for file in sorted(path.rglob("*.py")):

            relative_path = file.relative_to(
                self.workspace
            )

            if any(
                part in excluded_directories
                for part in relative_path.parts
            ):
                continue

            try:

                safe_file = self._get_safe_path(
                    relative_path
                )

                source = safe_file.read_text(
                    encoding="utf-8"
                )

                checked_files += 1

                ast.parse(
                    source,
                    filename=str(relative_path)
                )

            except (
                SyntaxError,
                UnicodeError,
                OSError
            ) as error:

                errors.append({
                    "file": str(relative_path),

                    "line": getattr(
                        error,
                        "lineno",
                        None
                    ),

                    "error": str(error)
                })

        return {
            "success": (
                checked_files > 0
                and len(errors) == 0
            ),

            "checked_files": checked_files,

            "error_count": len(errors),

            "errors": errors
        }



    def detect_technology(self):
        return TechnologyDetector(self.workspace).detect()

    def _javascript_backend(self):
        return JavaScriptBackend(
            self.workspace,
            allow_windows_execution=self.allow_windows_execution
        )

    def run_javascript_file(self, file_path, timeout=30):
        return self._javascript_backend().run_javascript_file(
            file_path, timeout=timeout
        )

    def _languages_in_directory(self, directory):
        path = self._get_safe_path(directory)
        if not path.is_dir():
            raise NotADirectoryError(str(directory))
        technology = self.detect_technology()
        return [language for language in technology["languages"]
                if any(self._get_safe_path(name).is_relative_to(path)
                       for name in technology[language]["source_files"]
                       + technology[language]["test_files"]
                       + technology[language]["dependency_manifests"])]

    def check_syntax(self, directory="."):
        languages = self._languages_in_directory(directory)
        if languages == ["python"] or not languages:
            return self._check_python_syntax(directory)
        results = {}
        if "python" in languages:
            results["python"] = self._check_python_syntax(directory)
        if "javascript" in languages:
            results["javascript"] = self._javascript_backend().check_syntax(directory)
        errors = [error for result in results.values() for error in result["errors"]]
        return {
            "success": all(r["success"] for r in results.values()),
            "checked_files": sum(r["checked_files"] for r in results.values()),
            "error_count": len(errors),
            "errors": errors,
            "language_results": results
        }

    def run_tests(self, directory=".", timeout=120):
        languages = self._languages_in_directory(directory)
        if languages == ["python"] or not languages:
            return self._run_python_tests(directory, timeout)
        results = {}
        if "python" in languages:
            results["python"] = self._run_python_tests(directory, timeout)
        if "javascript" in languages:
            results["javascript"] = self._javascript_backend().run_tests(directory, timeout)
        success = all(r["success"] for r in results.values())
        return {
            "success": success,
            "return_code": 0 if success else next(r["return_code"] for r in results.values() if not r["success"]),
            "stdout": self._limit_output("\n".join(f"[{k}]\n{v['stdout']}" for k, v in results.items())),
            "stderr": self._limit_output("\n".join(f"[{k}]\n{v['stderr']}" for k, v in results.items())),
            "language_results": results
        }
