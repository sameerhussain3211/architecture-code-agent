import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from tools.runtime_manager import RuntimeManager


class DependencyManager:
    def __init__(self, workspace, allowed=False):
        self.workspace = Path(workspace).resolve()
        self.allowed = allowed is True
        self.last_digest = None

    def compatibility_warnings(self):
        """Report potential blockers without executing package code."""
        warnings = []
        manifest = self.workspace / "package.json"
        lock = self.workspace / "package-lock.json"
        known = {"better-sqlite3", "sqlite3", "bcrypt", "canvas", "sharp", "node-sass"}
        package = json.loads(manifest.read_text(encoding="utf-8"))
        for field in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
            for name in package.get(field, {}):
                if name in known:
                    warnings.append(f"{name}: may require native binaries; installation scripts are disabled.")
        if lock.is_file():
            data = json.loads(lock.read_text(encoding="utf-8"))
            for name, entry in data.get("packages", {}).items():
                if name and entry.get("hasInstallScript"):
                    warnings.append(f"{name}: declares an installation script that was not executed.")
        return sorted(set(warnings))

    def install(self):
        manifest = self.workspace / "package.json"
        lock = self.workspace / "package-lock.json"
        if not manifest.exists():
            return {"status": "not_applicable"}
        if not self.allowed:
            return {"status": "skipped_no_consent"}
        try:
            for path in (manifest, lock, self.workspace / "node_modules"):
                if path.is_symlink():
                    raise ValueError("Symlinked dependency paths are unsupported")
            for name in (".npmrc", "npm-shrinkwrap.json"):
                if (self.workspace / name).exists():
                    raise ValueError(f"Unsupported npm configuration: {name}")
            package = json.loads(manifest.read_text(encoding="utf-8"))
            if any(k in package for k in ("workspaces", "overrides")):
                raise ValueError("Workspaces and overrides are unsupported")
            for field in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
                for name, version in package.get(field, {}).items():
                    if not re.fullmatch(r"(?:@[a-z0-9._-]+/)?[a-z0-9._-]+", name) or not isinstance(version, str) or not re.fullmatch(r"[0-9vV.*xX^~<>=| +\-]+", version):
                        raise ValueError(f"Unsupported dependency specification: {name}")
            if lock.exists():
                data = json.loads(lock.read_text(encoding="utf-8"))
                if data.get("lockfileVersion") not in (2, 3):
                    raise ValueError("Unsupported lockfile version")
                for name, entry in data.get("packages", {}).items():
                    if name and (entry.get("link") or not entry.get("resolved", "").startswith("https://registry.npmjs.org/")):
                        raise ValueError("Only registry lockfile entries are supported")
                    if name and (not name.startswith("node_modules/") or ".." in Path(name).parts or "\\" in name):
                        raise ValueError("Unsupported lockfile path")
            def digest():
                return hashlib.sha256(manifest.read_bytes() + (lock.read_bytes() if lock.exists() else b"")).hexdigest()
            if self.last_digest == digest() and (self.workspace / "node_modules").is_dir():
                return {"status": "unchanged", "compatibility_warnings": self.compatibility_warnings()}
            runtime = RuntimeManager()
            node = runtime.get_node_executable()
            npm = runtime.get_npm_cli_script()
            with tempfile.TemporaryDirectory() as temp:
                env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR", "SYSTEMDRIVE") if k in os.environ}
                env.update(PATH=str(node.parent), HOME=temp, USERPROFILE=temp, TMP=temp, TEMP=temp, TMPDIR=temp, APPDATA=temp, LOCALAPPDATA=temp)
                user_config = Path(temp) / "user.npmrc"
                global_config = Path(temp) / "global.npmrc"
                user_config.touch()
                global_config.touch()
                args = [str(node), str(npm), "ci" if lock.exists() else "install", "--ignore-scripts", "--no-audit", "--no-fund", "--include=dev", "--registry=https://registry.npmjs.org/", f"--userconfig={user_config}", f"--globalconfig={global_config}", f"--cache={Path(temp)/'cache'}"]
                with tempfile.TemporaryFile() as output:
                    result = subprocess.run(args, cwd=self.workspace, env=env, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT, timeout=300, shell=False)
                    output.seek(max(0, output.tell()-12000))
                    log = output.read().decode("utf-8", errors="replace")
                if result.returncode:
                    return {"status": "failed", "output": log, "return_code": result.returncode}
            self.last_digest = digest()
            return {"status": "installed", "output": log, "compatibility_warnings": self.compatibility_warnings()}
        except (OSError, ValueError, TypeError, AttributeError, RuntimeError, subprocess.TimeoutExpired) as error:
            return {"status": "failed", "output": str(error)}
