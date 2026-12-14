import ast

from pathlib import Path

from tools.file_tools import FileTools
from tools.command_tools import CommandTools
from tools.technology_detector import TechnologyDetector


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

        return TechnologyDetector(self.workspace).collect_files()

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

        technology = self.commands.detect_technology()
        project_files = technology["project_files"]
        python = technology["python"]
        javascript = technology["javascript"]
        python_files = [f for f in project_files if Path(f).suffix.lower() == ".py"]
        javascript_files = [f for f in project_files if Path(f).suffix.lower() in {".js", ".mjs", ".cjs"}]
        source_files = sorted(python["source_files"] + javascript["source_files"])
        test_files = sorted(python["test_files"] + javascript["test_files"])
        manifests = sorted(set(python["dependency_manifests"] + javascript["dependency_manifests"]))
        source_analysis = self.inspect_source_files(python["source_files"])
        test_analysis = self.inspect_test_files(python["test_files"])
        source_analysis["analysis_language"] = "python"
        test_analysis["analysis_language"] = "python"
        for filename in javascript["source_files"] + javascript["test_files"]:
            analysis = test_analysis if filename in test_files else source_analysis
            try:
                content = self.files.read_file(filename)
                if not content.strip():
                    analysis["warnings"].append({"file": filename, "issue": "Empty JavaScript file"})
            except (OSError, UnicodeError) as error:
                analysis["warnings"].append({"file": filename, "issue": str(error)})
        if javascript["package_error"]:
            source_analysis["warnings"].append({"file": "package.json", "issue": javascript["package_error"]})
        syntax_result = self.commands.check_syntax()
        test_result = self.commands.run_tests()
        readme_exists = ("README.md" in project_files and bool(self.files.read_file("README.md").strip()))

        unsupported = [name for name in project_files
                       if Path(name).suffix.lower() in TechnologyDetector.UNSUPPORTED_EXTENSIONS]
        if unsupported:
            message = "Unsupported source formats: " + ", ".join(unsupported)
            syntax_result = dict(syntax_result, success=False)
            syntax_result["errors"] = list(syntax_result.get("errors", [])) + [{"file": None, "line": None, "error": message}]
            syntax_result["error_count"] = len(syntax_result["errors"])
            test_result = dict(test_result, success=False, stderr=(test_result.get("stderr") or "") + "\n" + message)

        checks = {
            "source_files_exist": bool(source_files),
            "test_files_exist": bool(test_files),
            "readme_exists": readme_exists,
            "dependency_manifest_exists": bool(manifests) and all(technology[lang]["dependency_manifests"] for lang in technology["languages"]) and not javascript["package_error"],
            "syntax_check_passed": syntax_result["success"],
            "automated_tests_passed": test_result["success"]
        }

        coverage_report_present = (
            "REQUIREMENTS_COVERAGE.md" in project_files
            and bool(self.files.read_file("REQUIREMENTS_COVERAGE.md").strip())
        )
        warnings = (
            source_analysis["warnings"]
            + test_analysis["warnings"]
        )

        return {
            "success": all(checks.values()),
            "checks": checks,
            "total_files": len(project_files),
            "python_files": len(python_files),
            "javascript_files": len(javascript_files),
            "primary_language": technology["primary_language"],
            "languages": technology["languages"],
            "technology": technology,
            "unsupported_source_files": unsupported,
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
            "functional_verification": {
                "requirements_coverage_report_present": coverage_report_present,
                "coverage_independently_verified": False,
                "ui_workflows_independently_verified": False,
                "scope": "Automated syntax and generated test execution only"
            },
            "manual_verification_required": True,
            "architecture_compliance_verified": False
        }
