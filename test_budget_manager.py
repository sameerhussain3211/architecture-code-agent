
import json

from agent.budget_manager import (
    BudgetManager,
    BudgetExceededError
)


class MockUsage:

    def model_dump(self):
        return {
            "prompt_tokens": 3904,
            "completion_tokens": 2544,
            "prompt_cache_hit_tokens": 0,
            "prompt_cache_miss_tokens": 3904
        }


budget = BudgetManager(budget=1.0)

# Test cost calculation
budget.record_usage(MockUsage())

print("\n========== BUDGET SUMMARY ==========")

print(json.dumps(budget.get_summary(), indent=2))

# Test a normal request
print("\nTesting normal request...")

budget.check_budget(
    messages=[
        {"role": "user", "content": "Generate a Python file"}
    ],
    max_tokens=1000
)

print("Normal request allowed!")

# Test a request that exceeds the budget
print("\nTesting budget protection...")

try:
    budget.check_budget(
        messages=[
            {"role": "user", "content": "Generate code"}
        ],
        max_tokens=300000
    )

    print("ERROR: Budget protection failed!")

except BudgetExceededError as error:
    print("Budget protection successful!")
    print(error)
