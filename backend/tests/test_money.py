from decimal import Decimal

import pytest

from app.money import fmt, to_major, to_minor


@pytest.mark.parametrize(
    "value,expected",
    [("0.01", 1), ("1250.50", 125050), ("2000", 200000), ("19.99", 1999), ("9999999.99", 999999999)],
)
def test_to_minor_is_exact(value, expected):
    assert to_minor(Decimal(value)) == expected


def test_to_major():
    assert to_major(125050) == 1250.5


def test_fmt_always_two_decimals():
    assert fmt(200000) == "2000.00"
    assert fmt(5) == "0.05"
