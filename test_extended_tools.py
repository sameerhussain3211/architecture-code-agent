
import json

from tools.file_tools import FileTools
from tools.command_tools import CommandTools


workspace = "generated_projects/extended_tools_test"

files = FileTools(workspace)
commands = CommandTools(workspace)


def display_result(result):

    print(json.dumps(result, indent=2))


# Create a sample Python module

files.write_file(
    "calculator.py",
    """
def add(a, b):
    return a + b


def subtract(a, b):
    return a - b
"""
)


# Create automated tests

files.write_file(
    "test_calculator.py",
    """
from calculator import add, subtract


def test_add():
    assert add(10, 5) == 15


def test_subtract():
    assert subtract(10, 5) == 5
"""
)


# Test 1: Valid Python syntax

print("\n========== SYNTAX CHECK ==========")

result = commands.check_syntax()

display_result(result)

assert result["success"] is True


# Test 2: Successful automated tests

print("\n========== PASSING TESTS ==========")

result = commands.run_tests()

display_result(result)

assert result["success"] is True


# Test 3: Introduce a logical error

files.write_file(
    "calculator.py",
    """
def add(a, b):
    return a - b


def subtract(a, b):
    return a - b
"""
)

print("\n========== FAILING TESTS ==========")

result = commands.run_tests()

display_result(result)

assert result["success"] is False
assert result["return_code"] == 1


# Test 4: Introduce a syntax error

files.write_file(
    "calculator.py",
    """
def add(a, b)
    return a + b
"""
)

print("\n========== INVALID SYNTAX ==========")

result = commands.check_syntax()

display_result(result)

assert result["success"] is False
assert result["error_count"] >= 1


# Test 5: Fix the code

files.write_file(
    "calculator.py",
    """
def add(a, b):
    return a + b


def subtract(a, b):
    return a - b
"""
)

print("\n========== FINAL VERIFICATION ==========")

syntax_result = commands.check_syntax()
test_result = commands.run_tests()

display_result(syntax_result)
display_result(test_result)

assert syntax_result["success"] is True
assert test_result["success"] is True


# Test 6: Workspace restriction

print("\n========== WORKSPACE PROTECTION ==========")

try:

    commands.check_syntax("../")

except PermissionError:

    print("Outside workspace access blocked: PASSED")

else:

    raise AssertionError(
        "Workspace protection failed"
    )


print("\nAll extended command tool tests passed!")
