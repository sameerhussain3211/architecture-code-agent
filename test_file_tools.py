
from tools.file_tools import FileTools

workspace = "generated_projects/test_project"

files = FileTools(workspace)

# Create a file
result = files.write_file(
    "hello.py",
    'print("Hello from our coding agent!")'
)
print(result)

# Read the file
content = files.read_file("hello.py")
print("\nFile content:")
print(content)

# List project files
print("\nProject files:")
print(files.list_files())