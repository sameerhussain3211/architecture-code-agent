
import json
import math
import tempfile

from pathlib import Path

from agent.pipeline import ProjectPipeline

from agent.persistent_budget import (
    PersistentBudgetManager
)

from agent.budget_manager import (
    BudgetExceededError
)


# Create a fresh testing workspace

Path("generated_projects").mkdir(exist_ok=True)

workspace = Path(
    tempfile.mkdtemp(
        prefix="persistent_integration_",
        dir="generated_projects"
    )
)

ledger_path = workspace / "budget_ledger.json"


# Simulated API usage

class MockUsage:

    def model_dump(self):

        return {
            "prompt_tokens": 4000,
            "completion_tokens": 2000,
            "prompt_cache_hit_tokens": 1000,
            "prompt_cache_miss_tokens": 3000
        }


# Test 1: Initialize persistent pipeline

print("========== PERSISTENT PIPELINE ==========")

pipeline = ProjectPipeline(
    output_directory=workspace / "session_one",
    api_key="mock-test-key",
    budget=1.0,
    ledger_path=ledger_path
)

assert isinstance(
    pipeline.budget,
    PersistentBudgetManager
)

assert ledger_path.is_file()

print("Persistent pipeline initialization: PASSED")


# Test 2: Verify shared budget identity

assert (
    pipeline.planner.llm.budget
    is pipeline.budget
)

assert (
    pipeline.agent.llm.budget
    is pipeline.budget
)

print("Shared persistent budget: PASSED")


# Test 3: Simulate planner spending

print("\n========== PLANNER SPENDING ==========")

pipeline.planner.llm.budget.record_usage(
    MockUsage()
)

planner_cost = pipeline.budget.total_cost

assert planner_cost > 0

assert pipeline.budget.request_count == 1

print("Planner spending recorded: PASSED")


# Test 4: Simulate coding agent spending

print("\n========== AGENT SPENDING ==========")

pipeline.agent.llm.budget.record_usage(
    MockUsage()
)

assert math.isclose(
    pipeline.budget.total_cost,
    planner_cost * 2
)

assert pipeline.budget.request_count == 2

previous_cost = pipeline.budget.total_cost

print("Agent spending recorded: PASSED")

print(json.dumps(
    pipeline.budget.get_summary(),
    indent=2
))


# Test 5: Simulate restarting the application

print("\n========== NEW APPLICATION SESSION ==========")

restored_pipeline = ProjectPipeline(
    output_directory=workspace / "session_two",
    api_key="mock-test-key",
    budget=1.0,
    ledger_path=ledger_path
)

assert math.isclose(
    restored_pipeline.budget.total_cost,
    previous_cost
)

assert restored_pipeline.budget.request_count == 2

assert (
    restored_pipeline.planner.llm.budget
    is restored_pipeline.budget
)

assert (
    restored_pipeline.agent.llm.budget
    is restored_pipeline.budget
)

print("Cross-session budget restoration: PASSED")


# Test 6: Record usage in the new session

restored_pipeline.agent.llm.budget.record_usage(
    MockUsage()
)

assert math.isclose(
    restored_pipeline.budget.total_cost,
    planner_cost * 3
)

assert restored_pipeline.budget.request_count == 3

print("Cross-session cumulative spending: PASSED")


# Test 7: Verify budget enforcement

print("\n========== BUDGET ENFORCEMENT ==========")

try:

    restored_pipeline.agent.llm.budget.check_budget(
        messages=[
            {
                "role": "user",
                "content": "Generate a project."
            }
        ],
        max_tokens=1000000
    )

except BudgetExceededError:

    print("Shared budget enforcement: PASSED")

else:

    raise AssertionError(
        "Oversized request was not blocked"
    )


# Test 8: Verify automatic persistent budget creation

print("\n========== DEFAULT PERSISTENT BUDGET ==========")

default_pipeline = ProjectPipeline(
    output_directory=workspace / "default_session",
    api_key="mock-test-key",
    budget=0.10
)

default_ledger = (
    default_pipeline.reports_directory
    / "budget_ledger.json"
)

assert isinstance(
    default_pipeline.budget,
    PersistentBudgetManager
)

assert default_ledger.is_file()

print("Automatic persistent ledger creation: PASSED")


# Test 9: Verify fresh project budget

assert default_pipeline.budget.total_cost == 0

assert default_pipeline.budget.request_count == 0

assert math.isclose(
    default_pipeline.budget.get_summary()[
        "remaining_budget_usd"
    ],
    0.10
)

print("Fresh project budget: PASSED")


# Test 10: Verify shared default budget

assert (
    default_pipeline.planner.llm.budget
    is default_pipeline.budget
)

assert (
    default_pipeline.agent.llm.budget
    is default_pipeline.budget
)

print("Default shared budget identity: PASSED")


# Test 11: Verify automatic ledger persistence

default_pipeline.budget.record_usage(
    MockUsage()
)

saved_ledger = json.loads(
    default_ledger.read_text(encoding="utf-8")
)

assert saved_ledger["request_count"] == 1

assert math.isclose(
    saved_ledger["total_cost_usd"],
    planner_cost
)

print("Automatic ledger spending persistence: PASSED")


# Test 12: Verify independent project budgets

assert math.isclose(
    default_pipeline.budget.total_cost,
    planner_cost
)

assert math.isclose(
    restored_pipeline.budget.total_cost,
    planner_cost * 3
)

assert default_pipeline.budget.request_count == 1

assert restored_pipeline.budget.request_count == 3

assert default_ledger.resolve() != ledger_path.resolve()

print("Independent project budgets: PASSED")


# Final summary

print("\n========== FINAL BUDGET SUMMARY ==========")

print(json.dumps(
    restored_pipeline.budget.get_summary(),
    indent=2
))

print("\nAll persistent budget integration tests passed!")

print("Actual API cost: $0.00")
