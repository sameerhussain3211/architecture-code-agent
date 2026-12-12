
import os

from openai import OpenAI
from dotenv import load_dotenv
from agent.budget_manager import BudgetManager

load_dotenv()


class DeepSeekClient:

    def __init__(self, budget_manager=None, api_key=None):

        api_key = api_key or os.getenv("DEEPSEEK_API_KEY")

        if not api_key or not api_key.strip():
            raise ValueError("DEEPSEEK_API_KEY is missing")

        self.client = OpenAI(
            api_key=api_key.strip(),
            base_url="https://api.deepseek.com",
            max_retries=0,
            timeout=120.0
        )

        self.model = "deepseek-v4-pro"

        self.budget = (
            budget_manager
            if budget_manager is not None
            else BudgetManager()
        )

    def chat(
        self,
        messages,
        tools=None,
        max_tokens=5000,
        temperature=0.2,
        response_format=None
    ):

        # Check budget before sending request
        self.budget.check_budget(
            messages=messages,
            max_tokens=max_tokens,
            tools=tools
        )

        params = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "extra_body": {
                "thinking": {"type": "disabled"}
            }
        }

        # Enable tool calling when tools are provided
        if tools:
            params["tools"] = tools
            params["tool_choice"] = "auto"

        # Support structured JSON responses
        if response_format:
            params["response_format"] = response_format

        response = self.client.chat.completions.create(
            **params
        )

        # Record actual token usage
        self.budget.record_usage(response.usage)

        return response

    def generate_response(
        self,
        messages,
        temperature=0.2
    ):

        response = self.chat(
            messages=messages,
            max_tokens=1000,
            temperature=temperature
        )

        return response.choices[0].message.content
