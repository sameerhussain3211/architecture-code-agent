
from document_processor.loader import DocumentLoader

loader = DocumentLoader()

file_paths = [
    "input_documents/Architecture_Documentation.md",
    "input_documents/Architecture_View.md"
]

documents = loader.load_documents(file_paths)

print("Documents loaded successfully!\n")

for document in documents:
    print("Filename:", document["filename"])
    print("Characters:", document["characters"])
    print("Lines:", document["lines"])
    print("-" * 40)

combined = loader.combine_documents(documents)

print("\nTotal combined characters:", len(combined))

print("\nDocument preview:")
print(combined[:1000])