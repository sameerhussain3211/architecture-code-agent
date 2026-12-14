
import json

from unittest.mock import patch

from agent.pipeline import ProjectPipeline
from agent.improvement_pipeline import ImprovementPipeline


def test_generation_pipeline_initialization(tmp_path):

    with (
        patch("agent.pipeline.ArchitecturePlanner"),
        patch("agent.pipeline.CodingAgent")
    ):

        pipeline = ProjectPipeline(
            output_directory=tmp_path / "output",
            budget=1.0
        )

    assert pipeline.project_directory.is_dir()

    assert pipeline.reports_directory.is_dir()

    assert pipeline.budget.get_summary()["requests"] == 0


def test_generation_verification_report(
    tmp_path,
    capsys
):

    with (
        patch("agent.pipeline.ArchitecturePlanner"),
        patch("agent.pipeline.CodingAgent")
    ):

        pipeline = ProjectPipeline(
            output_directory=tmp_path / "output",
            budget=1.0
        )

    verification = {
        "success": False,
        "primary_language": "javascript",
        "source_files": ["main.js"],
        "test_files": ["main.test.js"],
        "checks": {
            "source_files_exist": True,
            "automated_tests_passed": False
        },
        "source_analysis": {
            "function_count": 0,
            "class_count": 0
        },
        "test_analysis": {
            "test_function_count": 0
        },
        "warning_count": 0,
        "warnings": [],
        "test_result": {
            "success": False,
            "stdout": "",
            "stderr": "Jest is not installed"
        }
    }

    with patch.object(
        pipeline.verifier,
        "verify",
        return_value=verification
    ):

        result = pipeline.verify_project()

    assert result == verification

    report = (
        pipeline.reports_directory
        / "verification_report.json"
    )

    assert report.is_file()

    assert json.loads(
        report.read_text(encoding="utf-8")
    ) == verification

    output = capsys.readouterr().out

    assert "javascript" in output

    assert "Jest is not installed" in output

    assert "Python source functions" in output


def create_improvement_pipeline(tmp_path):

    source = tmp_path / "source"

    source.mkdir()

    (source / "main.js").write_text(
        "const value = 10;",
        encoding="utf-8"
    )

    pipeline = ImprovementPipeline(
        source_directory=source,
        output_directory=tmp_path / "output",
        budget=1.0
    )

    return pipeline


def test_javascript_dependency_exclusions(tmp_path):

    pipeline = create_improvement_pipeline(
        tmp_path
    )

    for directory in [
        "node_modules",
        "coverage",
        ".next",
        ".cache"
    ]:

        assert pipeline.should_exclude(directory)


def test_preserve_project_manifests(tmp_path):

    pipeline = create_improvement_pipeline(
        tmp_path
    )

    for filename in [
        "package.json",
        "package-lock.json",
        "requirements.txt",
        "README.md",
        "Dockerfile",
        "docker-compose.yml",
        ".env.example"
    ]:

        assert not pipeline.should_exclude(filename)


def test_preserve_secret_exclusions(tmp_path):

    pipeline = create_improvement_pipeline(
        tmp_path
    )

    for filename in [
        ".env",
        ".env.production",
        "credentials.json",
        "private.key",
        "secret.pem"
    ]:

        assert pipeline.should_exclude(filename)


def test_copy_javascript_project(tmp_path):

    pipeline = create_improvement_pipeline(
        tmp_path
    )

    source = pipeline.source_directory

    dependencies = source / "node_modules"

    dependencies.mkdir()

    (dependencies / "dependency.js").write_text(
        "const dependency = true;",
        encoding="utf-8"
    )

    (source / "package.json").write_text(
        '{"name": "example"}',
        encoding="utf-8"
    )

    pipeline.copy_project()

    assert (
        pipeline.project_directory / "main.js"
    ).is_file()

    assert (
        pipeline.project_directory / "package.json"
    ).is_file()

    assert not (
        pipeline.project_directory / "node_modules"
    ).exists()

    assert dependencies.exists()


def test_snapshot_ignores_dependencies(tmp_path):

    pipeline = create_improvement_pipeline(
        tmp_path
    )

    source = pipeline.source_directory

    before = pipeline.create_snapshot(source)

    dependencies = source / "node_modules"

    dependencies.mkdir()

    (dependencies / "library.js").write_text(
        "const library = true;",
        encoding="utf-8"
    )

    after = pipeline.create_snapshot(source)

    assert before == after


def test_snapshot_detects_javascript_changes(tmp_path):

    pipeline = create_improvement_pipeline(
        tmp_path
    )

    source = pipeline.source_directory

    before = pipeline.create_snapshot(source)

    (source / "main.js").write_text(
        "const value = 20;",
        encoding="utf-8"
    )

    after = pipeline.create_snapshot(source)

    changes = pipeline.compare_snapshots(
        before,
        after
    )

    assert changes["modified_files"] == [
        "main.js"
    ]

    assert changes["modified_count"] == 1


def test_improvement_budget_initialization(tmp_path):

    pipeline = create_improvement_pipeline(
        tmp_path
    )

    summary = pipeline.budget.get_summary()

    assert summary["requests"] == 0

    assert summary["estimated_cost_usd"] == 0

    assert summary["remaining_budget_usd"] == 1.0
