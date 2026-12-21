"""Language normalization for English and Hindi."""
SUPPORTED={"en","hi"}
def normalize_language(value):
    value=str(value or "en").lower()
    return "hi" if value.startswith("hi") else "en"
