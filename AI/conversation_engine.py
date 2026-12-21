"""Conversation orchestration for ULTRON."""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from AI.context_manager import ContextManager
from AI.prompt_builder import PromptBuilder
from AI.response_handler import ResponseHandler
from AI.ai_router import AIRouter


class ConversationEngine:
    def __init__(
        self,
        router: Optional[AIRouter] = None,
        context_manager: Optional[ContextManager] = None,
        prompt_builder: Optional[PromptBuilder] = None,
        response_handler: Optional[ResponseHandler] = None,
    ) -> None:
        self.router = router or AIRouter()
        self.context = context_manager or ContextManager()
        self.prompt_builder = prompt_builder or PromptBuilder()
        self.response_handler = response_handler or ResponseHandler()

    @staticmethod
    def create_session_id() -> str:
        return str(uuid.uuid4())

    @staticmethod
    def _message_to_dict(message: Any) -> Optional[Dict[str, str]]:
        if isinstance(message, dict):
            role = message.get("role")
            content = message.get("content")
        else:
            role = getattr(message, "role", None)
            content = getattr(message, "content", None)

        if role is None or content is None:
            return None

        role = str(role).strip().lower()
        content = str(content)

        if role not in {"system", "user", "assistant"} or not content.strip():
            return None

        return {"role": role, "content": content}

    def _get_history(self, session_id: str) -> List[Dict[str, str]]:
        stored = self.context.get_messages(session_id) or []
        history = []

        for item in stored:
            converted = self._message_to_dict(item)
            if converted:
                history.append(converted)

        return history

    def _build_messages(
        self,
        user_message: str,
        history: List[Dict[str, str]],
        language: str,
        response_style: str,
        extra_instructions: Optional[str],
        max_tokens: int,
        context_budget: int = 4096,
    ) -> List[Dict[str, str]]:
        built = self.prompt_builder.build(
            user_message=user_message,
            history=history,
            language=language,
            response_style=response_style,
            extra_instructions=extra_instructions,
            max_tokens=max_tokens,
            context_budget=context_budget,
        )

        if isinstance(built, list):
            messages = []
            for item in built:
                converted = self._message_to_dict(item)
                if converted:
                    messages.append(converted)
            if messages:
                return messages

        if isinstance(built, dict):
            possible_messages = built.get("messages")
            if isinstance(possible_messages, list):
                messages = []
                for item in possible_messages:
                    converted = self._message_to_dict(item)
                    if converted:
                        messages.append(converted)
                if messages:
                    return messages

        raise RuntimeError(
            "PromptBuilder.build() did not return a usable list of chat messages."
        )

    def send_message(
        self,
        user_message: str,
        session_id: Optional[str] = None,
        language: str = "en",
        response_style: str = "normal",
        extra_instructions: Optional[str] = None,
        max_tokens: int = 512,
        temperature: float = 0.7,
    ):
        session_id = session_id or self.create_session_id()
        user_message = str(user_message).strip()

        if not user_message:
            return self.response_handler.create_error_response(
                "The user message cannot be empty.",
                metadata={"session_id": session_id, "language": language},
            )

        try:
            history = self._get_history(session_id)

            messages = self._build_messages(
                user_message=user_message,
                history=history,
                language=language,
                response_style=response_style,
                extra_instructions=extra_instructions,
                max_tokens=max_tokens,
            )

            answer = self.router.generate(
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            provider = getattr(self.router, "last_provider", "unknown")

            self.context.add_message(
                session_id,
                "user",
                user_message,
            )
            self.context.add_message(
                session_id,
                "assistant",
                answer,
            )

            return self.response_handler.create_response(
                text=answer,
                provider=provider,
                model="configured",
                metadata={
                    "session_id": session_id,
                    "language": language,
                },
            )

        except Exception as exc:
            return self.response_handler.create_error_response(
                error=str(exc),
                metadata={
                    "session_id": session_id,
                    "language": language,
                },
            )

    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        return self._get_history(session_id)

    def clear_session(self, session_id: str) -> None:
        self.context.clear_session(session_id)

    def clear_all_sessions(self) -> None:
        self.context.delete_all_sessions()
