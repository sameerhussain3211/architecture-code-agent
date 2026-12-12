from pathlib import Path


class DocumentLoader:

    def load_document(self, file_path):
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Document not found: {file_path}"
            )

        if not path.is_file():
            raise ValueError("The provided path is not a file")

        if path.suffix.lower() not in [".md", ".txt"]:
            raise ValueError("Unsupported document format")

        content = path.read_text(encoding="utf-8")

        if not content.strip():
            raise ValueError(f"Document is empty: {file_path}")

        return {
            "filename": path.name,
            "content": content,
            "characters": len(content),
            "lines": len(content.splitlines())
        }

    def load_documents(self, file_paths):
        documents = []

        for file_path in file_paths:
            document = self.load_document(file_path)
            documents.append(document)

        return documents

    def combine_documents(self, documents):
        sections = []

        for document in documents:
            section = (
                f"\n--- DOCUMENT: {document['filename']} ---\n\n"
                f"{document['content']}\n"
                f"\n--- END DOCUMENT ---\n"
            )

            sections.append(section)

        return "\n".join(sections)