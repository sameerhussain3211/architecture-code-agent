import json
from tools.technology_detector import TechnologyDetector
from tools.dependency_manager import DependencyManager


def test_helpers_not_suites(tmp_path):
    for name in ("tests/helpers/test-app.js", "tests/fixtures/test_data.js", "tests/game.test.js", "tests/test_game.js"):
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
    assert TechnologyDetector(tmp_path).detect()["javascript"]["test_files"] == ["tests/game.test.js", "tests/test_game.js"]


def test_native_warning(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"better-sqlite3": "^11.0.0"}}))
    (tmp_path / "package-lock.json").write_text(json.dumps({"packages": {"node_modules/example": {"hasInstallScript": True}}}))
    manager = DependencyManager(tmp_path)
    warnings = manager.compatibility_warnings()
    assert any("better-sqlite3" in w for w in warnings)
    assert any("example" in w for w in warnings)
    assert manager.install()["status"] == "skipped_no_consent"
