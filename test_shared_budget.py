
import json

from agent.budget_manager import BudgetManager
from agent.planner import ArchitecturePlanner
from agent.agent import CodingAgent


# One budget shared by both components
budget = BudgetManager(budget=1.0)

planner = ArchitecturePlanner(
    budget_manager=budget
)

agent = CodingAgent(
    workspace="generated_projects/shared_budget_test",
    budget_manager=budget
)

# Verify both components share the same budget
assert planner.llm.budget is budget
assert agent.llm.budget is budget

print("Shared budget successfully configured!")

# Small sample architecture to minimize API cost
architecture = """
Project: Simple Calculator

Functional requirements:
- Add two numbers.
- Subtract two numbers.
- Display the results.

Technology: Python.
"""

print("\n========== PLANNING PHASE ==========")

plan = planner.create_plan(
    architecture,
    "Create a minimal Python calculator. "
    "Keep the plan under 200 words."
)

print(plan)

print("\nCost after planning:")
print(f"${budget.total_cost:.6f}")

print("\n========== CODING PHASE ==========")

task = f"""
Implement a minimal calculator based on this plan:

{plan}

Create calculator.py with addition and subtraction
functions.

Include a simple demonstration that prints:
Addition: 15
Subtraction: 5

Execute calculator.py and verify the results.
"""

result = agent.run(task, max_steps=8)

print("\n========== AGENT RESPONSE ==========")
print(result)

print("\n========== SHARED BUDGET SUMMARY ==========")

print(json.dumps(
    budget.get_summary(),
    indent=2
))
