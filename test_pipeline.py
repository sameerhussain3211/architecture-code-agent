
import json
import tempfile

from pathlib import Path

from agent.pipeline import ProjectPipeline


# Create a fresh test directory

base_directory = Path("generated_projects")

base_directory.mkdir(exist_ok=True)

test_directory = Path(
    tempfile.mkdtemp(
        prefix="pipeline_test_",
        dir=base_directory
    )
)

input_directory = test_directory / "inputs"

input_directory.mkdir()


# Create a small architecture document

architecture_document = """
# Calculator Architecture

## Project Overview

Implement a simple Python calculator library.

## Functional Requirements

- Add two numbers.
- Subtract two numbers.
- Multiply two numbers.
- Divide two numbers.
- Raise ValueError when dividing by zero.

## Technology Stack

- Python
- pytest

## Components

### Calculator Component

Implement four functions:

- add(a, b)
- subtract(a, b)
- multiply(a, b)
- divide(a, b)

## Testing Requirements

- Test addition.
- Test subtraction.
- Test multiplication.
- Test division.
- Test division by zero.

## Deliverables

- calculator.py
- test_calculator.py
- requirements.txt
- README.md
"""


architecture_view = """
# Architecture View

## Component Diagram

```plantuml
@startuml

component Calculator
component TestSuite

TestSuite --> Calculator : verifies

@enduml
```
"""


documentation_path = (
    input_directory / "Architecture_Documentation.md"
)

view_path = (
    input_directory / "Architecture_View.md"
)

documentation_path.write_text(
    architecture_document,
    encoding="utf-8"
)

view_path.write_text(
    architecture_view,
    encoding="utf-8"
)


# Initialize the complete pipeline

pipeline = ProjectPipeline(
    output_directory=test_directory / "output",
    budget=0.10
)


# Define the user task

task = """
Implement the calculator described in the supplied
architecture documents.

Keep the project small and simple.

Create all four calculator functions.

Division by zero must raise ValueError.

Include meaningful automated tests, requirements.txt
and README.md.

Execute the tests and fix any failures.

Do not create a GUI for this test project.
"""


# Execute the entire pipeline

result = pipeline.run(
    document_paths=[
        documentation_path,
        view_path
    ],
    user_task=task,
    max_agent_steps=12
)


# Display results

print("\n========== PIPELINE RESULT ==========")

print(json.dumps(
    result,
    indent=2
))


# Verify successful execution

assert result["success"] is True, (
    result.get(
        "error",
        "Project verification failed"
    )
)

assert result["status"] == "checks_passed"

assert pipeline.planner.llm.budget is pipeline.budget

assert pipeline.agent.llm.budget is pipeline.budget


# Verify report files

expected_reports = [
    "architecture.json",
    "planner_input.json",
    "IMPLEMENTATION_PLAN.md",
    "AGENT_REPORT.md",
    "verification_report.json",
    "tool_history.json",
    "budget_summary.json",
    "pipeline_result.json"
]

for filename in expected_reports:

    path = pipeline.reports_directory / filename

    assert path.is_file(), (
        f"Missing report: {filename}"
    )


print("\nShared budget verification: PASSED")

print("Report generation: PASSED")

print("Independent project verification: PASSED")

print("\nGenerated project directory:")

print(pipeline.project_directory)

print("\nReports directory:")

print(pipeline.reports_directory)

print("\nEnd-to-end pipeline integration: PASSED")
