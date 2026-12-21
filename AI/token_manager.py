"""Token estimation and context budget management for ULTRON."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TokenBudget:
    total: int
    system: int
    history: int
    user: int
    response: int

    def validate(self):
        values = (
            self.total,
            self.system,
            self.history,
            self.user,
            self.response,
        )
        if any(value < 0 for value in values):
            raise ValueError("Token budgets cannot be negative.")
        if sum(values[1:]) > self.total:
            raise ValueError("Allocated token budgets exceed total.")
        return True


class TokenManager:
    """Provides conservative token estimates and text budget limits.

    The default estimator is approximate. A provider-specific tokenizer
    can be injected later for more accurate counts.
    """

    def __init__(self, default_budget=4096, chars_per_token=4):
        if default_budget <= 0:
            raise ValueError("default_budget must be positive.")
        if chars_per_token <= 0:
            raise ValueError("chars_per_token must be positive.")

        self.default_budget = int(default_budget)
        self.chars_per_token = int(chars_per_token)

    def estimate_tokens(self, text):
        if not isinstance(text, str):
            raise TypeError("text must be a string.")
        if not text:
            return 0
        return max(1, (len(text) + self.chars_per_token - 1)
                   // self.chars_per_token)

    def estimate_messages(self, messages):
        total = 0
        for message in messages:
            if isinstance(message, dict):
                content = message.get("content", "")
                role = message.get("role", "")
            else:
                content = getattr(message, "content", "")
                role = getattr(message, "role", "")
            total += self.estimate_tokens(str(role))
            total += self.estimate_tokens(str(content))
            total += 4
        return total

    def truncate_to_budget(self, text, token_budget):
        if token_budget < 0:
            raise ValueError("token_budget cannot be negative.")
        if token_budget == 0:
            return ""
        max_chars = token_budget * self.chars_per_token
        if len(text) <= max_chars:
            return text
        return text[:max_chars]

    def create_budget(
        self,
        total=None,
        system_ratio=0.25,
        history_ratio=0.35,
        user_ratio=0.10,
        response_ratio=0.30,
    ):
        total = int(total or self.default_budget)
        ratios = (
            system_ratio,
            history_ratio,
            user_ratio,
            response_ratio,
        )

        if total <= 0 or any(r < 0 for r in ratios):
            raise ValueError("Invalid token budget.")
        if abs(sum(ratios) - 1.0) > 0.001:
            raise ValueError("Budget ratios must add up to 1.")

        system = int(total * system_ratio)
        history = int(total * history_ratio)
        user = int(total * user_ratio)
        response = total - system - history - user

        budget = TokenBudget(
            total=total,
            system=system,
            history=history,
            user=user,
            response=response,
        )
        budget.validate()
        return budget
