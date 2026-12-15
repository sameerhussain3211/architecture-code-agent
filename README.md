# Architecture Code Agent

An architecture-driven autonomous coding agent inspired by Claude Code, powered by DeepSeek V4 Pro.

The agent transforms software architecture documents into implementation plans, source code, dependency manifests, documentation and automated tests through iterative tool-based execution.

It provides a standalone Windows desktop interface and supports architecture-driven generation of Python and JavaScript applications.

## Demonstration and Downloads

- [Watch the complete demonstration on YouTube](https://youtu.be/SU63sJ6afSs)
- [Download the Windows distribution and generated Space Fractions project (v1.0.0)](https://github.com/sameerhussain3211/architecture-code-agent/releases/tag/v1.0.0)

## Key Features

- Autonomous software generation using DeepSeek V4 Pro.
- Structured architecture document preprocessing.
- JSON schema validation.
- Architecture-driven implementation planning.
- Python and JavaScript project generation.
- Workspace-restricted file creation and modification.
- Automated syntax checking and test execution.
- Autonomous debugging and repair.
- Technology and dependency detection.
- Managed npm dependency installation.
- Independent functional source auditing.
- Persistent API budget management.
- Context optimization and source integrity protection.
- Progress monitoring and repeated tool-call detection.
- Standalone Windows desktop application.
- Bundled Python and Node.js runtimes.

## System Architecture

```mermaid
flowchart TD
    A[Desktop GUI] --> B[Project Pipeline]
    B --> C[Document Loader]
    C --> D[Architecture Preprocessor]
    D --> E[JSON Schema Validation]
    E --> F[Implementation Planner]
    F --> G[Autonomous Coding Agent]
    G --> H[File and Execution Tools]
    H --> I[Generated Project]
    I --> J[Dependency Management]
    J --> K[Automated Verification]
    K --> L[Functional Source Audit]
    L --> M{Repair Required?}
    M -->|Within available budget and steps| G
    M -->|Finish or stop| N[Project and Reports]
    O[Shared Budget Manager] --- F
    O --- G
    O --- L
```

The agent uses the language model for reasoning and decision-making,
while local Python tools perform actual filesystem operations,
code execution and verification.

The generated application's technology stack is guided by the
supplied architecture documents rather than being permanently
restricted to Python or desktop applications.

## Repository Structure

```text
architecture-code-agent/
├── .github/
│   └── workflows/
│       └── build-windows.yml
├── agent/
│   ├── agent.py
│   ├── llm_client.py
│   ├── planner.py
│   ├── pipeline.py
│   ├── improvement_pipeline.py
│   ├── context_manager.py
│   ├── progress_monitor.py
│   ├── functional_auditor.py
│   └── verifier.py
├── document_processor/
│   ├── Document loading modules
│   ├── Architecture preprocessing modules
│   └── schema.py
├── tools/
│   ├── file_tools.py
│   ├── command_tools.py
│   ├── runtime_manager.py
│   ├── javascript_backend.py
│   ├── dependency_manager.py
│   └── technology_detector.py
├── gui/
│   └── app.py
├── input_documents/
│   ├── Architecture_Documentation.md
│   └── Architecture_View.md
├── packaging/
│   ├── build_windows.ps1
│   ├── bundle_runtime.ps1
│   ├── bundle_node.ps1
│   └── README_WINDOWS.txt
├── docs/
│   ├── REFERENCE_RESEARCH.md
│   └── ARCHITECTURE_COMPLIANCE.md
├── tests/
├── main.py
├── pytest.ini
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The tree highlights the principal components. Supporting modules
and package initialization files are omitted for readability.

## Technology Stack

| Component | Technology |
|---|---|
| Agent implementation | Python 3.14 |
| Language model | DeepSeek V4 Pro |
| API integration | Official DeepSeek API via OpenAI-compatible SDK |
| Desktop interface | Tkinter and ttk |
| Architecture validation | Pydantic |
| Generated language support | Python and JavaScript |
| JavaScript runtime | Node.js 22 |
| JavaScript dependencies | npm |
| Python testing | pytest |
| JavaScript testing | Node.js test runner and Jest |
| Windows packaging | PyInstaller |
| Build automation | GitHub Actions |
| Linux execution isolation | Bubblewrap |

## Windows Installation

The Windows distribution is designed to include the application
executable, its dependencies, Python and Node.js runtimes.

Separate Python and Node.js installations are not intended to
be required when using the complete validated distribution.

### Download

[Architecture Code Agent v1.0.0](https://github.com/sameerhussain3211/architecture-code-agent/releases/tag/v1.0.0)

1. Download `ArchitectureCodeAgent-Windows-x64.zip` from the release assets.
2. Extract the complete archive (including any nested distribution archive).
3. Open the ArchitectureCodeAgent directory.
4. Double-click ArchitectureCodeAgent.exe.

Keep the executable, `_internal` and `runtime` directories together.

The final Windows build succeeded and the packaged agent was launched and used to generate and test Space Fractions. No separate Python or Node.js installation was needed for that demonstration.

[Windows build workflow](https://github.com/sameerhussain3211/architecture-code-agent/actions)

## Running from Source

### Prerequisites

- Python 3.14
- Git
- Tkinter
- DeepSeek API key
- Node.js 22 and npm for JavaScript projects
- Bubblewrap for isolated generated-code execution on Linux

### Linux Setup

```bash
git clone https://github.com/sameerhussain3211/architecture-code-agent.git
cd architecture-code-agent

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

On Ubuntu, install missing system dependencies as required:

```bash
sudo apt update
sudo apt install python3-tk bubblewrap
```

Ensure Node.js and npm are available for JavaScript generation:

```bash
node --version
npm --version
```

Launch the application:

```bash
python main.py
```

The API key can be entered directly through the GUI.

Environment-based configuration is also supported through
.env.example. Never commit an actual API key.

## Using the Application

1. Enter a valid DeepSeek API key.
2. Select Architecture_Documentation.md.
3. Select Architecture_View.md.
4. Enter the implementation task.
5. Select a new or empty output directory.
6. Click Generate Project.
7. Review the execution, dependency and budget confirmations.
8. Monitor the live execution console.
9. Inspect the generated project and verification reports.

The configuration controls are locked during generation and
restored after completion or handled failure.

## Input Documents

The supplied architecture documents are available in
input_documents/.

### Architecture_Documentation.md

Contains software requirements, architecture descriptions,
design decisions, technology specifications and implementation
considerations.

### Architecture_View.md

Contains architectural views and UML representations describing
system components, relationships, interactions and behavior.

The preprocessor extracts sections, code blocks, UML diagrams
and metadata into a structured JSON representation.

Schema validation checks the representation's structure.
It does not guarantee semantic correctness.

## Autonomous Generation Workflow

The project pipeline performs the following operations:

1. Load the supplied architecture documents.
2. Extract structured architecture information.
3. Validate the JSON representation.
4. Generate an implementation plan.
5. Create the project workspace.
6. Generate source code and supporting files.
7. Detect the generated technology stack.
8. Install supported dependencies when authorized.
9. Execute syntax checks and automated tests.
10. Perform an independent functional source audit.
11. Attempt autonomous repair within available limits.
12. Produce final verification and budget reports.

The workflow may stop early if execution limits, budget
constraints or unrecoverable errors are encountered.

## Generated Outputs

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
    ├── dependency_setup.json
    ├── verification_report.json
    ├── functional_audit.json
    └── pipeline_result.json
```

Additional diagnostic reports may be produced during
verification and repair. The exact files depend on which
pipeline stages complete successfully.

## Budget Management

The default project API budget is USD 1.00.

Planning, generation, functional auditing and repair share
the same project budget.

The budget manager supports:

- Input and output token accounting.
- Cache-hit and cache-miss token accounting.
- Estimated request cost calculation.
- Conservative pre-request budget checks.
- Persistent JSON budget ledgers.
- Budget continuation for improvement workflows.

Budget enforcement depends on configured model pricing,
estimated request sizes and reported API usage.

It is not a guaranteed provider-side spending limit.

Reported project costs exclude unrelated development
experiments.

## Context and Progress Management

The context manager reduces unnecessary context growth by
compressing historical tool outputs while preserving source
code arguments and tool-call relationships.

The agent also implements:

- Source integrity checks.
- Repeated tool-call detection.
- Progress monitoring.
- Bounded inspection allowances.
- Maximum execution step limits.
- Execution timeout diagnostics.

These mechanisms reduce repetitive behavior but do not
guarantee successful task completion.

## Dependency Management

The agent detects supported Python and JavaScript project
structures and their dependency manifests.

For JavaScript projects, authorized npm installation uses
restricted installation commands with lifecycle scripts disabled.

Packages requiring native compilation or installation scripts
may not work under this policy.

Automatic Python dependency installation is not currently
supported.

Dependency installation is not a complete security sandbox.

## Verification and Functional Auditing

Automated verification checks:

- Source file availability.
- Test file availability.
- README availability.
- Dependency manifests.
- Supported source languages.
- Syntax correctness.
- Automated test execution.

The functional auditor independently reviews generated source
against architecture requirements and implementation plans.

It examines navigation, event handlers, application state,
persistence and frontend/backend interactions.

Audit findings are classified as supported, defective or
uncertain.

The functional auditor performs source analysis rather than
browser-level end-to-end execution.

Passing automated checks does not establish complete
functional correctness or architecture compliance.

## Autonomous Improvement

The source-level improvement pipeline supports:

- Copying an existing project into a separate workspace.
- Preserving the original project.
- Baseline verification.
- Targeted autonomous modifications.
- Regression testing.
- File-change reporting.
- Continuation of an existing project budget.

The improvement pipeline is not currently exposed as a
separate operation in the desktop GUI.

## Security and Execution Safeguards

The implementation includes:

- Workspace-relative filesystem operations.
- Path containment checks.
- Restricted execution tools.
- Execution timeouts.
- Filtered execution environments.
- API key redaction in displayed logs.
- Explicit execution and dependency installation consent.
- Bubblewrap-based generated-code isolation on Linux.

### Windows Execution

Generated Python and JavaScript code executes without an
operating-system security sandbox on Windows.

Explicit execution permission is required.

Use a disposable virtual machine or an isolated,
non-administrator environment without sensitive files.

These safeguards reduce risks but do not guarantee security.

## Evaluation: Space Fractions

Space Fractions is an educational fraction-learning
application described by the supplied architecture documents.

The original architecture specifies a web-oriented system
using Node.js, Express and distributed infrastructure.

The professor's evaluation email additionally requested a
desktop game demonstration.

Earlier experiments explicitly adapted the game into Python
desktop applications. Later experiments prioritized the
technology choices in the supplied architecture documents.

These experiments are reported separately.

### Earlier Windows Desktop Experiment

| Metric | Result |
|---|---:|
| Estimated API cost | $0.470390 |
| API requests | 51 |
| Generation duration | Approximately 4m 33s |
| Generated files | 27 |
| Automated tests passed | 39 |
| Manual checks passed | 10/11 |

The desktop game supported gameplay, scoring, persistence,
help and administrator question management.

Explicit correct/incorrect feedback was missing.

This experiment demonstrated desktop generation but adapted
the original web architecture.

### Earlier Architecture-Driven JavaScript Experiment

A later generation followed the web-oriented architecture
using Node.js and Express.

| Metric | Result |
|---|---:|
| Project API budget | $1.00 |
| Estimated generation and repair expenditure | $0.821813 |
| Remaining estimated budget | $0.178187 |
| API requests | 105 |
| Final repair status | Incomplete |

The generated project included authentication, game pages,
question management, automated tests and supporting files.

Manual evaluation identified unresolved defects in gameplay
progression, scoring and pause handling.

The final repair attempt stopped at the conservative
pre-request budget check without resolving these defects.

Full functional correctness is not claimed.

### Final Windows Evaluation (v1.0.0)

The final Windows distribution generated a fresh Space Fractions application using Node.js, Express, HTML, CSS and JavaScript.

| Metric | Result |
|---|---:|
| Windows executable build | Successful |
| Coding agent regression tests | 163 passed |
| Generated application tests | 46 passed |
| JavaScript syntax checks | 21 passed |
| Generated project files | 33 |
| Generation duration | 5 minutes 55 seconds |
| API requests | 67 |
| Project API budget | $1.00 |
| Estimated API cost | $0.613032 |
| Remaining estimated budget | $0.386968 |
| Automated project verification | Passed |
| Final functional audit | Inconclusive |
| Overall pipeline status | `functional_audit_inconclusive` |

During functional review, the agent identified and repaired a defect involving deletion of questions used in active games. It added two regression tests, increasing the passing test count from 44 to 46.

The generated application uses a modular monolith and persistent JSON storage instead of the documented distributed infrastructure. It is browser-based, prioritizing the supplied web architecture over the desktop game format requested in the evaluation email. Full architecture compliance, production performance, scalability and availability remain unverified. The source audit does not constitute browser-level automated verification.

The release includes `Space-Fractions-Generated.zip`, containing the generated source, tests, dependency manifests, documentation and generation reports. The dependency directory `node_modules` is excluded.

To run the generated game with Node.js 18 or newer available on PATH, extract the archive, enter its `project` directory and run:

```bash
npm ci --ignore-scripts
npm start
```

Open http://localhost:3000/. The bundled Node.js runtime can also be used to run `src/server.js` once dependencies are installed. See the generated project's README for configuration and testing instructions.

## Agent Regression Testing

The final organized agent regression suite contains:

| Metric | Result |
|---|---:|
| Test modules | 20 |
| Tests passed | 163 |
| Tests failed | 0 |
| Recorded Ubuntu execution time | 4.67 seconds |

Run the offline regression suite:

```bash
python -m pytest -q
```

Or explicitly:

```bash
python -m pytest tests/ -q
```

The pytest configuration restricts default discovery to the
tests directory.

Historical paid API experiments have been archived separately
from the active repository.

These regression results validate the agent's tested
components, not every application it may generate.

## Known Limitations

- Generated applications may contain functional defects.
- The agent may stop before completing all requirements.
- Browser-level end-to-end testing is not automated.
- Functional source auditing may miss runtime defects.
- Full distributed architecture compliance is not established.
- JavaScript and Python execution support is limited to
  supported project structures and test runners.
- Windows execution is not sandboxed.
- Dependency installation may require manual intervention.
- Budget enforcement is based on estimated costs.
- The improvement pipeline is currently source-level only.

## Demonstration Video

[Watch the complete demonstration on YouTube](https://youtu.be/SU63sJ6afSs)

The video covers the source code, agent workflow, Windows desktop application, autonomous generation, budget tracking, verification and generated Space Fractions application.

[Release v1.0.0 — Windows executable and generated project](https://github.com/sameerhussain3211/architecture-code-agent/releases/tag/v1.0.0)

## Additional Documentation

- [Reference Research](docs/REFERENCE_RESEARCH.md)
- [Architecture Compliance and Evaluation](docs/ARCHITECTURE_COMPLIANCE.md)
- [Windows Instructions](packaging/README_WINDOWS.txt)

## Author

**Sameer Hussain**

BS Computer Science  
Institute of Business Administration (IBA), Karachi

GitHub: https://github.com/sameerhussain3211

## Acknowledgments

Developed as part of a research evaluation assignment.

The implementation is inspired by Claude Code and related
open-source research into autonomous software engineering
agents.

The underlying language model is provided by DeepSeek.
