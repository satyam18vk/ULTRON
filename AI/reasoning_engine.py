"""Task-oriented reasoning interface built on the ULTRON conversation engine."""

from __future__ import annotations

from typing import Any, Dict, Optional

from AI.conversation_engine import ConversationEngine
from AI.response_handler import ResponseHandler


class ReasoningEngine:
    def __init__(
        self,
        conversation_engine: Optional[ConversationEngine] = None,
        response_handler: Optional[ResponseHandler] = None,
    ) -> None:
        self.conversation = conversation_engine or ConversationEngine()
        self.response_handler = response_handler or ResponseHandler()

    def run(
        self,
        task: str,
        session_id: Optional[str] = None,
        language: str = "en",
        instructions: Optional[str] = None,
        max_tokens: int = 512,
    ):
        task = str(task).strip()

        if not task:
            return self.response_handler.create_error_response(
                "A task must be provided.",
                metadata={
                    "session_id": session_id,
                    "language": language,
                    "operation": "reasoning",
                },
            )

        result = self.conversation.send_message(
            user_message=task,
            session_id=session_id,
            language=language,
            response_style="reasoning",
            extra_instructions=instructions,
            max_tokens=max_tokens,
        )

        metadata: Dict[str, Any] = dict(
            getattr(result, "metadata", {}) or {}
        )
        metadata["operation"] = "reasoning"

        # Preserve the original response and add task metadata.
        result.metadata = metadata
        return result

    def explain(
        self,
        question: str,
        session_id: Optional[str] = None,
        language: str = "en",
        max_tokens: int = 512,
    ):
        instruction = (
            "Explain the answer clearly and step by step. "
            "Use accurate information and state uncertainty when necessary."
        )

        return self.run(
            task=question,
            session_id=session_id,
            language=language,
            instructions=instruction,
            max_tokens=max_tokens,
        )

    def summarize(
        self,
        content: str,
        session_id: Optional[str] = None,
        language: str = "en",
        max_tokens: int = 512,
    ):
        instruction = (
            "Summarize the supplied content accurately. "
            "Keep the important facts and do not invent details."
        )

        return self.run(
            task=content,
            session_id=session_id,
            language=language,
            instructions=instruction,
            max_tokens=max_tokens,
        )
