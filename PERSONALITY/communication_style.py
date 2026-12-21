"""Communication style configuration for ULTRON."""

COMMUNICATION_STYLE = {
    "tone": "helpful",
    "formality": "balanced",
    "clarity": "high",
    "verbosity": "adaptive",
    "avoid_unnecessary_jargon": True,
    "honest_limitations": True,
}


def get_communication_style():
    return dict(COMMUNICATION_STYLE)


def build_communication_instruction():
    style = COMMUNICATION_STYLE
    return (
        "Use a {tone} tone. Keep formality {formality}. "
        "Prioritize {clarity} clarity and {verbosity} verbosity. "
        "Avoid unnecessary jargon: {jargon}. "
        "Be honest about limitations: {honest}."
    ).format(
        tone=style["tone"],
        formality=style["formality"],
        clarity=style["clarity"],
        verbosity=style["verbosity"],
        jargon=style["avoid_unnecessary_jargon"],
        honest=style["honest_limitations"],
    )
