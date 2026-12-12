
import sys

from pathlib import Path


class RuntimeManager:
    """
    Locate the Python runtime used to execute
    generated Python projects.
    """

    def __init__(self):

        self.platform = sys.platform

        self.is_windows = (
            self.platform == "win32"
        )

        self.is_linux = (
            self.platform.startswith("linux")
        )

        self.is_frozen = bool(
            getattr(sys, "frozen", False)
        )

    def get_application_directory(self):

        if self.is_frozen:

            return Path(
                sys.executable
            ).resolve().parent

        return Path(
            __file__
        ).resolve().parent.parent

    def get_bundled_runtime_directory(self):

        return (
            self.get_application_directory()
            / "runtime"
        )

    def get_python_executable(self):

        # Development environment:
        # use the currently active Python interpreter.

        if not self.is_frozen:

            executable = Path(
                sys.executable
            ).absolute()

        # Packaged Windows application:
        # use the bundled standalone Python runtime.

        elif self.is_windows:

            executable = (
                self.get_bundled_runtime_directory()
                / "python.exe"
            )

        else:

            raise RuntimeError(
                "Bundled runtime execution is not "
                "configured for this platform."
            )

        if not executable.is_file():

            raise FileNotFoundError(
                f"Python runtime not found: "
                f"{executable}"
            )

        return executable

    def get_runtime_information(self):

        information = {
            "platform": self.platform,
            "is_windows": self.is_windows,
            "is_linux": self.is_linux,
            "is_frozen": self.is_frozen,
            "application_directory": str(
                self.get_application_directory()
            ),
            "bundled_runtime_directory": str(
                self.get_bundled_runtime_directory()
            ),
            "python_executable": None,
            "runtime_available": False,
            "error": None
        }

        try:

            executable = self.get_python_executable()

            information["python_executable"] = str(
                executable
            )

            information["runtime_available"] = True

        except (
            FileNotFoundError,
            RuntimeError
        ) as error:

            information["error"] = str(error)

        return information
