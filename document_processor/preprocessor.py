
import re
import json
from pathlib import Path


class ArchitecturePreprocessor:

    def extract_sections(self, content):

        sections = []
        current_section = {
            "heading": "Introduction",
            "level": 0,
            "content": []
        }

        inside_code_block = False

        for line in content.splitlines():

            # Ignore Markdown headings inside code blocks
            if line.strip().startswith("```"):
                inside_code_block = not inside_code_block

            heading_match = None

            if not inside_code_block:
                heading_match = re.match(
                    r"^(#{1,6})\s+(.+)$",
                    line
                )

            if heading_match:

                if current_section["content"] or current_section["level"] > 0:
                    sections.append({
                        "heading": current_section["heading"],
                        "level": current_section["level"],
                        "content": "\n".join(
                            current_section["content"]
                        ).strip()
                    })

                current_section = {
                    "heading": heading_match.group(2).strip(),
                    "level": len(heading_match.group(1)),
                    "content": []
                }

            else:
                current_section["content"].append(line)

        if current_section["content"] or current_section["level"] > 0:
            sections.append({
                "heading": current_section["heading"],
                "level": current_section["level"],
                "content": "\n".join(
                    current_section["content"]
                ).strip()
            })

        return sections

    def extract_code_blocks(self, content):

        pattern = r"```([^\n`]*)\n(.*?)```"

        matches = re.findall(
            pattern,
            content,
            re.DOTALL
        )

        code_blocks = []

        for index, (language, code) in enumerate(
            matches, start=1
        ):

            code_blocks.append({
                "id": f"code_{index}",
                "language": language.strip() or "text",
                "content": code.strip()
            })

        return code_blocks

    def extract_uml_diagrams(self, content):

        pattern = r"@startuml\b.*?@enduml\b"

        matches = re.findall(
            pattern,
            content,
            re.DOTALL | re.IGNORECASE
        )

        diagrams = []

        for index, diagram in enumerate(
            matches, start=1
        ):

            diagrams.append({
                "id": f"uml_{index}",
                "format": "plantuml",
                "content": diagram.strip()
            })

        return diagrams

    def process_document(self, document):

        content = document["content"]

        return {
            "filename": document["filename"],
            "metadata": {
                "characters": len(content),
                "lines": len(content.splitlines())
            },
            "sections": self.extract_sections(content),
            "code_blocks": self.extract_code_blocks(content),
            "uml_diagrams": self.extract_uml_diagrams(content),

            # Preserve the complete original document
            "raw_content": content
        }

    def process_documents(self, documents):

        processed_documents = [
            self.process_document(document)
            for document in documents
        ]

        return {
            "schema_version": "1.0",
            "document_count": len(processed_documents),
            "documents": processed_documents,
            "summary": {
                "total_sections": sum(
                    len(doc["sections"])
                    for doc in processed_documents
                ),
                "total_code_blocks": sum(
                    len(doc["code_blocks"])
                    for doc in processed_documents
                ),
                "total_uml_diagrams": sum(
                    len(doc["uml_diagrams"])
                    for doc in processed_documents
                )
            }
        }

    def save_json(self, architecture, output_path):

        path = Path(output_path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        path.write_text(
            json.dumps(
                architecture,
                indent=2,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        return str(path.resolve())