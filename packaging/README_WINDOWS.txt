
ARCHITECTURE CODE AGENT
=======================

Developed by Sameer Hussain

SYSTEM REQUIREMENTS
-------------------
- Windows 10 or Windows 11, 64-bit
- Internet connection
- Valid DeepSeek API key

No separate Python installation is intended to be required.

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
9. Review the execution and budget confirmations.
10. Click Generate Project as directed by the interface.

The supplied architecture documents are available in the
input_documents folder.

OUTPUT
------
The selected output directory will contain:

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
    Budget summary
    Persistent budget ledger
    Tool execution history

API AND BUDGET
--------------
Model: deepseek-v4-pro
Provider: Official DeepSeek API

The application tracks reported token usage and estimates
request costs against a USD 1 per-project budget.

Budget enforcement is based on estimated request costs
and reported API usage, not a provider-side spending cap.

SECURITY
--------
Windows execution of generated Python code is not sandboxed.

Execution requires explicit user permission.

Use a disposable Windows virtual machine or an isolated
non-administrator environment without sensitive files.

Review generated source code before manually executing it.

Do not share your API key or include it in generated files.

IMPORTANT
---------
Keep ArchitectureCodeAgent.exe, _internal and runtime
in their original folder structure.

Do not move the executable out of the distribution folder.

The bundled runtime supports Python, Tkinter, SQLite
and pytest, subject to successful runtime validation.

Automated verification does not guarantee complete
architecture compliance or correctness of GUI behavior.

Manual verification of generated applications is required.
