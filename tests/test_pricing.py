import pytest
from src.pricing import estimate_tokens_from_text, calculate_cost, get_price


def test_estimate_tokens():
    assert estimate_tokens_from_text("") == 0
    assert estimate_tokens_from_text("hello") >= 1
    assert estimate_tokens_from_text("a" * 400) == 100


def test_get_price_known():
    inp, out = get_price("gpt-4o")
    assert inp == 2.50
    assert out == 10.00


def test_get_price_unknown_falls_back():
    inp, out = get_price("totally-unknown-model-xyz")
    assert inp == 2.00
    assert out == 8.00


def test_calculate_cost():
    # 1M input + 1M output on gpt-4o = 2.5 + 10 = 12.5
    cost = calculate_cost(1_000_000, 1_000_000, "gpt-4o")
    assert abs(cost - 12.5) < 0.001
