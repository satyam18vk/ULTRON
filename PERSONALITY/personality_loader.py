"""Personality loader for ULTRON."""

from PERSONALITY.personality import build_personality_prompt


class PersonalityLoader:
    """Loads ULTRON personality instructions."""

    def load(self, language="en", response_style="normal"):
        return build_personality_prompt(
            language=language,
            response_style=response_style,
        )
