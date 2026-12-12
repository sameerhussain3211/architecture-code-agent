
from tools.command_tools import CommandTools

workspace = "generated_projects/test_project"

commands = CommandTools(workspace)

result = commands.run_python_file("hello.py")

print("Execution successful:", result["success"])
print("\nOutput:")
print(result["stdout"])

if result["stderr"]:
    print("\nErrors:")
    print(result["stderr"])