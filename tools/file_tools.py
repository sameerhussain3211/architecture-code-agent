
from pathlib import Path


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

        return [
            str(item.relative_to(self.workspace))
            for item in sorted(path.rglob("*"))
            if item.is_file()
        ]

    def read_file(self, file_path):

        path = self._get_safe_path(file_path)

        if not path.is_file():

            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        return path.read_text(encoding="utf-8")

    def write_file(self, file_path, content):

        path = self._get_safe_path(file_path)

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
