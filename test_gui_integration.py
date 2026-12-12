
import tkinter as tk
import tempfile
import time
import json

from pathlib import Path
from unittest.mock import patch

from gui.app import CodingAgentApp


class MockPipeline:

    instances = []

    def __init__(
        self,
        output_directory,
        api_key=None,
        budget=1.0,
        initial_cost=0.0,
        allow_windows_execution=False
    ):

        self.output_directory = Path(
            output_directory
        )

        self.project_directory = (
            self.output_directory / "project"
        )

        self.reports_directory = (
            self.output_directory / "reports"
        )

        self.api_key = api_key
        self.budget = budget
        self.initial_cost = initial_cost
        self.allow_windows_execution = allow_windows_execution

        self.run_arguments = None

        MockPipeline.instances.append(self)

        self.project_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.reports_directory.mkdir(
            parents=True,
            exist_ok=True
        )

    def run(
        self,
        document_paths,
        user_task,
        max_agent_steps=50
    ):

        self.run_arguments = {
            "document_paths": document_paths,
            "user_task": user_task,
            "max_agent_steps": max_agent_steps
        }

        stages = [
            "Loading architecture documents",
            "Preprocessing architecture into JSON",
            "Creating implementation plan",
            "Generating source files",
            "Executing automated tests",
            "Verifying generated project"
        ]

        for stage in stages:

            print(f"[MOCK] {stage}")

            time.sleep(0.3)

        # Create harmless simulated output files.

        (self.project_directory / "main.py").write_text(
            'print("Mock generation successful")',
            encoding="utf-8"
        )

        (self.project_directory / "README.md").write_text(
            "# Mock Project",
            encoding="utf-8"
        )

        ledger_path = (
            self.reports_directory
            / "budget_ledger.json"
        )

        ledger = {
            "budget_usd": self.budget,
            "total_cost_usd": 0.025,
            "request_count": 3
        }

        ledger_path.write_text(
            json.dumps(ledger, indent=2),
            encoding="utf-8"
        )

        return {
            "success": True,

            "status": "checks_passed",

            "project_directory": str(
                self.project_directory
            ),

            "reports_directory": str(
                self.reports_directory
            ),

            "verification": {
                "warning_count": 0
            },

            "budget": {
                "requests": 3,
                "input_tokens": 6000,
                "output_tokens": 4000,
                "total_tokens": 10000,
                "estimated_cost_usd": 0.025,
                "remaining_budget_usd": 0.975,
                "persistent_budget": True,
                "ledger_path": str(ledger_path)
            }
        }


def main():

    print(
        "========== GUI INTEGRATION TEST =========="
    )

    with tempfile.TemporaryDirectory(
        prefix="gui_integration_"
    ) as temp_directory:

        workspace = Path(temp_directory)

        documentation = (
            workspace
            / "Architecture_Documentation.md"
        )

        architecture_view = (
            workspace
            / "Architecture_View.md"
        )

        documentation.write_text(
            "# Mock Architecture Documentation",
            encoding="utf-8"
        )

        architecture_view.write_text(
            "# Mock Architecture View",
            encoding="utf-8"
        )

        output_directory = (
            workspace / "output"
        )

        root = tk.Tk()

        app = CodingAgentApp(root)

        app.api_key.set(
            "mock-test-api-key"
        )

        app.documentation_path.set(
            str(documentation)
        )

        app.architecture_view_path.set(
            str(architecture_view)
        )

        app.output_directory.set(
            str(output_directory)
        )

        app.task_input.delete(
            "1.0",
            "end"
        )

        app.task_input.insert(
            "1.0",
            "Test the GUI pipeline integration."
        )

        checks = {}

        started_at = time.monotonic()

        def verify_results():

            if (
                time.monotonic() - started_at
                > 30
            ):

                checks["Test timeout"] = False

                root.quit()

                return

            if app.is_running:

                root.after(
                    100,
                    verify_results
                )

                return

            instances = MockPipeline.instances

            checks["Pipeline initialized"] = (
                len(instances) == 1
            )

            if not instances:

                root.quit()

                return

            pipeline = instances[0]

            checks["Fresh project budget"] = (
                pipeline.budget == 1.0
            )

            checks["Zero initial spending"] = (
                pipeline.initial_cost == 0.0
            )

            checks["Windows execution disabled on Linux"] = (
                pipeline.allow_windows_execution is False
            )

            checks["Correct API key passed"] = (
                pipeline.api_key
                == "mock-test-api-key"
            )

            checks["Correct input documents"] = (
                pipeline.run_arguments is not None
                and pipeline.run_arguments[
                    "document_paths"
                ] == [
                    str(documentation.resolve()),
                    str(architecture_view.resolve())
                ]
            )

            checks["Maximum agent steps"] = (
                pipeline.run_arguments is not None
                and pipeline.run_arguments[
                    "max_agent_steps"
                ] == 50
            )

            checks["Project files created"] = (
                output_directory
                / "project"
                / "main.py"
            ).is_file()

            checks["Budget ledger created"] = (
                output_directory
                / "reports"
                / "budget_ledger.json"
            ).is_file()

            checks["Budget displayed correctly"] = (
                "$0.0250" in app.budget_status.get()
                and "$0.9750" in app.budget_status.get()
            )

            checks["Generation completed"] = (
                app.status.get()
                == "Verification checks passed"
            )

            checks["Generate button restored"] = (
                not app.generate_button.instate(
                    ["disabled"]
                )
            )

            log_content = app.log_output.get(
                "1.0",
                "end"
            )

            checks["Execution logs displayed"] = (
                "[MOCK]" in log_content
            )

            checks["API key not exposed in logs"] = (
                "mock-test-api-key"
                not in log_content
            )

            root.quit()

        with patch(
            "gui.app.ProjectPipeline",
            MockPipeline
        ), patch(
            "gui.app.messagebox.askyesno",
            return_value=True
        ), patch(
            "gui.app.messagebox.showinfo"
        ) as success_dialog, patch(
            "gui.app.messagebox.showerror"
        ) as error_dialog, patch(
            "gui.app.messagebox.showwarning"
        ):

            root.after(
                500,
                app.start_generation
            )

            root.after(
                700,
                verify_results
            )

            root.mainloop()

            checks["Success dialog displayed"] = (
                success_dialog.called
            )

            checks["No error dialog"] = (
                not error_dialog.called
            )

        root.destroy()

        print(
            "\n========== TEST RESULTS =========="
        )

        for name, passed in checks.items():

            status = (
                "PASSED" if passed else "FAILED"
            )

            print(f"{name}: {status}")

        passed_count = sum(
            checks.values()
        )

        print(
            f"\nPassed: {passed_count}/{len(checks)}"
        )

        assert checks and all(
            checks.values()
        ), "GUI integration test failed."

        print(
            "\nAll GUI integration tests passed!"
        )

        print("Actual API cost: $0.00")


if __name__ == "__main__":

    main()
