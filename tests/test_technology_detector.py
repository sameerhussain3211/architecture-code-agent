
import json

from tools.technology_detector import TechnologyDetector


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


def test_detect_python_project(tmp_path):

    create_file(
        tmp_path,
        "main.py",
        "print('Hello')"
    )

    create_file(
        tmp_path,
        "requirements.txt",
        "pytest"
    )

    create_file(
        tmp_path,
        "tests/test_main.py",
        "def test_main(): pass"
    )

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert result["primary_language"] == "python"
    assert result["python"]["detected"] is True
    assert result["javascript"]["detected"] is False
    assert result["python"]["test_runner"] == "pytest"
    assert result["python"]["source_files"] == [
        "main.py"
    ]


def test_detect_javascript_project(tmp_path):

    create_file(
        tmp_path,
        "src/server.js",
        "console.log('Hello');"
    )

    create_file(
        tmp_path,
        "tests/server.test.js",
        "test('example', () => {});"
    )

    create_file(
        tmp_path,
        "package.json",
        json.dumps({
            "dependencies": {
                "express": "^4.18.0"
            },
            "devDependencies": {
                "jest": "^29.7.0"
            },
            "scripts": {
                "test": "jest --runInBand"
            }
        })
    )

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert result["primary_language"] == "javascript"
    assert result["javascript"]["detected"] is True
    assert result["python"]["detected"] is False
    assert result["javascript"]["test_runner"] == "jest"
    assert "Express" in result["javascript"]["frameworks"]
    assert result["javascript"]["source_files"] == [
        "src/server.js"
    ]
    assert result["javascript"]["test_files"] == [
        "tests/server.test.js"
    ]


def test_detect_mixed_project(tmp_path):

    create_file(tmp_path, "backend/main.py")
    create_file(tmp_path, "frontend/app.js")

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert result["primary_language"] == "mixed"

    assert result["languages"] == [
        "python",
        "javascript"
    ]


def test_detect_empty_project(tmp_path):

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert result["primary_language"] == "unknown"
    assert result["total_files"] == 0


def test_ignore_dependency_directories(tmp_path):

    create_file(tmp_path, "main.py")
    create_file(tmp_path, "node_modules/example/index.js")
    create_file(tmp_path, "venv/example.py")
    create_file(tmp_path, ".git/example.js")
    create_file(tmp_path, "dist/bundle.js")

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert result["primary_language"] == "python"
    assert result["total_files"] == 1


def test_detect_docker_files(tmp_path):

    create_file(tmp_path, "Dockerfile")
    create_file(tmp_path, "docker-compose.yml")

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert result["docker"]["dockerfile_exists"] is True
    assert result["docker"]["compose_exists"] is True


def test_detect_javascript_test_patterns(tmp_path):

    create_file(tmp_path, "src/app.js")
    create_file(tmp_path, "tests/app.test.js")
    create_file(tmp_path, "tests/game.spec.js")
    create_file(tmp_path, "__tests__/user.js")

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert len(
        result["javascript"]["test_files"]
    ) == 3

    assert result["javascript"]["source_files"] == [
        "src/app.js"
    ]


def test_invalid_package_json(tmp_path):

    create_file(
        tmp_path,
        "package.json",
        "{invalid json"
    )

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert result["javascript"]["detected"] is True

    assert result["javascript"]["package_error"] is not None


def test_detect_node_builtin_tests(tmp_path):

    create_file(
        tmp_path,
        "package.json",
        json.dumps({
            "scripts": {
                "test": "node --test"
            }
        })
    )

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert result["javascript"]["test_runner"] == (
        "node:test"
    )


def test_detect_readme_and_manifest(tmp_path):

    create_file(tmp_path, "README.md", "# Project")
    create_file(tmp_path, "package.json", "{}")

    result = TechnologyDetector(
        tmp_path
    ).detect()

    assert result["readme_exists"] is True

    assert result["javascript"]["dependency_manifests"] == [
        "package.json"
    ]
