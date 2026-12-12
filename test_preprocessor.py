import json
from document_processor.loader import DocumentLoader
from document_processor.preprocessor import (
    ArchitecturePreprocessor
)

loader = DocumentLoader()

documents = loader.load_documents([
    "input_documents/Architecture_Documentation.md",
    "input_documents/Architecture_View.md"
])

preprocessor = ArchitecturePreprocessor()

architecture = preprocessor.process_documents(
    documents
)

output_path = preprocessor.save_json(
    architecture,
    "generated_projects/preprocessing_test/architecture.json"
)

print("\n========== PREPROCESSING SUMMARY ==========")
print("Documents:", architecture["document_count"])

print(json.dumps(
    architecture["summary"],
    indent=2
))

for document in architecture["documents"]:

    print("\nDocument:", document["filename"])
    print("Sections:", len(document["sections"]))
    print("Code blocks:", len(document["code_blocks"]))
    print("UML diagrams:", len(document["uml_diagrams"]))

    print("\nExtracted headings:")

    for section in document["sections"]:
        print(
            "  " * section["level"]
            + "- "
            + section["heading"]
        )

    # Verify original content was preserved
    original = next(
        doc for doc in documents
        if doc["filename"] == document["filename"]
    )

    assert document["raw_content"] == original["content"]

    print("\nOriginal document preservation: PASSED")

print("\nJSON saved successfully:")
print(output_path)