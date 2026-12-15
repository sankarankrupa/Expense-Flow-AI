from decimal import Decimal


def to_minor(amount: Decimal) -> int:
    """Rupees (at most 2 decimals) to integer paise, without float arithmetic."""
    return int((amount * 100).to_integral_value())


def to_major(minor: int) -> float:
    """Integer paise to a JSON number in rupees."""
    return minor / 100


def fmt(minor: int) -> str:
    """Human readable rupees with exactly 2 decimals, for error messages."""
    return f"{Decimal(minor) / 100:.2f}"
