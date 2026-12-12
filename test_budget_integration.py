
import json

from agent.llm_client import DeepSeekClient
from agent.budget_manager import (
    BudgetManager,
    BudgetExceededError
)


# Create a shared budget
budget = BudgetManager(budget=1.0)

# Connect budget manager to DeepSeek
llm = DeepSeekClient(budget_manager=budget)

print("Sending first request...")

response = llm.chat(
    messages=[
        {
            "role": "user",
            "content": "Say hello in five words."
        }
    ],
    max_tokens=100
)

print("\nDeepSeek response:")
print(response.choices[0].message.content)

print("\nSending second request...")

response = llm.chat(
    messages=[
        {
            "role": "user",
            "content": "What is Python? Answer in one sentence."
        }
    ],
    max_tokens=100
)

print("\nDeepSeek response:")
print(response.choices[0].message.content)

print("\n========== BUDGET SUMMARY ==========")

print(json.dumps(budget.get_summary(), indent=2))

# Verify that an excessive request is blocked
print("\nTesting API budget protection...")

try:
    llm.chat(
        messages=[
            {
                "role": "user",
                "content": "Generate a large software project."
            }
        ],
        max_tokens=300000
    )

    print("ERROR: Budget protection failed!")

except BudgetExceededError as error:
    print("Budget protection successful!")
    print(error)