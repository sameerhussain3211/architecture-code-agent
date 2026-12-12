
# Reference Research and Design Rationale

## Objective

Implement a simplified Claude Code-inspired coding
agent powered by DeepSeek V4 Pro through its official API.

## Reference Repositories

1. https://github.com/ultraworkers/claw-code
2. https://github.com/Windy3f3f3f3f/how-claude-code-works
3. https://github.com/anthropics/claude-code

## Relevant Architectural Concepts

- Iterative agent execution loop
- LLM-driven tool selection
- Structured tool definitions
- Tool execution and feedback
- Conversation context management
- Autonomous code generation
- Error detection and correction
- Workspace access controls
- Modular architecture

## Current Implementation

The coding agent implements these concepts through
the following Python modules:

- agent/llm_client.py:
  Centralized DeepSeek API communication.

- agent/agent.py:
  Iterative agent loop, tool selection, execution
  and feedback.

- agent/planner.py:
  Architecture analysis and implementation planning.

- agent/budget_manager.py:
  Token usage tracking and estimated budget control.

- tools/file_tools.py:
  Workspace-restricted file operations.

- tools/command_tools.py:
  Python execution and error capture.

- document_processor/loader.py:
  Architecture document loading.

## Design Decisions

The system uses a lightweight custom Python agent
rather than a large agent framework.

This approach provides direct control over tool
execution, conversation history, token consumption
and desktop application integration.

## Planned Improvements

- Structured JSON architecture preprocessing
- Context management
- Extended testing tools
- Execution permissions
- Project validation
- Desktop graphical interface
- Windows executable packaging

## Research Limitations

These are preliminary repository-level research notes.
Detailed source-level analysis and references to
specific implementation files are still required.

The project is an independent simplified implementation,
not a reproduction of Claude Code's complete internals.
