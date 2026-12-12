
import json

from pathlib import Path

from agent.improvement_pipeline import ImprovementPipeline


def main():

    desktop = Path.home() / "Desktop"

    original_output = (
        desktop / "space_fractions_v3"
    )

    source_directory = (
        original_output / "project"
    )

    ledger_path = (
        original_output
        / "reports"
        / "budget_ledger.json"
    )

    output_directory = (
        desktop / "space_fractions_v3_repaired"
    )

    if not source_directory.is_dir():

        raise FileNotFoundError(
            f"Original project not found: "
            f"{source_directory}"
        )

    if not ledger_path.is_file():

        raise FileNotFoundError(
            f"Original budget ledger not found: "
            f"{ledger_path}"
        )

    if (
        output_directory.exists()
        and any(output_directory.iterdir())
    ):

        raise FileExistsError(
            f"Repair output directory is not empty: "
            f"{output_directory}"
        )

    improvement_task = """
Repair the existing Space Fractions desktop game.

Preserve its current architecture, visual theme,
gameplay, persistence and working functionality.

PRIORITY 1: ADMIN QUESTION EDITING

Manual testing confirmed that adding and deleting
questions works, but editing and saving fails.

The following exception occurs in:

space_fractions/ui/admin_scene.py, line 132

TypeError: QuestionRepository.update() takes
2 positional arguments but 3 were given

The GUI currently calls:

self.app.question_repository.update(
    self._editing_id, question
)

Inspect the repository and Question model contracts.

Correct the interface mismatch while preserving
the existing question ID during updates.

Verify that editing updates the existing database
record instead of inserting a duplicate.

PRIORITY 2: ADMIN SCROLLING AND NAVIGATION

The administrator question list extends beyond
the visible application window.

The user cannot reach the Back button and becomes
stuck inside the administration screen.

Implement a scrollable question list.

Keep the Back to Main Menu button permanently
visible outside the scrollable area.

Ensure navigation and editing remain accessible
at the application's minimum window size.

Preserve add, edit, delete and validation behavior.

PRIORITY 3: AUTOMATED TEST FAILURES

The current automated test suite contains:

28 passed
6 failed

Four failures occur in test_question_repository.py:

- test_insert_and_get_all
- test_get_by_id
- test_update
- test_delete

The repository insert method returns a Question
object while the tests expect an integer ID.

Inspect the intended repository contract and
all relevant callers.

Make the implementation and tests consistent.

Do not blindly change tests to hide defects.

Two failures occur in test_question_service.py:

- test_validate_question_wrong_option_count
- test_validate_question_duplicate_options

Invalid Question objects raise ValueError during
construction before service validation occurs.

Preserve strict model validation.

Correct inconsistent tests to verify the intended
validation behavior without weakening coverage.

PRIORITY 4: FRACTION ANSWER VALIDATION

Inspect the default seed questions.

Ensure each question has exactly one mathematically
correct answer option.

For example, 1/2 and 2/4 are mathematically
equivalent and must not appear as competing correct
answers in the same question.

Correct ambiguous seed questions if present.

REPAIR STRATEGY:

- Inspect only files relevant to the reported defects.
- Address one related group of defects at a time.
- Make focused changes immediately after inspection.
- Prefer edit_file for small targeted corrections.
- Do not repeatedly read unchanged files.
- Do not rewrite the entire application.
- Run relevant tests early.
- Add meaningful regression tests for repaired defects.
- Preserve all existing valid tests.
- Run syntax checks and the full automated test suite.
- Correct remaining failures and repeat verification.
- Do not launch an interactive GUI through command tools.
- Update README if necessary.
- Do not copy historical compression markers into code.
- Clearly distinguish automated verification from
  pending manual GUI verification.

Prioritize completing the reported repairs over
additional features or unrelated improvements.

Return a concise final report describing the fixes,
modified files, tests and remaining limitations.
"""

    print("=" * 65)
    print("SPACE FRACTIONS V3 - AUTONOMOUS REPAIR")
    print("=" * 65)

    print("Original project:", source_directory)
    print("Repair output:", output_directory)
    print("Shared budget ledger:", ledger_path)
    print("Total project budget: $1.00")

    pipeline = ImprovementPipeline(
        source_directory=source_directory,
        output_directory=output_directory,
        budget=1.0,
        ledger_path=ledger_path
    )

    print("\n========== STARTING BUDGET ==========")

    print(
        json.dumps(
            pipeline.budget.get_summary(),
            indent=2
        )
    )

    if pipeline.budget.remaining_budget() <= 0:

        raise RuntimeError(
            "No remaining project budget."
        )

    result = pipeline.run(
        improvement_task=improvement_task,
        max_agent_steps=35
    )

    print("\n========== FINAL REPAIR RESULT ==========")

    print(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
            default=str
        )
    )

    print("\nOriginal project:")
    print(source_directory)

    print("\nRepaired project:")
    print(output_directory / "project")

    print("\nRepair reports:")
    print(output_directory / "reports")

    print("\nShared budget ledger:")
    print(ledger_path)


if __name__ == "__main__":

    main()
