import json
import tempfile

from pathlib import Path
from unittest.mock import patch

from agent.improvement_pipeline import ImprovementPipeline


class MockCodingAgent:

    def __init__(
        self,
        workspace,
        budget_manager=None,
        api_key=None,
        allow_windows_execution=False
    ):

        self.workspace = Path(workspace)
        self.budget = budget_manager
        self.allow_windows_execution = allow_windows_execution
        self.tool_history = []
        self.context_history = []

    def run(self, task, max_steps=30):

        print("\n[MOCK AGENT] Inspecting existing project.")

        # Improve the existing source code.

        source = self.workspace / "calculator.py"

        source.write_text(
            "def add(a, b):\n"
            "    return a + b\n\n"
            "def subtract(a, b):\n"
            "    return a - b\n",
            encoding="utf-8"
        )

        # Add regression tests without removing old tests.

        test_file = (
            self.workspace
            / "tests"
            / "test_regression.py"
        )

        test_file.write_text(
            "from calculator import subtract\n\n"
            "def test_subtract():\n"
            "    assert subtract(10, 3) == 7\n\n"
            "def test_negative_result():\n"
            "    assert subtract(3, 10) == -7\n",
            encoding="utf-8"
        )

        self.tool_history.append({
            "step": 1,
            "tool": "write_file",
            "success": True,
            "result": "Mock source improvement completed."
        })

        self.tool_history.append({
            "step": 2,
            "tool": "write_file",
            "success": True,
            "result": "Mock regression tests created."
        })

        self.context_history.append({
            "step": 1,
            "original_characters": 1000,
            "prepared_characters": 800,
            "characters_saved": 200,
            "reduction_percentage": 20.0
        })

        return (
            "Implemented subtraction and added "
            "two regression tests."
        )


def main():

    print("=" * 60)
    print("IMPROVEMENT PIPELINE TEST")
    print("=" * 60)

    with tempfile.TemporaryDirectory(
        prefix="improvement_test_"
    ) as temporary_directory:

        root = Path(temporary_directory)

        source = root / "original_project"
        output = root / "improved_project"

        source.mkdir()

        tests = source / "tests"
        tests.mkdir()

        original_code = (
            "def add(a, b):\n"
            "    return a + b\n"
        )

        (source / "calculator.py").write_text(
            original_code,
            encoding="utf-8"
        )

        (tests / "test_calculator.py").write_text(
            "from calculator import add\n\n"
            "def test_add():\n"
            "    assert add(2, 3) == 5\n",
            encoding="utf-8"
        )

        (source / "README.md").write_text(
            "# Calculator\n\nSimple calculator project.",
            encoding="utf-8"
        )

        (source / "requirements.txt").write_text(
            "pytest>=7.0\n",
            encoding="utf-8"
        )

        # Simulated sensitive and runtime files.

        (source / ".env").write_text(
            "API_KEY=fake_secret_for_testing",
            encoding="utf-8"
        )

        (source / "runtime.db").write_bytes(
            b"fake database"
        )

        cache = source / "__pycache__"
        cache.mkdir()

        (cache / "calculator.pyc").write_bytes(
            b"fake cache"
        )

        (source / "external_link.txt").symlink_to(
            source / ".env"
        )

        # Replace the real coding agent with our mock.

        with patch(
            "agent.improvement_pipeline.CodingAgent",
            MockCodingAgent
        ):

            pipeline = ImprovementPipeline(
                source_directory=source,
                output_directory=output,
                api_key="mock-api-key",
                budget=0.10
            )

            result = pipeline.run(
                improvement_task=(
                    "Add subtraction functionality "
                    "and regression tests."
                ),
                max_agent_steps=5
            )

        project = output / "project"
        reports = output / "reports"

        print("\n========== TEST RESULTS ==========")

        checks = {

            "Pipeline completed successfully":
                result["success"],

            "Agent Windows execution disabled":
                pipeline.agent.allow_windows_execution is False,

            "Verifier Windows execution disabled":
                pipeline.verifier.commands.allow_windows_execution is False,

            "Original project preserved":
                result["original_project_preserved"],

            "Original source unchanged":
                (source / "calculator.py").read_text(
                    encoding="utf-8"
                ) == original_code,

            "Improved source created":
                "def subtract" in (
                    project / "calculator.py"
                ).read_text(encoding="utf-8"),

            "Existing test preserved":
                (
                    project
                    / "tests"
                    / "test_calculator.py"
                ).read_bytes() == (
                    source
                    / "tests"
                    / "test_calculator.py"
                ).read_bytes(),

            "Regression tests created":
                (
                    project
                    / "tests"
                    / "test_regression.py"
                ).is_file(),

            "Baseline verification passed":
                result["baseline_success"],

            "Final verification passed":
                result["verification"]["success"],

            "Test count increased":
                result["test_comparison"]["before"] == 1
                and result["test_comparison"]["after"] == 3,

            "Modified file detected":
                "calculator.py" in result[
                    "changes"
                ]["modified_files"],

            "Added file detected":
                "tests/test_regression.py" in result[
                    "changes"
                ]["added_files"],

            "No original files removed":
                result["changes"]["removed_count"] == 0,

            "Sensitive file excluded":
                not (project / ".env").exists(),

            "Runtime database excluded":
                not (project / "runtime.db").exists(),

            "Symbolic link excluded":
                not (
                    project / "external_link.txt"
                ).is_symlink()
                and not (
                    project / "external_link.txt"
                ).exists(),

            "Cache file excluded":
                not (
                    project
                    / "__pycache__"
                    / "calculator.pyc"
                ).exists(),

            "Budget ledger created":
                (
                    reports / "budget_ledger.json"
                ).is_file(),

            "No API cost incurred":
                result["budget"]["estimated_cost_usd"] == 0,

            "All reports created":
                all(
                    (reports / filename).is_file()
                    for filename in [
                        "before_snapshot.json",
                        "after_snapshot.json",
                        "baseline_verification.json",
                        "verification_report.json",
                        "change_report.json",
                        "IMPROVEMENT_TASK.md",
                        "AGENT_REPORT.md",
                        "tool_history.json",
                        "context_history.json",
                        "budget_summary.json",
                        "improvement_result.json"
                    ]
                )
        }

        # Test protection against overlapping directories.

        try:

            ImprovementPipeline(
                source_directory=source,
                output_directory=source / "output"
            )

            checks["Overlapping directories rejected"] = False

        except ValueError:

            checks["Overlapping directories rejected"] = True

        # Test protection against overwriting output.

        try:

            ImprovementPipeline(
                source_directory=source,
                output_directory=output
            )

            checks["Existing output protected"] = False

        except FileExistsError:

            checks["Existing output protected"] = True

        passed = 0

        for name, success in checks.items():

            status = "PASSED" if success else "FAILED"

            print(f"{name}: {status}")

            if success:
                passed += 1

        print("\n========== CHANGE REPORT ==========")

        print(json.dumps(
            result["changes"],
            indent=2
        ))

        print("\n========== TEST COMPARISON ==========")

        print(json.dumps(
            result["test_comparison"],
            indent=2
        ))

        print("\n========== FINAL SUMMARY ==========")

        print(f"Passed: {passed}/{len(checks)}")
        print(f"Failed: {len(checks) - passed}")
        print("Actual API cost: $0.00")

        assert all(checks.values()), (
            "Some improvement pipeline tests failed."
        )

        print("\nALL IMPROVEMENT PIPELINE TESTS PASSED.")


if __name__ == "__main__":
    main()
