
import json
from pathlib import Path

from agent.pipeline import ProjectPipeline


def main():

    project_root = Path(__file__).resolve().parent

    documentation_path = (
        project_root
        / "input_documents"
        / "Architecture_Documentation.md"
    )

    architecture_view_path = (
        project_root
        / "input_documents"
        / "Architecture_View.md"
    )

    output_directory = (
        Path.home()
        / "Desktop"
        / "space_fractions_v3"
    )

    budget = 1.0

    for document in [
        documentation_path,
        architecture_view_path
    ]:

        if not document.is_file():

            raise FileNotFoundError(
                f"Required document not found: {document}"
            )

    if (
        output_directory.exists()
        and any(output_directory.iterdir())
    ):

        raise RuntimeError(
            "Output directory is not empty. "
            "Preserve existing results and use "
            "a new output directory."
        )

    user_task = """
Generate a complete, functional Space Fractions
educational desktop game based on the supplied
architectural documentation and UML views.

TECHNOLOGY:

- Python
- Tkinter desktop GUI
- SQLite for local persistence
- pytest for automated testing

FUNCTIONAL REQUIREMENTS:

1. Implement the functional requirements and
   component responsibilities described in the
   supplied architecture documents.

2. Create a visually engaging space-themed desktop
   interface suitable for sixth-grade students.

3. Include an introductory scene, main menu,
   fraction questions, gameplay, scoring,
   feedback, pause/resume, help, ending scene,
   score history and question administration.

4. Randomize question order and answer options.

5. Ensure each question has exactly one
   mathematically correct answer option.

6. Prevent duplicate answer submissions caused
   by rapid or repeated button clicks.

7. Handle delayed GUI callbacks safely during
   pause, resume and navigation.

8. Validate administrator input before saving
   questions.

9. Handle empty question datasets gracefully.

10. Prevent duplicate or incomplete game-score
    records from being saved.

11. Persist questions and completed game scores
    using SQLite.

12. Maintain a practical modular architecture
    with clear separation of responsibilities.

DELIVERABLES:

- Complete project directory structure.
- All required source-code files.
- Root-level main.py entry point.
- requirements.txt.
- README.md with installation and usage instructions.
- Meaningful automated tests.
- Documentation of desktop-specific architectural
  adaptations and any unimplemented requirements.

IMPLEMENTATION INSTRUCTIONS:

- Generate the project incrementally.
- Prioritize a complete playable game before
  optional enhancements.
- Implement the GUI and entry point before
  spending excessive effort on additional tests.
- Avoid placeholders and unfinished functions.
- Avoid unnecessary infrastructure complexity.
- Use targeted edit_file operations for small
  corrections instead of rewriting entire files.
- Never copy historical context-compression
  markers into source files.
- Avoid repeated inspection of unchanged files.
- Check syntax and execute automated tests.
- Analyze failures and correct their root causes.
- Preserve valid existing tests.
- Add meaningful regression tests where appropriate.
- Rerun verification after corrections.
- Do not launch interactive GUI programs through
  non-interactive execution tools.
- Clearly distinguish automated verification
  from pending manual GUI verification.
- Report unresolved requirements honestly.

The final result must be a desktop application,
not a browser-based application.

Prioritize correctness, completeness, usability
and efficient API token consumption.
"""

    print("=" * 60)
    print("SPACE FRACTIONS V3 GENERATION")
    print("=" * 60)

    print(f"Output directory: {output_directory}")
    print(f"Generation budget: ${budget:.2f}")
    print("Model: deepseek-v4-pro")

    pipeline = ProjectPipeline(
        output_directory=output_directory,
        budget=budget
    )

    result = pipeline.run(
        document_paths=[
            documentation_path,
            architecture_view_path
        ],
        user_task=user_task,
        max_agent_steps=50
    )

    print("\n" + "=" * 60)
    print("FINAL GENERATION RESULT")
    print("=" * 60)

    print(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
            default=str
        )
    )

    print("\nGenerated project:")
    print(output_directory / "project")

    print("\nGeneration reports:")
    print(output_directory / "reports")


if __name__ == "__main__":

    main()
