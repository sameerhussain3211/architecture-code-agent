
# Reference Research and Design Rationale

## 1. Research Objective

The objective of this project is to implement a simplified
Claude Code-inspired autonomous coding agent powered by
DeepSeek V4 Pro through its official API.

The system is designed to transform software architecture
documents into functional software projects through
implementation planning, autonomous tool execution,
code generation, debugging, and automated verification.

The implementation prioritizes:

- Autonomous software generation.
- Structured tool execution.
- Efficient context management.
- Controlled API expenditure.
- Workspace-restricted file operations.
- Iterative debugging and verification.
- Standalone desktop application delivery.

## 2. Reference Repositories

The following repositories were identified as references
for understanding autonomous coding agent mechanisms.

### 2.1 Claude Code

Repository:
https://github.com/anthropics/claude-code

Relevant concepts:

- Agent-oriented software engineering.
- Tool-assisted code generation.
- Interaction with project workspaces.
- Iterative execution and feedback.
- Developer-oriented task automation.
- Execution permission management.

Claude Code provides the primary conceptual reference
for the autonomous software engineering workflow.

### 2.2 Claw Code

Repository:
https://github.com/ultraworkers/claw-code

Relevant research topics:

- Coding agent implementation mechanisms.
- Separation of language model reasoning and tool execution.
- Agent orchestration.
- Workspace interaction.
- Modular agent architecture.

### 2.3 How Claude Code Works

Repository:
https://github.com/Windy3f3f3f3f/how-claude-code-works

Relevant research topics:

- Agent execution loops.
- Tool selection and dispatch.
- Conversation context management.
- Execution feedback.
- Iterative task completion.

These repositories provide conceptual guidance rather
than a requirement to reproduce their complete internals.

## 3. Core Agent Mechanisms

### 3.1 Iterative Agent Execution Loop

A conventional language model generates textual responses.
An autonomous coding agent extends this capability by
connecting model responses to executable tools.

The implemented agent follows an iterative workflow:

1. Receive the implementation task.
2. Prepare the current conversation context.
3. Submit the context and available tools to the LLM.
4. Receive a response or structured tool calls.
5. Validate and execute the requested tools.
6. Return execution results to the model.
7. Repeat until completion or a stopping condition.

The implementation is located in:

    agent/agent.py

The agent supports multiple tool calls, structured tool
arguments, execution feedback, and configurable step limits.

### 3.2 Language Model Integration

The language model is accessed through the official
DeepSeek API using an OpenAI-compatible Python SDK.

Implementation:

    agent/llm_client.py

Responsibilities include:

- Centralized API communication.
- DeepSeek V4 Pro model selection.
- Structured tool definitions.
- Response handling.
- API usage accounting.
- Pre-request budget validation.

The language model is responsible for planning and
selecting actions. Actual file manipulation and program
execution are performed by the local agent tools.

No local language model weights are required.

### 3.3 Structured Tool Calling

The agent exposes a predefined collection of tools to
the language model.

| Tool | Responsibility |
|---|---|
| list_files | Inspect the project workspace |
| read_file | Read existing source files |
| write_file | Create or replace source files |
| edit_file | Perform targeted source modifications |
| run_python_file | Execute Python programs |
| check_syntax | Detect Python syntax errors |
| run_tests | Execute automated tests |

The model requests tools through structured arguments.
The agent validates and dispatches these requests to
the corresponding Python functions.

Implementation:

    agent/agent.py
    tools/file_tools.py
    tools/command_tools.py

### 3.4 Execution Feedback and Autonomous Debugging

Tool execution results are returned to the language
model as conversation messages.

The agent can use these results to:

- Identify syntax errors.
- Analyze runtime exceptions.
- Investigate failed automated tests.
- Inspect relevant source files.
- Modify incorrect implementations.
- Repeat verification.

This creates an iterative generation and correction
workflow rather than a single-response code generator.

Autonomous debugging was demonstrated during development
through controlled programming errors and generated
software improvement experiments.

### 3.5 Context Management

Long-running coding agents accumulate conversation
history containing source code, tool arguments, and
execution results.

Repeatedly submitting the complete history increases
context size and potential API expenditure.

The implemented context manager reduces unnecessary
historical content while preserving recent interactions
and tool-call relationships.

Implementation:

    agent/context_manager.py

The context management strategy includes:

- Compression of older tool outputs.
- Preservation of recent tool results.
- Compression of completed historical source-writing
  arguments.
- Preservation of tool-call identifiers.
- Context size statistics.
- On-demand source inspection through file tools.

This is a lightweight historical context compression
strategy rather than a reproduction of Claude Code's
complete context management system.

### 3.6 Progress Monitoring

Autonomous agents may repeatedly inspect unchanged
files or execute identical unsuccessful operations.

The implemented progress monitor detects repeated
tool calls and prolonged periods without source changes.

Implementation:

    agent/progress_monitor.py

Responsibilities include:

- Tracking tool-call signatures.
- Detecting repeated identical operations.
- Monitoring source modifications.
- Generating progress warnings.
- Stopping prolonged unproductive execution.

These mechanisms are heuristic safeguards. They do not
guarantee detection of every unproductive agent behavior.

## 4. Architecture-Driven Software Generation

A major project-specific design decision is the use
of software architecture documents as structured
inputs to the coding agent.

### 4.1 Document Loading

Implementation:

    document_processor/loader.py

The document loader reads the supplied Markdown or
text architecture documents and records their content
and associated metadata.

### 4.2 Structured JSON Preprocessing

Implementation:

    document_processor/preprocessor.py

The preprocessor extracts:

- Architecture sections.
- Heading hierarchy.
- Code blocks.
- PlantUML diagrams.
- Document metadata.

The extracted information is represented as structured
JSON for subsequent validation and planning.

### 4.3 Architecture Schema Validation

Implementation:

    document_processor/schema.py

Pydantic-based validation checks the structure and
consistency of the extracted architecture representation.

This validates the extracted data format rather than
proving the semantic correctness of the architecture.

### 4.4 Implementation Planning

Implementation:

    agent/planner.py

Before code generation, the planner analyzes the
architecture representation and produces an
implementation plan.

The plan guides:

- Project organization.
- Component responsibilities.
- Technology selection.
- Implementation priorities.
- Testing requirements.
- Architectural adaptations.

The planner and coding agent share the same project
budget.

## 5. Budget-Aware Agent Design

The assignment requires project generation within
a one-dollar DeepSeek API budget.

A dedicated budget management mechanism was therefore
implemented.

Implementation:

    agent/budget_manager.py
    agent/persistent_budget.py

The budget manager supports:

- Input token accounting.
- Output token accounting.
- Cache-hit and cache-miss accounting.
- Estimated request cost calculation.
- Conservative pre-request budget checks.
- Shared planning and generation budgets.
- Persistent JSON-based usage ledgers.
- Budget continuation for improvement workflows.

The budget manager checks estimated maximum request
cost before submitting an API request.

The persistent ledger records accumulated usage so
that supported continuation workflows can retain
previous project expenditure.

Budget calculations are estimates based on configured
pricing and reported token usage. They do not constitute
a guaranteed provider-side spending limit.

## 6. Workspace and Execution Safeguards

The agent interacts with the generated project through
restricted file and command tools.

### 6.1 Workspace-Restricted File Operations

Implementation:

    tools/file_tools.py

Safeguards include:

- Workspace-relative paths.
- Path resolution and containment checks.
- Restricted file reading and writing.
- Targeted source editing.

### 6.2 Command Execution

Implementation:

    tools/command_tools.py

The command tools support:

- Python program execution.
- Syntax checking.
- Automated testing.
- Execution timeouts.
- Standard output and error capture.
- Environment filtering.

The agent does not expose an unrestricted shell tool.

### 6.3 Linux Execution Isolation

On Linux, generated Python programs and tests are
executed using Bubblewrap-based isolation.

The execution environment restricts access to the
host filesystem and separates relevant namespaces.

This reduces certain execution risks but is not a
guarantee of complete security.

### 6.4 Windows Execution Permissions

Windows execution uses the bundled Python runtime.

Generated programs and tests are not sandboxed on
Windows. Explicit user permission is required before
execution.

Users should execute untrusted generated software in
an isolated, non-administrator environment without
sensitive files or credentials.

## 7. Project Verification

Implementation:

    agent/verifier.py

The project verifier checks:

- Source file availability.
- Automated test availability.
- README availability.
- Dependency manifest availability.
- Python syntax validity.
- Automated test execution results.
- Selected source and test quality warnings.

Verification results are stored in structured reports.

Automated verification provides measurable evidence
of project quality but does not establish complete
functional correctness or architecture compliance.

## 8. Autonomous Improvement Pipeline

Implementation:

    agent/improvement_pipeline.py

The improvement pipeline extends the agent's capabilities
to previously generated projects.

Its workflow includes:

1. Preserve the original project.
2. Create a separate improvement workspace.
3. Perform baseline verification.
4. Execute targeted autonomous modifications.
5. Repeat verification.
6. Compare source file changes.
7. Record regression and budget information.

The improvement pipeline can continue using an existing
project budget ledger.

This capability is available through source-level
workflows and is not currently exposed as a separate
operation in the desktop GUI.

## 9. Desktop Application Design

Implementation:

    gui/app.py
    main.py

The desktop application provides:

- DeepSeek API key configuration.
- Architecture document selection.
- Editable implementation task.
- Output directory selection.
- Project generation controls.
- Live execution logs.
- Budget status.
- Loading animation.
- Configuration locking during generation.
- Completion and failure notifications.

Project generation runs in a background thread.

A thread-safe event queue communicates execution
messages and results to the graphical interface.

The final interface uses a modern dark-themed,
two-column desktop layout.

## 10. Windows Distribution

Implementation:

    tools/runtime_manager.py
    packaging/
    .github/workflows/

PyInstaller packages the desktop application as a
Windows executable.

A separate bundled Python runtime supports generated
Python program execution and automated testing.

The Windows distribution includes:

- ArchitectureCodeAgent.exe
- Application dependencies.
- Bundled Python runtime.
- Architecture input documents.
- Windows usage documentation.

GitHub Actions automates Windows build and packaging.

The application has been successfully launched on
multiple Windows computers.

A separate Python installation is not required to
launch the packaged application.

## 11. Reference Concepts and Implementation Mapping

| Concept | Project implementation |
|---|---|
| Iterative agent loop | agent/agent.py |
| LLM communication | agent/llm_client.py |
| Structured tool calling | agent/agent.py |
| Workspace interaction | tools/file_tools.py |
| Program execution | tools/command_tools.py |
| Context management | agent/context_manager.py |
| Execution safeguards | tools/command_tools.py |
| Progress monitoring | agent/progress_monitor.py |
| Architecture preprocessing | document_processor/ |
| Implementation planning | agent/planner.py |
| Budget management | agent/budget_manager.py |
| Persistent accounting | agent/persistent_budget.py |
| Project verification | agent/verifier.py |
| Autonomous improvement | agent/improvement_pipeline.py |
| Desktop integration | gui/app.py |
| Windows packaging | packaging/ |

The iterative agent loop, tool interaction, context
management, and execution feedback are general coding
agent concepts informed by the reference research.

Architecture-specific preprocessing, persistent budget
accounting, verification reporting, and the desktop
distribution were developed as project-specific design
decisions.

## 12. Design Decisions and Trade-offs

### Lightweight Custom Agent

A custom Python implementation was selected instead
of a large agent framework.

Advantages:

- Direct control over tool execution.
- Transparent conversation management.
- Easier API usage accounting.
- Simplified debugging.
- Flexible desktop integration.

Trade-offs:

- Additional implementation effort.
- Fewer built-in framework capabilities.
- Limited support for complex multi-agent workflows.

### Python-Oriented Execution

Python was selected for its development ecosystem,
testing tools, and desktop application support.

The current execution and verification mechanisms
primarily target Python projects.

### Modular Architecture

The system separates document processing, planning,
model communication, agent execution, budget
management, verification, and desktop presentation.

This separation supports independent testing and
future component improvements.

### Standalone Desktop Distribution

A native desktop application was selected to satisfy
the assignment's Windows executable requirement.

The bundled runtime increases distribution size but
removes the requirement for users to install Python
separately.

## 13. Experimental Evaluation

The agent was evaluated through incremental module
testing, integration testing, autonomous debugging
experiments, and complete software generation.

A Windows generation run produced the Space Fractions
desktop application with the following results:

| Metric | Result |
|---|---:|
| API requests | 51 |
| Total tokens | 1,108,610 |
| Estimated API cost | $0.470390 |
| Generation duration | Approximately 4m 33s |
| Generated files | 27 |
| Automated tests passed | 39 |
| Syntax errors | 0 |
| Verification warnings | 0 |

The generation remained within the assigned one-dollar
budget.

The agent reached its maximum step limit, and manual
testing identified missing explicit answer feedback
in the generated game.

The final redesigned GUI subsequently passed 28
automated regression checks and 13 manual mock
generation and recovery checks.

The rebuilt Windows executable was successfully
launch-tested.

## 14. Research Scope and Limitations

The reference research is primarily conceptual and
repository-level.

An exhaustive source-level comparison with specific
reference repository functions, files, and commit
versions has not been completed.

Consequently, this report does not claim that the
implemented mechanisms reproduce the internal
implementation of any reference repository.

The system is an independent, simplified coding agent
informed by general autonomous software engineering
concepts.

Its current limitations include:

- Finite agent execution steps.
- Heuristic progress monitoring.
- Lightweight context compression.
- Estimated API budget enforcement.
- Limited programming language execution support.
- Unsandboxed Windows generated-code execution.
- No comprehensive automated GUI testing of generated
  applications.
- No automatic certification of architecture compliance.

## 15. Future Research Directions

Potential extensions include:

- More advanced context selection and summarization.
- Improved agent termination strategies.
- Architecture requirement traceability.
- Multi-language execution support.
- Stronger cross-platform isolation.
- Interactive GUI verification.
- Improved recovery and continuation workflows.
- Comparative evaluation against other coding agents.

## 16. Conclusion

The Architecture Code Agent demonstrates a simplified
implementation of autonomous coding agent mechanisms,
including iterative tool execution, context management,
execution feedback, debugging, and project verification.

The implementation extends these mechanisms with
architecture-driven planning, persistent budget
accounting, and standalone desktop delivery.

The experimental results demonstrate the feasibility
of generating functional desktop software projects
within a constrained API budget.
