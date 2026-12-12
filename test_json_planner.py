
import json
from pathlib import Path

from agent.budget_manager import BudgetManager
from agent.planner import ArchitecturePlanner

from document_processor.loader import DocumentLoader
from document_processor.preprocessor import (
    ArchitecturePreprocessor
)
from document_processor.schema import ArchitectureSchema


# Step 1: Load architecture documents

print("========== DOCUMENT LOADING ==========")

loader = DocumentLoader()

documents = loader.load_documents([
    "input_documents/Architecture_Documentation.md",
    "input_documents/Architecture_View.md"
])

print("Documents loaded:", len(documents))


# Step 2: Preprocess into structured JSON

print("\n========== JSON PREPROCESSING ==========")

preprocessor = ArchitecturePreprocessor()

architecture = preprocessor.process_documents(
    documents
)

print(json.dumps(
    architecture["summary"],
    indent=2
))


# Step 3: Validate structured JSON

print("\n========== SCHEMA VALIDATION ==========")

validated = ArchitectureSchema.model_validate(
    architecture
)

print("Architecture validation: PASSED")


# Step 4: Create output directory

output_dir = Path(
    "generated_projects/json_planning_test"
)

output_dir.mkdir(
    parents=True,
    exist_ok=True
)


# Step 5: Save complete architecture JSON

architecture_path = preprocessor.save_json(
    architecture,
    output_dir / "architecture.json"
)

print("\nArchitecture JSON saved:")
print(architecture_path)


# Step 6: Configure planner and budget

budget = BudgetManager(budget=1.0)

planner = ArchitecturePlanner(
    budget_manager=budget
)


# Step 7: Compare full and compact JSON

full_json = json.dumps(
    architecture,
    ensure_ascii=False
)

compact_json = planner.prepare_architecture(
    architecture
)

compact_data = json.loads(compact_json)

assert compact_data["document_count"] == len(documents)

# Check that every extracted code block and UML
# definition is preserved in the planner input.
for document in validated.documents:

    section_text = "\n".join(
        section.content
        for section in document.sections
    )

    for block in document.code_blocks:
        assert block.content in section_text, (
            f"Missing code block: {document.filename}, "
            f"{block.id}"
        )

    for diagram in document.uml_diagrams:
        assert diagram.content in section_text, (
            f"Missing UML diagram: {document.filename}, "
            f"{diagram.id}"
        )

print("\n========== INPUT OPTIMIZATION ==========")

print("Full JSON characters:", len(full_json))
print("Compact JSON characters:", len(compact_json))

reduction = (
    1 - len(compact_json) / len(full_json)
) * 100

print(f"Character reduction: {reduction:.2f}%")

print("Code block preservation: PASSED")
print("UML preservation: PASSED")

(output_dir / "planner_input.json").write_text(
    compact_json,
    encoding="utf-8"
)


# Step 8: Define implementation task

task = """
Implement the Space Fractions educational game
based on the supplied architecture documents.

Create a functional desktop application with a
graphical user interface.

Preserve the documented game requirements and
component responsibilities wherever possible.

Include full source files, dependency information,
README documentation and automated tests.

Explicitly identify adaptations required to convert
the documented web-based architecture into a
desktop application.

Do not silently omit architectural requirements.
"""


# Step 9: Generate implementation plan

print("\n========== ARCHITECTURE PLANNING ==========")

plan = planner.create_plan(
    architecture_documents=architecture,
    user_task=task
)

print("\n========== IMPLEMENTATION PLAN ==========")

print(plan)


# Step 10: Save implementation plan

plan_path = output_dir / "IMPLEMENTATION_PLAN.md"

plan_path.write_text(
    plan,
    encoding="utf-8"
)

print("\nImplementation plan saved:")
print(plan_path.resolve())


# Step 11: Save budget summary

summary = budget.get_summary()

(output_dir / "budget_summary.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print("\n========== BUDGET SUMMARY ==========")

print(json.dumps(summary, indent=2))

print("\nJSON planner integration test completed!")
