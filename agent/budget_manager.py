import json


class BudgetExceededError(Exception):
    pass


class BudgetManager:

    def __init__(self, budget=1.0, initial_cost=0.0):
        self.budget = budget
        self.total_cost = initial_cost

        # Estimated prices per million tokens
        self.cache_hit_price = 0.044
        self.cache_miss_price = 1.32
        self.output_price = 3.96

        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_cache_hit_tokens = 0
        self.total_cache_miss_tokens = 0
        self.request_count = 0

    def calculate_cost(self, cache_hit, cache_miss, output):
        return (
            cache_hit * self.cache_hit_price
            + cache_miss * self.cache_miss_price
            + output * self.output_price
        ) / 1_000_000

    def record_usage(self, usage):

        if usage is None:
            raise RuntimeError("API usage information unavailable")

        data = usage.model_dump()

        input_tokens = data.get("prompt_tokens", 0)
        output_tokens = data.get("completion_tokens", 0)

        cache_hit = data.get("prompt_cache_hit_tokens") or 0
        cache_miss = input_tokens - cache_hit

        cost = self.calculate_cost(
            cache_hit,
            cache_miss,
            output_tokens
        )

        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        self.total_cache_hit_tokens += cache_hit
        self.total_cache_miss_tokens += cache_miss

        self.total_cost += cost
        self.request_count += 1

        print(f"\nRequest cost: ${cost:.6f}")
        print(f"Total cost: ${self.total_cost:.6f}")
        print(f"Remaining budget: ${self.remaining_budget():.6f}")

        return cost

    def remaining_budget(self):
        return max(0.0, self.budget - self.total_cost)

    def check_budget(self, messages, max_tokens, tools=None):

        payload = json.dumps(
    {
        "messages": messages,
        "tools": tools or []
    },
     default=lambda obj: obj.model_dump(),
     ensure_ascii=False,
     separators=(",", ":")
)

        # Conservative input token estimation
        estimated_input = len(payload.encode("utf-8")) + 1024

        estimated_cost = self.calculate_cost(
            cache_hit=0,
            cache_miss=estimated_input,
            output=max_tokens
        )

        if estimated_cost > self.remaining_budget():

            raise BudgetExceededError(
                f"Request may exceed the API budget. "
                f"Estimated maximum: ${estimated_cost:.6f}. "
                f"Remaining: ${self.remaining_budget():.6f}"
            )

    def get_summary(self):

        return {
            "requests": self.request_count,
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens,
            "total_tokens": (
                self.total_input_tokens
                + self.total_output_tokens
            ),
            "cache_hit_tokens": self.total_cache_hit_tokens,
            "cache_miss_tokens": self.total_cache_miss_tokens,
            "estimated_cost_usd": round(self.total_cost, 6),
            "remaining_budget_usd": round(
                self.remaining_budget(), 6
            )
        }
