import sys
import shutil

from pathlib import Path


class RuntimeManager:
    """
    Locate available execution runtimes for
    generated software projects.

    Supported runtimes:
    - Python
    - Node.js
    - npm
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

    # ==========================================
    # APPLICATION DIRECTORIES
    # ==========================================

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

    # ==========================================
    # PYTHON RUNTIME
    # ==========================================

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

    # ==========================================
    # NODE.JS RUNTIME
    # ==========================================

    def get_node_executable(self):

        if self.is_windows and self.is_frozen:
            bundled = self.get_bundled_runtime_directory() / "node" / "node.exe"
            if bundled.is_file():
                return bundled.resolve()

        executable_name = (
            "node.exe"
            if self.is_windows
            else "node"
        )

        executable = shutil.which(
            executable_name
        )

        if executable is None:

            raise FileNotFoundError(
                "Node.js runtime not found. "
                "Install Node.js and ensure it "
                "is available on PATH."
            )

        executable = Path(
            executable
        ).resolve()

        if not executable.is_file():

            raise FileNotFoundError(
                f"Node.js executable not found: "
                f"{executable}"
            )

        return executable

    def get_node_runtime_directory(self):

        executable = self.get_node_executable()

        # Linux installations normally use:
        # <runtime_directory>/bin/node
        #
        # Examples:
        # /usr/bin/node
        # ~/.nvm/versions/node/v22.15.0/bin/node

        if self.is_linux:

            if executable.parent.name == "bin":

                return executable.parent.parent

        # Windows installations normally contain
        # node.exe directly in the installation folder.

        return executable.parent

    # ==========================================
    # NPM RUNTIME
    # ==========================================

    def get_npm_executable(self):

        executable_name = (
            "npm.cmd"
            if self.is_windows
            else "npm"
        )

        node = self.get_node_executable()

        # Prefer npm associated with the detected
        # Node.js installation.

        candidate = (
            node.parent / executable_name
        )

        if candidate.is_file():

            return candidate.absolute()

        # Fall back to PATH discovery.

        executable = shutil.which(
            executable_name
        )

        if executable is None:

            raise FileNotFoundError(
                "npm executable not found. "
                "Ensure npm is installed and "
                "available on PATH."
            )

        executable = Path(
            executable
        ).absolute()

        if not executable.is_file():

            raise FileNotFoundError(
                f"npm executable not found: "
                f"{executable}"
            )

        return executable

    def get_npm_cli_script(self):

        node = self.get_node_executable()

        runtime_directory = (
            self.get_node_runtime_directory()
        )

        # Locate npm-cli.js so npm can be invoked
        # through Node.js without a shell wrapper.

        candidates = [

            # NVM and standard Linux installations.

            runtime_directory
            / "lib"
            / "node_modules"
            / "npm"
            / "bin"
            / "npm-cli.js",

            # Standard Windows installations.

            node.parent
            / "node_modules"
            / "npm"
            / "bin"
            / "npm-cli.js",

            # Distribution-managed Linux installations.

            runtime_directory
            / "share"
            / "nodejs"
            / "npm"
            / "bin"
            / "npm-cli.js"
        ]

        for candidate in candidates:

            if candidate.is_file():

                return candidate.resolve()

        # On Linux, npm may be a symbolic link
        # pointing directly to npm-cli.js.

        if self.is_linux:

            try:

                executable = (
                    self.get_npm_executable()
                    .resolve()
                )

                if (
                    executable.is_file()
                    and executable.name == "npm-cli.js"
                ):

                    return executable

            except FileNotFoundError:

                pass

        raise FileNotFoundError(
            "Unable to locate npm-cli.js "
            "for the detected Node.js installation."
        )

    # ==========================================
    # RUNTIME AVAILABILITY
    # ==========================================

    def is_node_available(self):

        try:

            self.get_node_executable()

            return True

        except (
            FileNotFoundError,
            RuntimeError
        ):

            return False

    def is_npm_available(self):

        try:

            self.get_npm_cli_script()

            return True

        except (
            FileNotFoundError,
            RuntimeError
        ):

            return False

    # ==========================================
    # RUNTIME INFORMATION
    # ==========================================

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

            # Existing Python runtime fields.

            "python_executable": None,
            "runtime_available": False,
            "error": None,

            # JavaScript runtime fields.

            "node_executable": None,
            "node_runtime_directory": None,
            "node_available": False,
            "node_error": None,

            # npm runtime fields.

            "npm_executable": None,
            "npm_cli_script": None,
            "npm_available": False,
            "npm_error": None
        }

        # Detect Python.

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

        # Detect Node.js.

        try:

            executable = self.get_node_executable()

            information["node_executable"] = str(
                executable
            )

            information["node_runtime_directory"] = str(
                self.get_node_runtime_directory()
            )

            information["node_available"] = True

        except (
            FileNotFoundError,
            RuntimeError
        ) as error:

            information["node_error"] = str(error)

        # Detect npm.

        try:

            executable = self.get_npm_executable()

            information["npm_executable"] = str(
                executable
            )

            information["npm_cli_script"] = str(
                self.get_npm_cli_script()
            )

            information["npm_available"] = True

        except (
            FileNotFoundError,
            RuntimeError
        ) as error:

            information["npm_error"] = str(error)

        return information
