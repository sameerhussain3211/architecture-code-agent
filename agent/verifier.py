
import ast
import re

from pathlib import Path

from tools.file_tools import FileTools
from tools.command_tools import CommandTools


class ProjectVerifier:

    def __init__(self, workspace, allow_windows_execution=False):

        self.workspace = Path(workspace).resolve()

        self.files = FileTools(workspace)
        self.commands = CommandTools(workspace, allow_windows_execution=allow_windows_execution)

        self.excluded_directories = {
            "__pycache__",
            ".pytest_cache",
            ".venv",
            "venv",
            ".git",
            "build",
            "dist"
        }

    def collect_files(self):

        return [
            filename
            for filename in self.files.list_files()
            if not any(
                part in self.excluded_directories
                for part in Path(filename).parts
            )
        ]

    def is_test_file(self, filename):

        name = Path(filename).name

        return (
            name.startswith("test_")
            or name.endswith("_test.py")
        )

    def inspect_source_files(self, source_files):

        warnings = []
        function_count = 0
        class_count = 0

        for filename in source_files:

            content = self.files.read_file(filename)

            if not content.strip():

                if Path(filename).name != "__init__.py":

                    warnings.append({
                        "file": filename,
                        "issue": "Empty source file"
                    })

                continue

            try:

                tree = ast.parse(content)

            except SyntaxError:

                continue

            for node in ast.walk(tree):

                if isinstance(node, ast.ClassDef):

                    class_count += 1

                if isinstance(
                    node,
                    (ast.FunctionDef, ast.AsyncFunctionDef)
                ):

                    function_count += 1

                    body = list(node.body)

                    # Ignore function docstrings.

                    if (
                        body
                        and isinstance(body[0], ast.Expr)
                        and isinstance(
                            body[0].value,
                            ast.Constant
                        )
                        and isinstance(
                            body[0].value.value,
                            str
                        )
                    ):

                        body = body[1:]

                    if len(body) == 1:

                        statement = body[0]

                        is_placeholder = (
                            isinstance(statement, ast.Pass)
                            or (
                                isinstance(statement, ast.Expr)
                                and isinstance(
                                    statement.value,
                                    ast.Constant
                                )
                                and statement.value.value
                                is Ellipsis
                            )
                        )

                        if isinstance(statement, ast.Raise):

                            exception = statement.exc

                            if isinstance(exception, ast.Call):
                                exception = exception.func

                            if (
                                isinstance(exception, ast.Name)
                                and exception.id
                                == "NotImplementedError"
                            ):
                                is_placeholder = True

                        if is_placeholder:

                            warnings.append({
                                "file": filename,
                                "line": node.lineno,
                                "function": node.name,
                                "issue": (
                                    "Possible placeholder "
                                    "implementation"
                                )
                            })

        return {
            "function_count": function_count,
            "class_count": class_count,
            "warnings": warnings
        }

    def inspect_test_files(self, test_files):

        test_function_count = 0
        assertion_count = 0
        warnings = []

        for filename in test_files:

            content = self.files.read_file(filename)

            try:

                tree = ast.parse(content)

            except SyntaxError:

                continue

            for node in ast.walk(tree):

                if isinstance(
                    node,
                    (ast.FunctionDef, ast.AsyncFunctionDef)
                ):

                    if node.name.startswith("test_"):

                        test_function_count += 1

                if isinstance(node, ast.Assert):

                    assertion_count += 1

                    if (
                        isinstance(node.test, ast.Constant)
                        and node.test.value is True
                    ):

                        warnings.append({
                            "file": filename,
                            "line": node.lineno,
                            "issue": "Trivial assert True"
                        })

        return {
            "test_function_count": test_function_count,
            "assertion_count": assertion_count,
            "warnings": warnings
        }

    def verify(self):

        project_files = self.collect_files()

        python_files = [
            filename
            for filename in project_files
            if filename.endswith(".py")
        ]

        test_files = [
            filename
            for filename in python_files
            if self.is_test_file(filename)
        ]

        source_files = [
            filename
            for filename in python_files
            if filename not in test_files
            and Path(filename).name != "conftest.py"
        ]

        source_analysis = self.inspect_source_files(
            source_files
        )

        test_analysis = self.inspect_test_files(
            test_files
        )

        syntax_result = self.commands.check_syntax()

        test_result = self.commands.run_tests()

        readme = self.workspace / "README.md"

        readme_exists = (
            readme.is_file()
            and bool(
                self.files.read_file("README.md").strip()
            )
        )

        manifests = [
            filename
            for filename in [
                "requirements.txt",
                "pyproject.toml",
                "setup.py"
            ]
            if (self.workspace / filename).is_file()
        ]

        checks = {
            "source_files_exist": bool(source_files),
            "test_files_exist": bool(test_files),
            "readme_exists": readme_exists,
            "dependency_manifest_exists": bool(manifests),
            "syntax_check_passed": syntax_result["success"],
            "automated_tests_passed": test_result["success"]
        }

        warnings = (
            source_analysis["warnings"]
            + test_analysis["warnings"]
        )

        return {
            "success": all(checks.values()),
            "checks": checks,
            "total_files": len(project_files),
            "python_files": len(python_files),
            "source_files": source_files,
            "test_files": test_files,
            "project_files": project_files,
            "dependency_manifests": manifests,
            "source_analysis": source_analysis,
            "test_analysis": test_analysis,
            "syntax_result": syntax_result,
            "test_result": test_result,
            "warnings": warnings,
            "warning_count": len(warnings),
            "manual_verification_required": True,
            "architecture_compliance_verified": False
        }
