
import json
import math
import tempfile

from pathlib import Path

from agent.persistent_budget import (
    PersistentBudgetManager
)

from agent.budget_manager import (
    BudgetExceededError
)


# Create a temporary ledger

Path("generated_projects").mkdir(exist_ok=True)

workspace = Path(
    tempfile.mkdtemp(
        prefix="persistent_budget_test_",
        dir="generated_projects"
    )
)

ledger_path = workspace / "budget_ledger.json"


# Simulate DeepSeek API usage

class MockUsage:

    def model_dump(self):

        return {
            "prompt_tokens": 4000,
            "completion_tokens": 2000,
            "prompt_cache_hit_tokens": 1000,
            "prompt_cache_miss_tokens": 3000
        }


# Test 1: Create a new budget ledger

print("========== CREATE BUDGET LEDGER ==========")

budget = PersistentBudgetManager(
    ledger_path=ledger_path,
    budget=1.0
)

assert ledger_path.is_file()
assert budget.total_cost == 0

print("Ledger creation: PASSED")


# Test 2: Record simulated API usage

print("\n========== RECORD API USAGE ==========")

cost = budget.record_usage(
    MockUsage()
)

assert cost > 0
assert budget.request_count == 1

previous_cost = budget.total_cost

print(json.dumps(
    budget.get_summary(),
    indent=2
))

print("Usage persistence: PASSED")


# Test 3: Simulate restarting the application

print("\n========== APPLICATION RESTART ==========")

restored_budget = PersistentBudgetManager(
    ledger_path=ledger_path,
    budget=1.0
)

assert math.isclose(
    restored_budget.total_cost,
    previous_cost
)

assert restored_budget.request_count == 1

assert restored_budget.total_input_tokens == 4000

assert restored_budget.total_output_tokens == 2000

print("Budget restoration: PASSED")


# Test 4: Record additional usage

print("\n========== CUMULATIVE SPENDING ==========")

restored_budget.record_usage(
    MockUsage()
)

assert math.isclose(
    restored_budget.total_cost,
    previous_cost * 2
)

assert restored_budget.request_count == 2

assert restored_budget.total_input_tokens == 8000

assert restored_budget.total_output_tokens == 4000

print("Cumulative spending: PASSED")


# Test 5: Prevent an oversized API request

print("\n========== BUDGET ENFORCEMENT ==========")

try:

    restored_budget.check_budget(
        messages=[
            {
                "role": "user",
                "content": "Generate a large project."
            }
        ],
        max_tokens=1000000
    )

except BudgetExceededError:

    print("Oversized request blocked: PASSED")

else:

    raise AssertionError(
        "Budget enforcement failed"
    )


# Test 6: Prevent silent budget increases

print("\n========== BUDGET LIMIT PRESERVATION ==========")

increased_budget = PersistentBudgetManager(
    ledger_path=ledger_path,
    budget=5.0
)

assert increased_budget.budget == 1.0

print("Original budget limit preserved: PASSED")


# Test 7: Inspect saved ledger

print("\n========== SAVED LEDGER ==========")

data = json.loads(
    ledger_path.read_text(
        encoding="utf-8"
    )
)

print(json.dumps(
    data,
    indent=2
))

assert data["request_count"] == 2

assert math.isclose(
    data["total_cost_usd"],
    previous_cost * 2
)

print("Ledger data verification: PASSED")


# Test 8: Detect corrupted ledger

print("\n========== CORRUPTED LEDGER ==========")

ledger_path.write_text(
    "invalid JSON",
    encoding="utf-8"
)

try:

    PersistentBudgetManager(
        ledger_path=ledger_path,
        budget=1.0
    )

except RuntimeError:

    print("Corrupted ledger detection: PASSED")

else:

    raise AssertionError(
        "Corrupted ledger was accepted"
    )


print("\nAll persistent budget tests passed!")

print("Actual API cost: $0.00")
