import json
from pathlib import Path


class TechnologyDetector:

    PYTHON_MANIFESTS = {
        "requirements.txt",
        "pyproject.toml",
        "setup.py",
        "Pipfile"
    }

    JAVASCRIPT_EXTENSIONS = {
        ".js",
        ".mjs",
        ".cjs"
    }

    UNSUPPORTED_EXTENSIONS = {".ts", ".tsx", ".mts", ".cts", ".jsx"}

    EXCLUDED_DIRECTORIES = {
        "__pycache__",
        ".pytest_cache",
        ".venv",
        "venv",
        "node_modules",
        ".git",
        "build",
        "dist",
        "coverage",
        ".next",
        ".cache"
    }

    def __init__(self, workspace):

        self.workspace = Path(workspace).resolve()

        if not self.workspace.is_dir():
            raise NotADirectoryError(
                f"Workspace not found: {workspace}"
            )

    def collect_files(self):

        files = []

        for path in self.workspace.rglob("*"):

            relative = path.relative_to(
                self.workspace
            )

            if any(
                part in self.EXCLUDED_DIRECTORIES
                for part in relative.parts
            ):
                continue

            if path.is_symlink():
                continue

            if not path.is_file():
                continue

            if not path.resolve().is_relative_to(
                self.workspace
            ):
                continue

            files.append(relative.as_posix())

        return sorted(files)

    def is_python_test(self, filename):

        path = Path(filename)

        return (
            path.suffix.lower() == ".py"
            and (
                path.name.startswith("test_")
                or path.name.endswith("_test.py")
            )
        )

    def is_javascript_test(self, filename):

        path = Path(filename)

        if path.suffix.lower() not in (
            self.JAVASCRIPT_EXTENSIONS
        ):
            return False

        if any(part.lower() in {"helpers", "fixtures", "__fixtures__", "__mocks__"} for part in path.parts[:-1]):
            return False

        return (
            path.stem.endswith(".test")
            or path.stem.endswith(".spec")
            or path.stem.startswith("test_")
            or "__tests__" in path.parts
            or (
                any(
                    part in {"test", "tests"}
                    for part in path.parts[:-1]
                )
                and path.stem.startswith("test")
            )
        )

    def read_package_json(self):

        path = self.workspace / "package.json"

        if not path.is_file():
            return {}, None

        if not path.resolve().is_relative_to(
            self.workspace
        ):
            return {}, "package.json is outside workspace"

        try:

            package = json.loads(
                path.read_text(encoding="utf-8")
            )

            if not isinstance(package, dict):
                raise ValueError(
                    "package.json must contain an object"
                )

            return package, None

        except (
            OSError,
            UnicodeError,
            ValueError
        ) as error:

            return {}, str(error)

    def detect_javascript_frameworks(
        self,
        package
    ):

        dependencies = {}

        for field in (
            "dependencies",
            "devDependencies"
        ):

            values = package.get(field, {})

            if isinstance(values, dict):
                dependencies.update(values)

        frameworks = []

        known_frameworks = {
            "express": "Express",
            "react": "React",
            "vue": "Vue",
            "next": "Next.js",
            "electron": "Electron",
            "fastify": "Fastify",
            "@angular/core": "Angular",
            "svelte": "Svelte"
        }

        for dependency, framework in (
            known_frameworks.items()
        ):

            if dependency in dependencies:
                frameworks.append(framework)

        return frameworks

    def detect_javascript_test_runner(
        self,
        package
    ):

        dependencies = {}

        for field in (
            "dependencies",
            "devDependencies"
        ):

            values = package.get(field, {})

            if isinstance(values, dict):
                dependencies.update(values)

        scripts = package.get("scripts", {})

        if not isinstance(scripts, dict):
            scripts = {}

        test_script = scripts.get("test", "")

        if not isinstance(test_script, str):
            test_script = ""

        if "jest" in dependencies:
            return "jest"

        if "vitest" in dependencies:
            return "vitest"

        if "mocha" in dependencies:
            return "mocha"

        if "node --test" in test_script:
            return "node:test"

        if test_script.strip():
            return "npm"

        return None

    def detect(self):

        files = self.collect_files()

        python_files = [
            filename
            for filename in files
            if Path(filename).suffix.lower() == ".py"
        ]

        javascript_files = [
            filename
            for filename in files
            if Path(filename).suffix.lower()
            in self.JAVASCRIPT_EXTENSIONS
        ]

        python_tests = [
            filename
            for filename in python_files
            if self.is_python_test(filename)
        ]

        javascript_tests = [
            filename
            for filename in javascript_files
            if self.is_javascript_test(filename)
        ]

        python_sources = [
            filename
            for filename in python_files
            if filename not in python_tests
            and Path(filename).name != "conftest.py"
        ]

        javascript_sources = [
            filename
            for filename in javascript_files
            if filename not in javascript_tests
        ]

        python_manifests = sorted(
            filename
            for filename in files
            if filename in self.PYTHON_MANIFESTS
        )

        javascript_manifests = [
            filename
            for filename in files
            if filename == "package.json"
        ]

        package, package_error = (
            self.read_package_json()
        )

        has_python = bool(
            python_files or python_manifests
        )

        has_javascript = bool(
            javascript_files
            or javascript_manifests
        )

        languages = []

        if has_python:
            languages.append("python")

        if has_javascript:
            languages.append("javascript")

        if has_python and has_javascript:
            primary_language = "mixed"

        elif has_python:
            primary_language = "python"

        elif has_javascript:
            primary_language = "javascript"

        else:
            primary_language = "unknown"

        scripts = package.get("scripts", {})

        if not isinstance(scripts, dict):
            scripts = {}

        return {
            "primary_language": primary_language,

            "languages": languages,

            "total_files": len(files),

            "project_files": files,
            "unsupported_source_files": [
                name for name in files
                if Path(name).suffix.lower() in self.UNSUPPORTED_EXTENSIONS
            ],

            "python": {
                "detected": has_python,
                "source_files": python_sources,
                "test_files": python_tests,
                "dependency_manifests": (
                    python_manifests
                ),
                "test_runner": (
                    "pytest"
                    if python_tests
                    else None
                )
            },

            "javascript": {
                "detected": has_javascript,
                "source_files": javascript_sources,
                "test_files": javascript_tests,
                "dependency_manifests": (
                    javascript_manifests
                ),
                "frameworks": (
                    self.detect_javascript_frameworks(
                        package
                    )
                ),
                "test_runner": (
                    self.detect_javascript_test_runner(
                        package
                    )
                ),
                "scripts": scripts,
                "package_error": package_error
            },

            "docker": {
                "dockerfile_exists": (
                    "Dockerfile" in files
                ),
                "compose_exists": any(
                    filename in files
                    for filename in (
                        "docker-compose.yml",
                        "docker-compose.yaml",
                        "compose.yml",
                        "compose.yaml"
                    )
                )
            },

            "readme_exists": (
                "README.md" in files
            )
        }
