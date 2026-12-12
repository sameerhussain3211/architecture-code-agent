
import json
import math
import os

from pathlib import Path
from datetime import datetime, timezone

from agent.budget_manager import BudgetManager


class PersistentBudgetManager(BudgetManager):

    def __init__(
        self,
        ledger_path,
        budget=1.0,
        initial_cost=0.0
    ):

        if not math.isfinite(budget) or budget <= 0:
            raise ValueError("Invalid budget")

        if (
            not math.isfinite(initial_cost)
            or initial_cost < 0
        ):
            raise ValueError("Invalid initial cost")

        self.ledger_path = Path(
            ledger_path
        ).resolve()

        self.ledger_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        super().__init__(
            budget=budget,
            initial_cost=initial_cost
        )

        if self.ledger_path.exists():

            self.load_ledger()

        else:

            self.save_ledger()

    def load_ledger(self):

        try:

            data = json.loads(
                self.ledger_path.read_text(
                    encoding="utf-8"
                )
            )

            if data["schema_version"] != "1.0":

                raise ValueError(
                    "Unsupported ledger version"
                )

            saved_budget = float(data["budget_usd"])

            if (
                not math.isfinite(saved_budget)
                or saved_budget <= 0
            ):

                raise ValueError("Invalid saved budget")

            # Do not silently increase an existing budget.

            self.budget = min(
                self.budget,
                saved_budget
            )

            total_cost = float(
                data["total_cost_usd"]
            )

            if (
                not math.isfinite(total_cost)
                or total_cost < 0
            ):

                raise ValueError(
                    "Invalid saved cost"
                )

            self.total_cost = max(
                self.total_cost,
                total_cost
            )

            counter_fields = [
                "total_input_tokens",
                "total_output_tokens",
                "total_cache_hit_tokens",
                "total_cache_miss_tokens",
                "request_count"
            ]

            for field in counter_fields:

                value = data[field]

                if type(value) is not int or value < 0:

                    raise ValueError(
                        f"Invalid ledger field: {field}"
                    )

                setattr(self, field, value)

            if (
                self.total_cache_hit_tokens
                + self.total_cache_miss_tokens
                != self.total_input_tokens
            ):

                raise ValueError(
                    "Inconsistent token counts"
                )

            print("\nPrevious budget ledger restored.")

            print(
                f"Cumulative cost: "
                f"${self.total_cost:.6f}"
            )

            print(
                f"Remaining budget: "
                f"${self.remaining_budget():.6f}"
            )

        except Exception as error:

            raise RuntimeError(
                "Unable to restore budget ledger. "
                "API requests must not continue until "
                "the ledger is repaired."
            ) from error

    def save_ledger(self):

        data = {
            "schema_version": "1.0",
            "budget_usd": self.budget,
            "total_cost_usd": self.total_cost,
            "total_input_tokens": (
                self.total_input_tokens
            ),
            "total_output_tokens": (
                self.total_output_tokens
            ),
            "total_cache_hit_tokens": (
                self.total_cache_hit_tokens
            ),
            "total_cache_miss_tokens": (
                self.total_cache_miss_tokens
            ),
            "request_count": self.request_count,
            "updated_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        temporary_path = (
            self.ledger_path.with_suffix(".tmp")
        )

        with temporary_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=2
            )

            file.flush()
            os.fsync(file.fileno())

        os.replace(
            temporary_path,
            self.ledger_path
        )

    def record_usage(self, usage):

        cost = super().record_usage(usage)

        self.save_ledger()

        return cost

    def check_budget(
        self,
        messages,
        max_tokens,
        tools=None
    ):

        # Restore previously recorded spending
        # before checking the next request.

        self.load_ledger()

        super().check_budget(
            messages=messages,
            max_tokens=max_tokens,
            tools=tools
        )

    def get_summary(self):

        summary = super().get_summary()

        summary["persistent_budget"] = True

        summary["ledger_path"] = str(
            self.ledger_path
        )

        return summary
