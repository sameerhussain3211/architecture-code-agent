from agent.progress_monitor import ProgressMonitor


def read_step(monitor, path):
    monitor.begin_step()
    monitor.record_result("read_file", {"file_path": path}, True)
    monitor.end_step()


def test_new_inspection_has_bounded_credit():
    m = ProgressMonitor(max_no_progress_steps=8)
    for i in range(2):
        read_step(m, str(i))
    assert m.steps_without_progress == 0
    for i in range(2, 10):
        read_step(m, str(i))
    assert m.should_stop()


def test_repeated_inspection_not_credited():
    m = ProgressMonitor()
    read_step(m, "a.py")
    read_step(m, "a.py")
    assert m.steps_without_progress == 1


def test_source_change_restores_credit():
    m = ProgressMonitor()
    read_step(m, "a.py")
    read_step(m, "b.py")
    m.begin_step()
    m.record_result("edit_file", {"file_path": "a.py"}, True, changed=True)
    m.end_step()
    read_step(m, "c.py")
    assert m.steps_without_progress == 0


def test_failed_read_not_credited():
    m = ProgressMonitor()
    m.begin_step()
    m.record_result("read_file", {"file_path": "missing"}, False)
    m.end_step()
    assert m.steps_without_progress == 1
