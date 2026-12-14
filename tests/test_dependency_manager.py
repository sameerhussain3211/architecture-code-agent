import json
from tools.dependency_manager import DependencyManager

def test_no_manifest(tmp_path):
    assert DependencyManager(tmp_path, True).install()["status"] == "not_applicable"

def test_no_consent(tmp_path):
    (tmp_path / "package.json").write_text("{}")
    assert DependencyManager(tmp_path).install()["status"] == "skipped_no_consent"

def test_reject_git(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"foo": "git+https://example.com/foo"}}))
    assert DependencyManager(tmp_path, True).install()["status"] == "failed"

def test_reject_npmrc(tmp_path):
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / ".npmrc").touch()
    assert DependencyManager(tmp_path, True).install()["status"] == "failed"
