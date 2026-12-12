
import json
import math
import tempfile

from pathlib import Path

from agent.pipeline import ProjectPipeline
from agent.persistent_budget import PersistentBudgetManager
from agent.budget_manager import BudgetExceededError


class MockUsage:

    def model_dump(self):

        return {
            "prompt_tokens": 4000,
            "completion_tokens": 2000,
            "prompt_cache_hit_tokens": 1000,
            "prompt_cache_miss_tokens": 3000
        }


Path("generated_projects").mkdir(
    exist_ok=True
)

workspace = Path(
    tempfile.mkdtemp(
        prefix="project_budget_test_",
        dir="generated_projects"
    )
).resolve()


print("========== PROJECT BUDGET TEST ==========")


# Test 1: Initialize a fresh project budget

pipeline = ProjectPipeline(
    output_directory=workspace / "output",
    api_key="mock-test-key",
    budget=1.0
)

assert isinstance(
    pipeline.budget,
    PersistentBudgetManager
)

assert pipeline.budget.total_cost == 0.0

assert pipeline.budget.request_count == 0

assert pipeline.budget.remaining_budget() == 1.0

print("Fresh project budget: PASSED")


# Test 2: Verify project-specific ledger

ledger_path = (
    pipeline.reports_directory
    / "budget_ledger.json"
)

assert ledger_path.is_file()

print("Project-specific ledger: PASSED")


# Test 3: Verify shared budget

assert (
    pipeline.planner.llm.budget
    is pipeline.budget
)

assert (
    pipeline.agent.llm.budget
    is pipeline.budget
)

print("Shared planner and agent budget: PASSED")


# Test 4: Simulate planning cost

pipeline.planner.llm.budget.record_usage(
    MockUsage()
)

planning_cost = pipeline.budget.total_cost

assert planning_cost > 0

print("Planning cost recorded: PASSED")


# Test 5: Simulate generation cost

pipeline.agent.llm.budget.record_usage(
    MockUsage()
)

assert math.isclose(
    pipeline.budget.total_cost,
    planning_cost * 2
)

assert pipeline.budget.request_count == 2

print("Generation cost recorded: PASSED")


# Test 6: Restore project budget from ledger

restored_budget = PersistentBudgetManager(
    ledger_path=ledger_path,
    budget=1.0
)

assert math.isclose(
    restored_budget.total_cost,
    pipeline.budget.total_cost
)

assert restored_budget.request_count == 2

print("Project budget restoration: PASSED")


# Test 7: Verify budget enforcement

try:

    restored_budget.check_budget(
        messages=[
            {
                "role": "user",
                "content": "Generate source code."
            }
        ],
        max_tokens=1000000
    )

except BudgetExceededError:

    print("Budget enforcement: PASSED")

else:

    raise AssertionError(
        "Oversized request was not blocked."
    )


# Test 8: Verify saved ledger

ledger = json.loads(
    ledger_path.read_text(
        encoding="utf-8"
    )
)

assert ledger["budget_usd"] == 1.0

assert ledger["request_count"] == 2

assert math.isclose(
    ledger["total_cost_usd"],
    pipeline.budget.total_cost
)

print("Ledger verification: PASSED")


print("\n========== BUDGET SUMMARY ==========")

print(
    json.dumps(
        pipeline.budget.get_summary(),
        indent=2
    )
)

print("\nLedger saved at:")

print(ledger_path)

print("\nAll project budget tests passed!")

print("Actual API cost: $0.00")