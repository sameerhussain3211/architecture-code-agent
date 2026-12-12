
import json
from copy import deepcopy
from pathlib import Path

from pydantic import ValidationError

from document_processor.schema import ArchitectureSchema


json_path = Path(
    "generated_projects/preprocessing_test/architecture.json"
)

architecture = json.loads(
    json_path.read_text(encoding="utf-8")
)

print("========== VALID ARCHITECTURE TEST ==========")

validated = ArchitectureSchema.model_validate(
    architecture
)

print("Architecture validation: PASSED")
print("Schema version:", validated.schema_version)
print("Documents:", validated.document_count)
print("Sections:", validated.summary.total_sections)
print("Code blocks:", validated.summary.total_code_blocks)
print("UML diagrams:", validated.summary.total_uml_diagrams)


def expect_rejection(name, data):

    print(f"\n========== {name} ==========")

    try:
        ArchitectureSchema.model_validate(data)

    except ValidationError:
        print("Invalid architecture correctly rejected: PASSED")

    else:
        raise AssertionError(
            "Invalid architecture was accepted"
        )


# Test 1: Incorrect document count
invalid = deepcopy(architecture)
invalid["document_count"] = 99

expect_rejection(
    "INVALID DOCUMENT COUNT TEST",
    invalid
)


# Test 2: Missing required field
invalid = deepcopy(architecture)
del invalid["documents"][0]["filename"]

expect_rejection(
    "MISSING FIELD TEST",
    invalid
)


# Test 3: Incorrect UML diagram count
invalid = deepcopy(architecture)
invalid["summary"]["total_uml_diagrams"] = 999

expect_rejection(
    "INVALID UML COUNT TEST",
    invalid
)


# Test 4: Incorrect data type
invalid = deepcopy(architecture)
invalid["document_count"] = "2"

expect_rejection(
    "INVALID DATA TYPE TEST",
    invalid
)


# Test 5: Incorrect metadata
invalid = deepcopy(architecture)
invalid["documents"][0]["metadata"]["characters"] = 0

expect_rejection(
    "INVALID METADATA TEST",
    invalid
)

print("\nAll schema validation tests passed!")