cat > packaging/README_WINDOWS.txt <<'EOF'
ARCHITECTURE CODE AGENT
=======================

Developed by Sameer Hussain

SYSTEM REQUIREMENTS
-------------------
- Windows 10 or Windows 11, 64-bit
- Internet connection
- Valid DeepSeek API key

The complete distribution is designed to include Python
and Node.js runtimes. Separate installations are not
intended to be required.

GETTING STARTED
---------------
1. Extract the complete ZIP archive.
2. Open the ArchitectureCodeAgent folder.
3. Double-click ArchitectureCodeAgent.exe.
4. Enter your DeepSeek API key.
5. Select Architecture_Documentation.md.
6. Select Architecture_View.md.
7. Enter the project generation task.
8. Select a new or empty output directory.
9. Click Generate Project.
10. Review the execution, dependency and budget confirmations.
11. Monitor the execution console.

The architecture documents are available in the
input_documents folder.

SUPPORTED PROJECTS
------------------
The coding agent supports architecture-driven generation
of Python and JavaScript projects.

Supported execution and verification tools include:
- Python
- Tkinter
- SQLite
- pytest
- Node.js
- npm
- Node.js test runner
- Jest, when available in the generated project

Support depends on the generated project's structure,
dependencies and successful runtime validation.

OUTPUT
------
The selected output directory contains:

project/
    Generated source code
    Dependency manifest
    README
    Automated tests

reports/
    Processed architecture
    Implementation plan
    Agent report
    Verification report
    Functional audit
    Budget summary
    Persistent budget ledger
    Tool execution history

Report availability depends on completed pipeline stages.

API AND BUDGET
--------------
Model: deepseek-v4-pro
Provider: Official DeepSeek API

The default project API budget is USD 1.00.

Planning, generation, auditing and repair share the
project budget.

Budget enforcement is based on estimated request costs
and reported API usage. It is not a guaranteed
provider-side spending cap.

SECURITY
--------
Windows execution of generated Python and JavaScript
code is not sandboxed.

Execution requires explicit user permission.

Managed npm dependency installation also requires
authorization. Package lifecycle scripts are disabled.

Dependency installation is not fully sandboxed.

Use a disposable Windows virtual machine or an isolated
non-administrator environment without sensitive files.

Review generated source code before manually executing it.

Never share your API key or include it in generated files.

IMPORTANT
---------
Keep ArchitectureCodeAgent.exe, _internal and runtime
in their original folder structure.

Do not move the executable out of the distribution folder.

Automated verification and source auditing do not
guarantee complete architecture compliance or functional
correctness.

Manual verification of generated applications is required.

Generation may stop because of execution limits,
budget constraints or unresolved implementation errors.

The application is a research prototype.
EOF