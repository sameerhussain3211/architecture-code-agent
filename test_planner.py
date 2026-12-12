
from pathlib import Path

from document_processor.loader import DocumentLoader
from agent.planner import ArchitecturePlanner


loader = DocumentLoader()

file_paths = [
    "input_documents/Architecture_Documentation.md",
    "input_documents/Architecture_View.md"
]

documents = loader.load_documents(file_paths)
combined = loader.combine_documents(documents)

planner = ArchitecturePlanner()

task = """
Implement the Space Fractions educational game
based on the supplied architecture documents.

Create a functional desktop application with a
graphical user interface.

Preserve the documented game requirements and
component responsibilities wherever possible.

Include source files, dependency information,
README documentation and automated tests.

Explicitly identify any adaptations required
to convert the documented web-based architecture
into a desktop application.
"""

print("Analyzing architecture documents...")
print("Generating implementation plan...\n")

plan = planner.create_plan(combined, task)

print("\n========== IMPLEMENTATION PLAN ==========\n")
print(plan)

# Save the implementation plan
output_dir = Path("generated_projects/planning_test")
output_dir.mkdir(parents=True, exist_ok=True)

plan_path = output_dir / "IMPLEMENTATION_PLAN.md"

plan_path.write_text(plan, encoding="utf-8")

print("\nImplementation plan saved to:")
print(plan_path)
