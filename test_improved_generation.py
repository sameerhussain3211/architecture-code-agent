
import json

from pathlib import Path

from agent.pipeline import ProjectPipeline


def main():

    project_root = Path(__file__).resolve().parent

    documentation = (
        project_root
        / "input_documents"
        / "Architecture_Documentation.md"
    )

    architecture_view = (
        project_root
        / "input_documents"
        / "Architecture_View.md"
    )

    output_directory = (
        Path.home()
        / "Desktop"
        / "space_fractions_v2"
    )

    document_paths = [
        documentation,
        architecture_view
    ]

    for document in document_paths:

        if not document.is_file():

            raise FileNotFoundError(
                f"Missing input document: {document}"
            )

    if (
        output_directory.exists()
        and any(output_directory.iterdir())
    ):

        raise RuntimeError(
            f"Output directory is not empty: "
            f"{output_directory}"
        )

    user_task = """
Generate a complete desktop implementation of
Space Fractions using the supplied architecture
documentation and UML diagrams.

Preserve the functional requirements, game mechanics,
component responsibilities and interactions described
in the supplied documents wherever practical.

Use Python, Tkinter and SQLite to create a standalone
desktop application rather than a web application.

Requirements:

- Create a visually engaging space-themed educational
  game suitable for sixth-grade students.

- Implement the main menu, gameplay, fraction questions,
  answer feedback, scoring, pause and resume, ending
  screen, score history, help and question management.

- Preserve the Playing, Paused and GameOver states.

- Include an introductory scene where practical.

- Randomize question and answer option ordering.

- Ensure each multiple-choice question has exactly
  one mathematically correct answer.

- Prevent repeated button clicks from submitting
  multiple answers to the same question.

- Handle delayed GUI callbacks safely during pause,
  resume and navigation.

- Validate administrator question inputs.

- Handle empty question banks gracefully.

- Prevent duplicate and incomplete score records.

- Persist questions and completed scores using SQLite.

- Use a modular project structure with separate models,
  controllers, services and views.

- Include main.py, README.md, a dependency manifest
  and meaningful automated tests.

- Test normal behavior, invalid inputs, state transitions
  and important edge cases.

- Check syntax, execute automated tests and correct
  discovered errors autonomously.

- Do not launch interactive GUI programs during
  automated verification.

- Avoid placeholders and incomplete implementations.

- Generate files incrementally.

- Avoid repeatedly inspecting unchanged files.

- Document architectural adaptations and any
  unimplemented requirements honestly.

Prioritize a complete, reliable desktop game over
unnecessary cloud infrastructure.
"""

    print("=" * 60)
    print("IMPROVED AGENT - REAL GENERATION TEST")
    print("=" * 60)

    print(f"Output directory: {output_directory}")
    print("Maximum API budget: $0.25")
    print("Maximum agent steps: 50")

    pipeline = ProjectPipeline(
        output_directory=output_directory,
        budget=0.25
    )

    result = pipeline.run(
        document_paths=document_paths,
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
            default=str
        )
    )

    print(
        f"\nGenerated project: "
        f"{output_directory / 'project'}"
    )

    print(
        f"Generation reports: "
        f"{output_directory / 'reports'}"
    )


if __name__ == "__main__":
    main()
