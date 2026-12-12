from agent.llm_client import DeepSeekClient

llm = DeepSeekClient()

messages = [
    {
        "role": "user",
        "content": "Explain in two sentences what an AI coding agent does."
    }
]

answer = llm.generate_response(messages)

print("\nDeepSeek says:\n")
print(answer)
