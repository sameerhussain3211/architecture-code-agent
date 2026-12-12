
import json
import tempfile

from pathlib import Path

from agent.verifier import ProjectVerifier
from tools.file_tools import FileTools


# Test 1: Verify the previously generated project

workspace = Path(
    "generated_projects/"
    "pipeline_test_yj_i6r0x/"
    "output/project"
)

assert workspace.is_dir(), (
    "Previously generated project not found"
)

verifier = ProjectVerifier(workspace)

print("========== GENERATED PROJECT VERIFICATION ==========")

result = verifier.verify()

print(json.dumps(result, indent=2))

assert result["success"] is True

assert (
    result["source_analysis"]["function_count"] >= 4
)

assert (
    result["test_analysis"]["test_function_count"] > 0
)

print("\nGenerated project verification: PASSED")


# Test 2: Detect incomplete implementations

workspace = tempfile.mkdtemp(
    prefix="verifier_test_",
    dir="generated_projects"
)

files = FileTools(workspace)

files.write_file(
    "example.py",
    """
def incomplete_function():
    pass


def unfinished_function():
    ...


def unsupported_function():
    raise NotImplementedError


def working_function():
    return 42
"""
)

files.write_file(
    "test_example.py",
    """
def test_meaningless():
    assert True
"""
)

files.write_file(
    "README.md",
    "# Example Project"
)

files.write_file(
    "requirements.txt",
    "pytest"
)

verifier = ProjectVerifier(workspace)

print("\n========== PLACEHOLDER DETECTION ==========")

result = verifier.verify()

print(json.dumps(result, indent=2))

assert len(
    result["source_analysis"]["warnings"]
) == 3

assert len(
    result["test_analysis"]["warnings"]
) == 1

assert result["warning_count"] == 4

print("\nPlaceholder detection: PASSED")
print("Trivial test detection: PASSED")


# Test 3: Detect missing deliverables

workspace = tempfile.mkdtemp(
    prefix="verifier_missing_",
    dir="generated_projects"
)

verifier = ProjectVerifier(workspace)

print("\n========== MISSING DELIVERABLES ==========")

result = verifier.verify()

print(json.dumps(result, indent=2))

assert result["success"] is False

assert result["checks"]["source_files_exist"] is False
assert result["checks"]["test_files_exist"] is False
assert result["checks"]["readme_exists"] is False

assert (
    result["checks"]["dependency_manifest_exists"]
    is False
)

print("\nMissing deliverables detection: PASSED")

print("\nAll enhanced verification tests passed!")
