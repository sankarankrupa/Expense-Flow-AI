from datetime import date


def today() -> date:
    """Current date. Overridden in tests through FastAPI dependency overrides."""
    return date.today()
