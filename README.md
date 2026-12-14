
# Architecture Code Agent

An autonomous, architecture-driven software engineering agent inspired by Claude Code, powered by DeepSeek V4 Pro.

The agent transforms software architecture documents into functional software projects through automated planning, code generation, file manipulation, execution, debugging, and verification.

Developed by **Sameer Hussain** as part of a research evaluation assignment.

---

## Overview

Architecture Code Agent is a desktop application designed to automate the implementation of software systems from architecture specifications.

Unlike conventional chatbot-based code generation, the agent can interact with a project workspace, create and modify files, execute Python programs, analyze execution errors, run automated tests, and iteratively improve generated software.

The application provides a standalone Windows executable with a graphical interface and a per-project API budget of $1.00.

## Key Features

- Autonomous multi-step code generation
- DeepSeek V4 Pro integration through the official API
- Structured architecture document preprocessing
- Pydantic-based architecture schema validation
- Architecture-driven implementation planning
- Tool-based file creation, inspection, and editing
- Python execution and automated testing
- Autonomous debugging and iterative improvement
- Context compression for token efficiency
- Repeated tool-call detection and progress monitoring
- Persistent per-project budget tracking
- Automated project verification
- Modern desktop graphical interface
- Live execution logs
- Loading animation and configuration locking
- Standalone Windows distribution with bundled Python runtime

## System Architecture

```mermaid
flowchart TD
    A[Desktop GUI] --> B[Project Pipeline]
    B --> C[Document Loader]
    C --> D[Architecture Preprocessor]
    D --> E[Schema Validation]
    E --> F[Implementation Planner]
    F --> G[Autonomous Coding Agent]

    G <--> H[DeepSeek V4 Pro API]
    G <--> I[Context Manager]
    G <--> J[Progress Monitor]

    G --> K[File Tools]
    G --> L[Command Tools]

    K --> M[Project Workspace]
    L --> M

    M --> N[Project Verifier]
    N --> O[Generated Project and Reports]

    F --> P[Persistent Budget Manager]
    G --> P
```

## Agent Execution Workflow

1. Load the supplied architecture documents.
2. Extract architecture sections, code blocks, and UML diagrams.
3. Convert architecture information into structured JSON.
4. Validate the extracted architecture using a predefined schema.
5. Generate an implementation plan using DeepSeek V4 Pro.
6. Execute an autonomous tool-calling loop.
7. Create and modify source files inside the project workspace.
8. Execute syntax checks and automated tests.
9. Analyze failures and attempt corrective changes.
10. Verify the generated project and produce execution reports.

The agent operates within configurable step limits and a shared project budget.

## Claude Code-Inspired Design

The implementation was informed by research into the following projects:

- [Claude Code](https://github.com/anthropics/claude-code)
- [Claw Code](https://github.com/ultraworkers/claw-code)
- [How Claude Code Works](https://github.com/Windy3f3f3f3f/how-claude-code-works)

The main mechanisms adopted in this simplified implementation include:

| Mechanism | Implementation |
|---|---|
| Agent execution loop | Iterative LLM and tool interaction |
| Tool calling | Structured tool definitions and dispatch |
| Workspace interaction | File creation, reading, editing, and listing |
| Command execution | Python execution and automated testing |
| Context management | Compression of historical tool messages |
| Progress monitoring | Detection of repeated calls and stalled execution |
| Autonomous debugging | Error analysis and corrective source modifications |
| Budget management | Shared and persistent API usage accounting |

This project is an independent, simplified implementation rather than a reproduction of Claude Code.

## Available Agent Tools

| Tool | Description |
|---|---|
| `list_files` | Inspect the project workspace |
| `read_file` | Read source files |
| `write_file` | Create or overwrite files |
| `edit_file` | Perform targeted source modifications |
| `run_python_file` | Execute a Python program |
| `check_syntax` | Validate Python source syntax |
| `run_tests` | Execute automated tests using pytest |

The language model selects tools according to the implementation task and previous execution results.

## Repository Structure

```text
architecture-code-agent/
├── agent/
│   ├── agent.py
│   ├── llm_client.py
│   ├── planner.py
│   ├── pipeline.py
│   ├── budget_manager.py
│   ├── persistent_budget.py
│   ├── context_manager.py
│   ├── progress_monitor.py
│   ├── improvement_pipeline.py
│   └── verifier.py
├── document_processor/
│   ├── loader.py
│   ├── preprocessor.py
│   └── schema.py
├── tools/
│   ├── file_tools.py
│   ├── command_tools.py
│   └── runtime_manager.py
├── gui/
│   └── app.py
├── input_documents/
│   ├── Architecture_Documentation.md
│   └── Architecture_View.md
├── docs/
├── packaging/
├── .github/
│   └── workflows/
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

The repository also includes development scripts and automated tests.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Language model | DeepSeek V4 Pro |
| API integration | OpenAI-compatible SDK |
| Desktop interface | Tkinter and ttk |
| Data validation | Pydantic |
| Automated testing | pytest |
| Windows packaging | PyInstaller |
| Continuous integration | GitHub Actions |
| Linux execution isolation | Bubblewrap |

## Windows Installation

The Windows distribution includes the executable, required application dependencies, and a bundled Python runtime.

A separate Python installation is not required.

### Download

Windows builds are available through the repository's GitHub Actions workflow:

[Download Windows Build](https://github.com/sameerhussain3211/architecture-code-agent/actions)

1. Open the latest successful Windows build.
2. Download the `ArchitectureCodeAgent-Windows-x64` artifact.
3. Extract the complete archive.
4. Open the extracted `ArchitectureCodeAgent` folder.
5. Double-click `ArchitectureCodeAgent.exe`.

Keep the executable, `_internal` directory, and `runtime` directory together.

GitHub authentication and repository access may be required to download workflow artifacts.

## Running from Source

### Prerequisites

- Python 3.14, used during development
- Git
- Tkinter
- DeepSeek API key
- Bubblewrap on Linux for generated-code execution

### Linux Setup

```bash
git clone https://github.com/sameerhussain3211/architecture-code-agent.git

cd architecture-code-agent

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt
```

On Ubuntu, install the required system packages if they are missing:

```bash
sudo apt update
sudo apt install python3-tk bubblewrap
```

Launch the desktop application:

```bash
python main.py
```

The API key can be entered directly through the graphical interface.

For supported development scripts, environment-based configuration is also available through `.env.example`.

Never commit an actual API key to the repository.

## Using the Application

1. Enter a valid DeepSeek API key.
2. Select `Architecture_Documentation.md`.
3. Select `Architecture_View.md`.
4. Enter the implementation task.
5. Select a new or empty output directory.
6. Click **Generate Project**.
7. Review and accept the execution confirmation.
8. Monitor the live execution console.
9. Inspect the generated project and verification reports.

During generation, the configuration panel is replaced by a loading animation to prevent accidental modifications.

The configuration panel is restored after completion or handled failure.

## Input Documents

The agent accepts two architecture documents:

### Architecture_Documentation.md

Contains software architecture descriptions, requirements, design decisions, component specifications, and implementation considerations.

### Architecture_View.md

Contains architecture views and structured UML representations describing system components, relationships, interactions, and behavior.

The preprocessing module extracts structured information and converts it into JSON for subsequent planning and implementation.

## Generated Outputs

The agent produces a project workspace and a separate reports directory.

```text
output_directory/
├── project/
│   ├── Source code
│   ├── Dependency manifest
│   ├── README.md
│   └── Automated tests
└── reports/
    ├── architecture.json
    ├── planner_input.json
    ├── IMPLEMENTATION_PLAN.md
    ├── AGENT_REPORT.md
    ├── budget_ledger.json
    ├── budget_summary.json
    ├── tool_history.json
    ├── context_history.json
    └── pipeline_result.json
```

The exact generated project structure depends on the supplied architecture and implementation task.

## Budget Management

Each new project is assigned a maximum API budget of $1.00.

The planner and coding agent share the same budget manager.

The budget management mechanism includes:

- Input and output token accounting
- Cache-hit and cache-miss token accounting
- Estimated API cost calculation
- Pre-request budget checks
- Persistent JSON-based budget ledger
- Shared budget tracking across planning and implementation
- Budget continuation for supported improvement workflows

Before an API request, the system estimates its maximum potential cost and checks whether sufficient budget remains.

The budget ledger records accumulated usage and supports continuation of an existing project's budget.

Costs are estimates based on configured model pricing and reported token usage. They are not a guaranteed provider-side spending limit.

## Context Optimization

Long-running coding agents accumulate large conversation histories containing source code, tool arguments, and execution results.

To reduce unnecessary context growth, this implementation compresses historical tool outputs and completed source-writing arguments while retaining recent interactions.

The context manager preserves tool-call relationships and allows the agent to inspect current source files when additional information is required.

Context statistics are recorded in the generated reports.

## Autonomous Improvement

The project includes a separate improvement pipeline for refining previously generated software.

The improvement pipeline supports:

- Copying an existing project into a separate workspace
- Baseline automated verification
- Targeted autonomous modifications
- Regression testing
- File-change reporting
- Original-project preservation
- Continuation of an existing budget ledger

This functionality is available through the source-level improvement workflow and is not exposed as a separate operation in the current desktop GUI.

## Security and Execution Safeguards

The agent implements several execution safeguards:

- Workspace-relative file operations
- Path traversal checks
- Restricted command execution tools
- Execution timeouts
- Environment filtering
- API key redaction in displayed logs
- Explicit execution confirmation
- Repeated tool-call detection
- Linux execution isolation using Bubblewrap

### Windows Execution

Generated Python programs and tests execute using the bundled Python runtime.

Windows execution is not sandboxed. The application requests explicit permission before executing generated code.

Users should run untrusted generated software in a disposable virtual machine or an isolated, non-administrator test account without sensitive files or credentials.

These safeguards reduce certain risks but do not guarantee complete security.

## Demonstration: Space Fractions

Space Fractions is an educational fraction-learning desktop game generated from the supplied architecture documents.

The game demonstrates the coding agent's ability to translate architecture specifications into a functional software project.

The generated application includes:

- Graphical main menu
- Interactive fraction questions
- Score calculation
- Pause and resume functionality
- Score history
- Help interface
- Administrator authentication
- Question creation, editing, and deletion
- SQLite-based data persistence
- Automated tests

The supplied architecture describes a web-oriented system. For this evaluation, the generated application adapts relevant functionality into a desktop-oriented implementation.

The generated game is a demonstration of the agent's capabilities rather than a complete reproduction of every distributed architecture requirement.

## Windows Generation Results

The following results were recorded during an actual Windows generation run using DeepSeek V4 Pro.

| Metric | Result |
|---|---:|
| API budget | $1.00 |
| Estimated generation cost | $0.470390 |
| Remaining budget | $0.529610 |
| Budget consumed | 47.04% |
| Generation time | Approximately 4 minutes 33 seconds |
| API requests | 51 |
| Input tokens | 1,084,274 |
| Output tokens | 24,336 |
| Total tokens | 1,108,610 |
| Cache-hit input tokens | 828,544 |
| Generated files | 27 |
| Python files | 23 |
| Automated tests passed | 39 |
| Syntax errors | 0 |
| Verification warnings | 0 |

The project passed the automated verification checks.

Manual testing confirmed 10 out of 11 functional checks. Scoring worked correctly, but explicit correct/incorrect answer feedback was missing.

The generation also reached the configured maximum agent-step limit. Therefore, passing automated checks should not be interpreted as proof of complete implementation or full architecture compliance.

These results were obtained before the final cosmetic GUI redesign.

## Testing and Validation

The coding agent was tested incrementally throughout development.

Testing covered:

- DeepSeek API integration
- File creation and modification
- Architecture preprocessing
- Schema validation
- Implementation planning
- Autonomous debugging
- Budget management and persistence
- Context compression
- Progress monitoring
- Project verification
- Runtime detection
- Windows execution permissions
- GUI integration
- Improvement pipeline

### Final GUI Validation

| Test category | Passed |
|---|---:|
| GUI integration checks | 16/16 |
| Permission propagation tests | 12/12 |
| Mock loading animation checks | 8/8 |
| Mock failure recovery checks | 5/5 |
| Total | 41/41 |

The redesigned interface was tested on Ubuntu, and the rebuilt Windows executable was successfully launched on another Windows computer.

The final redesigned executable was launch-tested rather than subjected to another paid end-to-end generation run.

### Running Selected Offline Tests

```bash
python test_gui_integration.py

python -m pytest test_permission_propagation.py -v

python -m pytest test_runtime_manager.py test_windows_backend.py -v
```

Some development tests make real DeepSeek API requests. Review individual test scripts before running the entire test suite.

## Known Limitations

- Generated software quality depends on the supplied architecture and model responses.
- The agent may reach its maximum step limit before completing every requirement.
- Automated tests do not guarantee complete functional correctness.
- Manual GUI verification remains necessary.
- Full architecture compliance is not automatically certified.
- Windows generated-code execution is not sandboxed.
- API budget enforcement relies on estimated costs.
- The current execution and verification tools primarily target Python projects.
- The improvement workflow is currently available through source-level scripts.

## Demonstration Video

A demonstration video will be provided showing:

- Standalone Windows application
- Architecture document selection
- Autonomous project generation
- Live execution logs
- Budget tracking
- Generated project structure
- Space Fractions desktop game

Video link: To be added.

## Future Improvements

- Stronger cross-platform execution isolation
- Interactive GUI testing
- Additional programming language support
- Improved architecture requirement traceability
- More efficient context selection
- Enhanced agent termination and recovery strategies
- GUI-based project improvement and continuation

## Author

**Sameer Hussain**

BS Computer Science  
Institute of Business Administration (IBA), Karachi

GitHub: [sameerhussain3211](https://github.com/sameerhussain3211)

## Acknowledgments

This project was developed as part of a research evaluation assignment.

The implementation was inspired by Claude Code and related open-source research into autonomous software engineering agents.

The underlying language model is provided by DeepSeek.
