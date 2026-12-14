from tools.file_tools import FileTools
from agent.progress_monitor import ProgressMonitor


def test_filtered_listing(tmp_path):
    for name in ("src/main.js", "node_modules/pkg/index.js", "src/__pycache__/x.pyc", ".git/config", "package.json"):
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("example")
    tools = FileTools(tmp_path)
    assert tools.list_files() == ["package.json", "src/main.js"]
    assert tools.list_files("node_modules") == []
    assert tools.list_files("src") == ["src/main.js"]


def test_configurable_bounded_inspection():
    m = ProgressMonitor(inspection_allowance=6)
    for i in range(14):
        m.begin_step()
        m.record_result("read_file", {"file_path": str(i)}, True)
        m.end_step()
        assert m.should_stop() == (i == 13)
