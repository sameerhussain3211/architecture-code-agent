
from agent.agent import CodingAgent
from tools.file_tools import FileTools

workspace = "generated_projects/debugging_test"

files = FileTools(workspace)

# Intentionally create a program containing an error
files.write_file(
    "calculator.py",
    """
def add(a, b):
    return a + b

result = add(10, "5")
print(result)
"""
)

agent = CodingAgent(workspace=workspace)

task = """
There is a Python file named calculator.py
in the workspace.

Your task is to:

1. Execute the existing file before modifying it.
2. Observe the execution error.
3. Read the source code.
4. Identify the cause of the error.
5. Fix the source code using the available tools.
6. Execute the corrected file again.
7. Verify that the output is 15.
8. Explain what was wrong and how you fixed it.

Do not ask me to fix anything manually.
"""

result = agent.run(task, max_steps=10)

print("\n========== FINAL AGENT RESPONSE ==========")
print(result)