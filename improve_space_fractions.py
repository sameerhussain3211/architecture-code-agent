
import json

from pathlib import Path

from agent.improvement_pipeline import ImprovementPipeline


def main():

    source_directory = (
        Path.home()
        / "Desktop"
        / "space_fractions_output"
        / "project"
    )

    output_directory = (
        Path.home()
        / "Desktop"
        / "space_fractions_improved"
    )

    improvement_task = """
Improve the existing Space Fractions desktop game.

Preserve the architecture, visual theme, existing
functionality and valid automated tests.

Make focused changes rather than rewriting the project.

REQUIRED FIXES:

1. Randomize displayed answer options once per question.
   Preserve correct answer identification.

2. Fix seeded questions containing mathematically
   equivalent duplicate options. Ensure exactly one
   correct option per question.

3. Prevent rapid or repeated answer clicks from
   skipping questions or incorrectly increasing scores.

4. Correct pause/resume behavior during answer feedback.
   Safely cancel or suspend pending GUI callbacks.

5. Validate administrator question inputs.
   Reject empty prompts, invalid fractions, duplicate
   options and missing correct answers.

6. Prevent incomplete and duplicate score records.

7. Handle empty question sets gracefully.

OPTIONAL IMPROVEMENTS:

- Scrollable score history.
- Show the correct answer after an incorrect response.

EXECUTION STRATEGY:

- Inspect only files relevant to the current fix.
- Implement fixes incrementally.
- Avoid reading every source file before making changes.
- Avoid repeatedly reading unchanged files.
- Keep tool outputs and explanations concise.
- Prioritize required fixes over optional improvements.

TESTING:

- Preserve valid existing tests.
- Add regression tests in a separate test file.
- Test the corrected edge cases.
- Run syntax checks and the complete test suite.
- Fix discovered failures and rerun tests.
- Update README.md with completed improvements.
- Do not launch interactive GUI windows through tools.
- Report unresolved issues and manual testing requirements.
- Never claim unverified functionality works.
"""

    print("=" * 60)
    print("SPACE FRACTIONS AUTONOMOUS IMPROVEMENT")
    print("=" * 60)

    print("\nSource project:", source_directory)
    print("Output directory:", output_directory)
    print("Additional estimated API budget: $0.20")

    pipeline = ImprovementPipeline(
        source_directory=source_directory,
        output_directory=output_directory,
        budget=0.20
    )

    result = pipeline.run(
        improvement_task=improvement_task,
        max_agent_steps=40
    )

    print("\n" + "=" * 60)
    print("FINAL IMPROVEMENT SUMMARY")
    print("=" * 60)

    print("Success:", result["success"])
    print("Status:", result["status"])

    print(
        "Original project preserved:",
        result.get("original_project_preserved")
    )

    print("\nTest comparison:")

    print(json.dumps(
        result.get("test_comparison", {}),
        indent=2
    ))

    print("\nFile changes:")

    print(json.dumps(
        result.get("changes", {}),
        indent=2
    ))

    print("\nBudget summary:")

    print(json.dumps(
        result["budget"],
        indent=2
    ))

    if result.get("error"):
        print("\nError:", result["error"])

    print(
        "\nImproved project:",
        result["project_directory"]
    )

    print(
        "Improvement reports:",
        result["reports_directory"]
    )

    print("\nManual verification is still required.")


if __name__ == "__main__":
    main()
