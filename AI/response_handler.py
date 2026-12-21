"""AI output validation and response packaging for ULTRON."""

from COMMON.data_models import AIResponse


class ResponseHandler:
    """Validates model output without inventing replacement answers."""

    def __init__(self, max_response_characters=50000):
        if max_response_characters <= 0:
            raise ValueError("Maximum response size must be positive.")
        self.max_response_characters = max_response_characters

    def normalize_text(self, text):
        if not isinstance(text, str):
            raise TypeError("AI output must be text.")

        text = text.strip()

        if not text:
            raise ValueError("AI returned an empty response.")

        if len(text) > self.max_response_characters:
            raise ValueError("AI response exceeds the configured limit.")

        return text

    def create_response(
        self,
        text,
        provider="unknown",
        model="unknown",
        metadata=None,
    ):
        normalized = self.normalize_text(text)

        return AIResponse(
            text=normalized,
            provider=provider,
            model=model,
            success=True,
            metadata=dict(metadata or {}),
        )

    def create_error_response(
        self,
        error,
        provider="unknown",
        model="unknown",
        metadata=None,
    ):
        return AIResponse(
            text="",
            provider=provider,
            model=model,
            success=False,
            error=str(error),
            metadata=dict(metadata or {}),
        )

    def validate_response(self, response):
        if not isinstance(response, AIResponse):
            raise TypeError("Expected an AIResponse object.")

        if response.success:
            response.text = self.normalize_text(response.text)

        return response
