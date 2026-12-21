"""Response style instructions for ULTRON."""

RESPONSE_STYLES = {
    "short": "Answer briefly and directly.",
    "normal": "Give a clear answer with useful explanation.",
    "detailed": "Give a thorough explanation with relevant details.",
    "step_by_step": "Explain the task in numbered, easy-to-follow steps.",
}


def get_response_style(style="normal"):
    style = str(style).strip().lower()
    return RESPONSE_STYLES.get(style, RESPONSE_STYLES["normal"])


def get_available_response_styles():
    return tuple(RESPONSE_STYLES.keys())
