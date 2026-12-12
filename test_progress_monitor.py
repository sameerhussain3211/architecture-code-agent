
from agent.progress_monitor import ProgressMonitor


def main():

    monitor = ProgressMonitor(
        max_repeated_calls=3,
        warning_steps=4,
        max_no_progress_steps=8
    )

    checks = {}

    arguments = {"file_path": "main.py"}

    # Test repeated tool calls
    allowed_results = []

    for _ in range(4):
        allowed, warning = monitor.check_call(
            "read_file",
            arguments
        )
        allowed_results.append(allowed)

    checks["First three calls allowed"] = (
        allowed_results[:3] == [True, True, True]
    )

    checks["Fourth identical call blocked"] = (
        allowed_results[3] is False
    )

    checks["Blocked call recorded"] = (
        monitor.blocked_calls == 1
    )

    # Test inspected file tracking
    monitor.record_result(
        "read_file",
        arguments,
        success=True
    )

    checks["Inspected file tracked"] = (
        "main.py" in monitor.inspected_files
    )

    # Test warning threshold
    for _ in range(4):
        monitor.begin_step()
        monitor.end_step()

    checks["No-progress warning activated"] = (
        monitor.should_warn()
    )

    checks["Premature termination avoided"] = (
        not monitor.should_stop()
    )

    checks["Warning contains inspected file"] = (
        "main.py" in monitor.get_warning()
    )

    # Test unsuccessful write
    monitor.begin_step()

    monitor.record_result(
        "write_file",
        arguments,
        success=False
    )

    monitor.end_step()

    checks["Failed write is not progress"] = (
        monitor.steps_without_progress == 5
    )

    # Test identical write
    monitor.begin_step()

    monitor.record_result(
        "write_file",
        arguments,
        success=True,
        changed=False
    )

    monitor.end_step()

    checks["Identical write is not progress"] = (
        monitor.steps_without_progress == 6
    )

    # Test actual source modification
    monitor.begin_step()

    monitor.record_result(
        "write_file",
        arguments,
        success=True,
        changed=True
    )

    monitor.end_step()

    checks["Actual modification resets inactivity"] = (
        monitor.steps_without_progress == 0
    )

    checks["Modified file tracked"] = (
        "main.py" in monitor.modified_files
    )

    allowed, warning = monitor.check_call(
        "read_file",
        arguments
    )

    checks["Rereading allowed after modification"] = (
        allowed is True
    )

    # Test stopping threshold
    for _ in range(8):
        monitor.begin_step()
        monitor.end_step()

    checks["Prolonged inactivity detected"] = (
        monitor.should_stop()
    )

    # Test reset between tasks
    monitor.reset()

    checks["Monitor reset successfully"] = (
        monitor.total_calls == 0
        and monitor.blocked_calls == 0
        and monitor.steps_without_progress == 0
        and not monitor.inspected_files
        and not monitor.modified_files
        and not monitor.call_counts
    )

    print("=" * 60)
    print("PROGRESS MONITOR TEST")
    print("=" * 60)

    for name, success in checks.items():
        status = "PASSED" if success else "FAILED"
        print(f"{name}: {status}")

    passed = sum(checks.values())

    print("\n========== FINAL SUMMARY ==========")
    print(f"Passed: {passed}/{len(checks)}")
    print(f"Failed: {len(checks) - passed}")
    print("Actual API cost: $0.00")

    assert all(checks.values())

    print("\nALL PROGRESS MONITOR TESTS PASSED.")


if __name__ == "__main__":
    main()
