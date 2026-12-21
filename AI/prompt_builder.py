"""Structured prompt construction for ULTRON."""

import logging

from PERSONALITY.personality import build_personality_prompt
from AI.token_manager import TokenManager

logger = logging.getLogger("ULTRON.ai")


class PromptBuilder:
    """Builds model-ready messages from identity and conversation context."""

    def __init__(self, token_manager=None):
        self.token_manager = token_manager or TokenManager()

    def build(
        self,
        user_message,
        history=None,
        language="en",
        response_style="normal",
        extra_instructions=None,
        max_tokens=4096,
        context_budget=None,
    ):
        if not isinstance(user_message, str) or not user_message.strip():
            raise ValueError("User message cannot be empty.")

        if max_tokens <= 0:
            raise ValueError("max_tokens must be positive.")

        if context_budget is not None and context_budget <= 0:
            raise ValueError("context_budget must be positive.")

        system_prompt = build_personality_prompt(
            language=language,
            response_style=response_style,
        )

        if extra_instructions:
            if not isinstance(extra_instructions, str):
                raise TypeError("extra_instructions must be text.")
            system_prompt += "\n\nAdditional instructions:\n"
            system_prompt += extra_instructions.strip()

        if context_budget is not None:
            input_budget = int(context_budget)
        else:
            response_reserve = max(128, int(max_tokens * 0.25))
            input_budget = max(1, max_tokens - response_reserve)

        system_budget = max(1, int(input_budget * 0.45))
        history_budget = max(0, int(input_budget * 0.35))
        user_budget = max(1, input_budget - system_budget - history_budget)

        system_prompt = self.token_manager.truncate_to_budget(
            system_prompt,
            system_budget,
        )

        user_message = self.token_manager.truncate_to_budget(
            user_message.strip(),
            user_budget,
        )

        messages = [{"role": "system", "content": system_prompt}]

        history = list(history or [])
        selected_history = []

        used = self.token_manager.estimate_tokens(system_prompt)
        used += self.token_manager.estimate_tokens(user_message)

        for item in reversed(history):
            if isinstance(item, dict):
                role = item.get("role")
                content = item.get("content")
            else:
                role = getattr(item, "role", None)
                content = getattr(item, "content", None)

            if role not in ("user", "assistant"):
                continue
            if not isinstance(content, str):
                continue

            cost = self.token_manager.estimate_tokens(content) + 4
            if used + cost > input_budget:
                omitted = len(history) - len(selected_history)
                if omitted > 0:
                    logger.debug(
                        "Omitted %d older history message(s) due to context budget.",
                        omitted,
                    )
                break

            selected_history.append({
                "role": role,
                "content": content,
            })
            used += cost

        selected_history.reverse()
        messages.extend(selected_history)
        messages.append({
            "role": "user",
            "content": user_message,
        })

        return messages

    def build_system_prompt(self, language="en", response_style="normal"):
        return build_personality_prompt(
            language=language,
            response_style=response_style,
        )
