
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator
)


class StrictModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )


class DocumentMetadata(StrictModel):

    characters: int = Field(ge=0)
    lines: int = Field(ge=0)


class ArchitectureSection(StrictModel):

    heading: str = Field(min_length=1)
    level: int = Field(ge=0, le=6)
    content: str


class CodeBlock(StrictModel):

    id: str = Field(min_length=1)
    language: str = Field(min_length=1)
    content: str


class UMLDiagram(StrictModel):

    id: str = Field(min_length=1)
    format: Literal["plantuml"]
    content: str = Field(min_length=1)


class ProcessedDocument(StrictModel):

    filename: str = Field(min_length=1)
    metadata: DocumentMetadata
    sections: list[ArchitectureSection]
    code_blocks: list[CodeBlock]
    uml_diagrams: list[UMLDiagram]
    raw_content: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_metadata(self):

        if self.metadata.characters != len(
            self.raw_content
        ):
            raise ValueError(
                "Document character count does not match"
            )

        if self.metadata.lines != len(
            self.raw_content.splitlines()
        ):
            raise ValueError(
                "Document line count does not match"
            )

        return self


class ArchitectureSummary(StrictModel):

    total_sections: int = Field(ge=0)
    total_code_blocks: int = Field(ge=0)
    total_uml_diagrams: int = Field(ge=0)


class ArchitectureSchema(StrictModel):

    schema_version: Literal["1.0"]

    document_count: int = Field(ge=1)

    documents: list[ProcessedDocument] = Field(
        min_length=1
    )

    summary: ArchitectureSummary

    @model_validator(mode="after")
    def validate_counts(self):

        if self.document_count != len(self.documents):
            raise ValueError(
                "Document count does not match"
            )

        total_sections = sum(
            len(doc.sections)
            for doc in self.documents
        )

        total_code_blocks = sum(
            len(doc.code_blocks)
            for doc in self.documents
        )

        total_uml_diagrams = sum(
            len(doc.uml_diagrams)
            for doc in self.documents
        )

        if self.summary.total_sections != total_sections:
            raise ValueError(
                "Section count does not match"
            )

        if self.summary.total_code_blocks != total_code_blocks:
            raise ValueError(
                "Code block count does not match"
            )

        if self.summary.total_uml_diagrams != total_uml_diagrams:
            raise ValueError(
                "UML diagram count does not match"
            )

        return self