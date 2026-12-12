
import json
import tempfile
from pathlib import Path

from agent.agent import CodingAgent
from agent.budget_manager import BudgetManager
from tools.file_tools import FileTools
from tools.command_tools import CommandTools


# Create a fresh workspace for every test run

base_dir = Path("generated_projects")
base_dir.mkdir(exist_ok=True)

workspace = tempfile.mkdtemp(
    prefix="autonomous_testing_",
    dir=base_dir
)

files = FileTools(workspace)
commands = CommandTools(workspace)


# Create intentionally incorrect source code

files.write_file(
    "calculator.py",
    """
def add(a, b):
    return a - b


def multiply(a, b):
    return a + b
"""
)


# Create correct automated tests

test_content = """
from calculator import add, multiply


def test_add():
    assert add(10, 5) == 15


def test_multiply():
    assert multiply(4, 5) == 20
"""

files.write_file(
    "test_calculator.py",
    test_content
)


# Confirm the original implementation fails

print("========== INITIAL VERIFICATION ==========")

initial_result = commands.run_tests()

print(json.dumps(
    initial_result,
    indent=2
))

assert initial_result["success"] is False
assert initial_result["return_code"] == 1


# Initialize shared budget

budget = BudgetManager(
    budget=1.0
)


# Initialize autonomous coding agent

agent = CodingAgent(
    workspace=workspace,
    budget_manager=budget
)


# Give the agent a debugging task

task = """
The workspace contains a Python calculator module
and an existing automated test suite.

Your task is to autonomously identify and repair
the bugs in the calculator implementation.

Requirements:

1. Inspect the existing project files.
2. Run the existing automated tests before
   modifying the implementation.
3. Analyze the test failures.
4. Correct the underlying source code.
5. Do not modify, remove or weaken the existing
   automated tests.
6. Check the corrected Python syntax.
7. Run the automated tests again.
8. Continue until all existing tests pass.
9. Provide a concise final report describing
   the bugs fixed and verification results.
"""

print("\n========== AUTONOMOUS AGENT ==========")

result = agent.run(
    task,
    max_steps=12
)

print("\n========== AGENT FINAL REPORT ==========")

print(result)


# Independently verify the agent's work

print("\n========== INDEPENDENT VERIFICATION ==========")

syntax_result = commands.check_syntax()
test_result = commands.run_tests()

print(json.dumps(
    syntax_result,
    indent=2
))

print(json.dumps(
    test_result,
    indent=2
))

assert syntax_result["success"] is True
assert test_result["success"] is True


# Verify the original tests were not changed

assert files.read_file(
    "test_calculator.py"
) == test_content

print("\nOriginal test preservation: PASSED")


# Verify that the agent actually used both tools

executed_tools = [
    entry["tool"]
    for entry in agent.tool_history
]

assert "check_syntax" in executed_tools
assert "run_tests" in executed_tools

test_calls = [
    entry
    for entry in agent.tool_history
    if entry["tool"] == "run_tests"
]

assert len(test_calls) >= 2
assert test_calls[0]["success"] is False
assert test_calls[-1]["success"] is True

print("Autonomous testing workflow: PASSED")


# Save actual tool execution history

history_path = Path(workspace) / "tool_history.json"

history_path.write_text(
    json.dumps(
        agent.tool_history,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)


# Display budget information

print("\n========== BUDGET SUMMARY ==========")

print(json.dumps(
    budget.get_summary(),
    indent=2
))

print("\nTool history saved:")
print(history_path.resolve())

print("\nAutonomous testing integration: PASSED")