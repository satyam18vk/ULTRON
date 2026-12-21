"""Personality prompt construction for ULTRON."""

from PERSONALITY.identity import get_introduction, get_identity
from PERSONALITY.behaviour import build_behaviour_instruction
from PERSONALITY.communication_style import (
    build_communication_instruction,
)
from PERSONALITY.response_style import get_response_style
from PERSONALITY.language_manager import get_language_name


def build_personality_prompt(language="en", response_style="normal"):
    language_name = get_language_name(language)
    identity = get_identity()

    creators = ", ".join(identity.get("creators") or ())
    sections = [
        "You are {0}, a modular AI assistant.".format(
            identity["name"]
        ),
        "Your purpose: {0}".format(identity["purpose"]),
        "Your creators and equal leaders are: {0}.".format(creators),
        "Respond in {0} unless the user requests another language.".format(
            language_name
        ),
        (
            "Use this introduction only when greeted or explicitly asked, "
            "and do not repeat it in ordinary follow-up answers: {0}"
        ).format(get_introduction(language)),
        build_behaviour_instruction(),
        build_communication_instruction(),
        get_response_style(response_style),
    ]

    return "\n\n".join(sections)
