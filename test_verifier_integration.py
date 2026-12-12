
import json
import shutil
import tempfile

from pathlib import Path

from agent.pipeline import ProjectPipeline


# Locate the previously generated project

source_project = Path(
    "generated_projects/"
    "pipeline_test_yj_i6r0x/"
    "output/project"
)

assert source_project.is_dir(), (
    "Previously generated project not found"
)


# Create a fresh output directory

output_directory = Path(
    tempfile.mkdtemp(
        prefix="verifier_integration_",
        dir="generated_projects"
    )
)


# Initialize pipeline
# No API request is made during initialization.

pipeline = ProjectPipeline(
    output_directory=output_directory,
    budget=0.10
)


# Copy the previously generated project

shutil.copytree(
    source_project,
    pipeline.project_directory,
    dirs_exist_ok=True,
    ignore=shutil.ignore_patterns(
        "__pycache__",
        ".pytest_cache",
        ".venv",
        "venv"
    )
)


# Execute the integrated verifier

print("========== VERIFIER INTEGRATION ==========")

result = pipeline.verify_project()

print(json.dumps(
    result,
    indent=2
))


# Verify the results

assert result["success"] is True

assert result["warning_count"] == 0

assert (
    result["source_analysis"]["function_count"] >= 4
)

assert (
    result["test_analysis"]["test_function_count"] >= 13
)

assert result["manual_verification_required"] is True

assert result["architecture_compliance_verified"] is False


# Verify report generation

report_path = (
    pipeline.reports_directory
    / "verification_report.json"
)

assert report_path.is_file()

saved_report = json.loads(
    report_path.read_text(encoding="utf-8")
)

assert saved_report == result

print("\nVerification report generation: PASSED")


# Confirm no API requests were made

budget_summary = pipeline.budget.get_summary()

assert budget_summary["requests"] == 0

assert budget_summary["estimated_cost_usd"] == 0

print("\n========== BUDGET SUMMARY ==========")

print(json.dumps(
    budget_summary,
    indent=2
))

print("\nReport saved at:")
print(report_path.resolve())

print("\nEnhanced verifier integration: PASSED")