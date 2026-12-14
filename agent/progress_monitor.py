import json

from collections import Counter


class ProgressMonitor:

    def __init__(
        self,
        max_repeated_calls=3,
        warning_steps=4,
        max_no_progress_steps=8,
        inspection_allowance=2
    ):

        self.max_repeated_calls = max_repeated_calls
        self.warning_steps = warning_steps
        self.max_no_progress_steps = max_no_progress_steps

        self.inspection_allowance = inspection_allowance
        self.reset()

    def reset(self):

        self.call_counts = Counter()
        self.inspected_files = set()
        self.modified_files = set()

        self.steps_without_progress = 0
        self.blocked_calls = 0
        self.total_calls = 0

        self.step_has_progress = False
        self.inspection_credit = self.inspection_allowance
        self.step_has_new_inspection = False

    def begin_step(self):

        self.step_has_progress = False
        self.step_has_new_inspection = False

    def create_signature(self, tool_name, arguments):

        return json.dumps(
            {
                "tool": tool_name,
                "arguments": arguments
            },
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":")
        )

    def check_call(self, tool_name, arguments):

        self.total_calls += 1

        signature = self.create_signature(
            tool_name,
            arguments
        )

        self.call_counts[signature] += 1

        if (
            self.call_counts[signature]
            > self.max_repeated_calls
        ):

            self.blocked_calls += 1

            return (
                False,
                f"Repeated tool call blocked: {tool_name}. "
                "This exact operation has already been "
                "attempted several times without sufficient "
                "progress. Use the available information "
                "to implement a focused change, verify "
                "the project, or report the blocker."
            )

        return True, None

    def record_result(
        self,
        tool_name,
        arguments,
        success,
        changed=False
    ):

        if not success:
            return

        if tool_name == "read_file":

            file_path = arguments.get("file_path")

            if file_path:
                if file_path not in self.inspected_files:
                    self.step_has_new_inspection = True
                self.inspected_files.add(file_path)

        elif tool_name in ("write_file", "edit_file") and changed:

            file_path = arguments.get("file_path")

            if file_path:
                self.modified_files.add(file_path)

            self.step_has_progress = True

            # A genuine source change can make previous
            # reads and test executions relevant again.

            self.call_counts.clear()

    def end_step(self):

        if self.step_has_progress:
            self.steps_without_progress = 0
            self.inspection_credit = self.inspection_allowance

        elif self.step_has_new_inspection and self.inspection_credit > 0:
            self.inspection_credit -= 1
        else:
            self.steps_without_progress += 1

    def should_warn(self):

        return (
            self.steps_without_progress
            >= self.warning_steps
        )

    def should_stop(self):

        return (
            self.steps_without_progress
            >= self.max_no_progress_steps
        )

    def get_warning(self):

        inspected = ", ".join(
            sorted(self.inspected_files)
        ) or "None"

        modified = ", ".join(
            sorted(self.modified_files)
        ) or "None"

        return (
            "PROGRESS MONITOR WARNING:\n"
            f"Unproductive steps (after bounded inspection allowance): "
            f"{self.steps_without_progress}\n"
            f"Previously inspected files: {inspected}\n"
            f"Modified files: {modified}\n\n"
            "Avoid another broad inspection cycle. "
            "Use the information already available "
            "to implement the next focused change. "
            "If implementation is complete, verify it "
            "and provide your final report. "
            "If necessary information is unavailable, "
            "read only the specific relevant file."
        )

    def get_summary(self):

        return {
            "total_tool_calls": self.total_calls,
            "blocked_repeated_calls": self.blocked_calls,
            "inspected_files": sorted(
                self.inspected_files
            ),
            "modified_files": sorted(
                self.modified_files
            ),
            "steps_without_progress":
                self.steps_without_progress
        }
