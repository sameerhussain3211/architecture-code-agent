from pathlib import Path
import re
import os


class FileTools:

    def __init__(self, workspace):
        self.workspace = Path(workspace).resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def _get_safe_path(self, file_path):
        path = (self.workspace / file_path).resolve()

        if not path.is_relative_to(self.workspace):
            raise PermissionError(
                "Access outside workspace is not allowed"
            )

        return path

    def _validate_content(self, content):
        if not isinstance(content, str):
            raise TypeError("File content must be a string.")

        if (
            "[Historical tool argument omitted:" in content
            or "... OUTPUT TRUNCATED ..." in content
            or re.search(
                r"\.\.\. \d+ characters omitted \.\.\.",
                content
            )
        ):
            raise ValueError(
                "Rejected compressed or truncated content. "
                "Provide complete source code instead of "
                "historical context markers. Read the "
                "existing file if necessary."
            )

    def list_files(self, directory="."):
        path = self._get_safe_path(directory)

        if not path.exists():
            raise FileNotFoundError(
                f"Directory not found: {directory}"
            )

        if not path.is_dir():
            raise NotADirectoryError(
                f"Not a directory: {directory}"
            )

        excluded = {"node_modules", ".git", "__pycache__", ".pytest_cache",
                    ".venv", "venv", "coverage", ".next", ".cache", "dist", "build"}
        if excluded.intersection(path.relative_to(self.workspace).parts):
            return []
        files = []
        for root, directories, names in os.walk(path, followlinks=False):
            base = Path(root)
            directories[:] = sorted(name for name in directories
                if name not in excluded and not (base / name).is_symlink())
            for name in names:
                item = base / name
                if not item.is_symlink() and item.is_file():
                    files.append(item.relative_to(self.workspace).as_posix())
        return sorted(files)

    def read_file(self, file_path):
        path = self._get_safe_path(file_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        return path.read_text(encoding="utf-8")

    def write_file(self, file_path, content):
        path = self._get_safe_path(file_path)

        # Validate before creating or overwriting files.
        self._validate_content(content)

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        path.write_text(
            content,
            encoding="utf-8"
        )

    def edit_file(
        self,
        file_path,
        old_text,
        new_text
    ):
        path = self._get_safe_path(file_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        if not isinstance(old_text, str):
            raise TypeError(
                "old_text must be a string"
            )

        if not isinstance(new_text, str):
            raise TypeError(
                "new_text must be a string"
            )

        if not old_text:
            raise ValueError(
                "old_text cannot be empty"
            )

        self._validate_content(new_text)

        content = path.read_text(
            encoding="utf-8"
        )

        occurrences = content.count(old_text)

        if occurrences == 0:
            raise ValueError(
                "The specified old_text was not found. "
                "Read the file and provide an exact match."
            )

        if occurrences > 1:
            raise ValueError(
                f"old_text matches {occurrences} locations. "
                "Provide a larger, unique code block."
            )

        if old_text == new_text:
            return {
                "success": True,
                "changed": False,
                "file_path": file_path,
                "message": "No changes were necessary."
            }

        updated_content = content.replace(
            old_text,
            new_text,
            1
        )

        path.write_text(
            updated_content,
            encoding="utf-8"
        )

        return {
            "success": True,
            "changed": True,
            "file_path": file_path,
            "replacements": 1,
            "characters_before": len(content),
            "characters_after": len(updated_content),
            "message": "File edited successfully."
        }
