from pathlib import Path
from unittest.mock import patch, Mock
from tools.dependency_manager import DependencyManager
from tools.technology_detector import TechnologyDetector
from tools.javascript_backend import JavaScriptBackend
from agent.verifier import ProjectVerifier


def test_distinct_npm_configs(tmp_path):
    (tmp_path / "package.json").write_text("{}")
    def run(args, **kwargs):
        user = Path(next(a.split("=", 1)[1] for a in args if a.startswith("--userconfig=")))
        global_ = Path(next(a.split("=", 1)[1] for a in args if a.startswith("--globalconfig=")))
        assert user != global_
        assert user.read_text() == global_.read_text() == ""
        assert "--ignore-scripts" in args
        assert kwargs["shell"] is False
        return Mock(returncode=0)
    with patch("tools.dependency_manager.RuntimeManager") as runtime, patch("tools.dependency_manager.subprocess.run", side_effect=run):
        runtime.return_value.get_node_executable.return_value = Path("/runtime/node")
        runtime.return_value.get_npm_cli_script.return_value = Path("/runtime/npm-cli.js")
        assert DependencyManager(tmp_path, True).install()["status"] == "installed"


def test_unsupported_detection(tmp_path):
    for name in ("main.ts", "main.test.ts", "view.jsx", "main.js"):
        (tmp_path / name).touch()
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "dependency.ts").touch()
    result = TechnologyDetector(tmp_path).detect()
    assert result["unsupported_source_files"] == ["main.test.ts", "main.ts", "view.jsx"]
    assert result["javascript"]["source_files"] == ["main.js"]


def test_backend_rejects_partial_verification(tmp_path):
    (tmp_path / "main.js").write_text("const x = 1;")
    (tmp_path / "main.test.ts").touch()
    backend = JavaScriptBackend(tmp_path)
    with patch.object(backend.runtime, "is_node_available", return_value=True), patch.object(backend, "_execute", return_value={"success": True}):
        assert not backend.check_syntax()["success"]
        assert not backend.run_tests()["success"]


def test_verifier_rejects_partial_success(tmp_path):
    for name, content in {"main.js": "const x = 1;", "main.test.js": "// test", "extra.ts": "const x: number = 1;", "README.md": "Example", "package.json": "{}"}.items():
        (tmp_path / name).write_text(content)
    verifier = ProjectVerifier(tmp_path)
    with patch.object(verifier.commands, "check_syntax", return_value={"success": True}), patch.object(verifier.commands, "run_tests", return_value={"success": True, "stdout": "passed", "stderr": ""}):
        result = verifier.verify()
    assert not result["success"]
    assert not result["checks"]["syntax_check_passed"]
    assert not result["checks"]["automated_tests_passed"]
    assert result["unsupported_source_files"] == ["extra.ts"]
