from agent.agent import CodingAgent

agent = CodingAgent(
    workspace="generated_projects/ai_agent_test"
)

task = """
Create a Python file named hello_agent.py.

The file should print:
Hello from the AI coding agent!

After creating the file, execute it.
Check the execution output and report whether it worked.
"""

result = agent.run(task)

print("\n========== FINAL AGENT RESPONSE ==========")
print(result)