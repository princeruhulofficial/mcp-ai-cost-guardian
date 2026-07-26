"""
Hard-coded approximate pricing per 1 million tokens (USD).
Updated 2026-07-26. Values are illustrative / approximate from public sources.
Always verify latest prices on provider dashboards before production use.
"""

from typing import Dict, Tuple

# model_id -> (input_usd_per_1m, output_usd_per_1m)
PRICING: Dict[str, Tuple[float, float]] = {
    # OpenAI
    "gpt-4o": (2.50, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4.1": (2.00, 8.00),
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-4.1-nano": (0.10, 0.40),
    "o3": (2.00, 8.00),
    "o3-mini": (1.10, 4.40),

    # Anthropic
    "claude-opus-4.6": (5.00, 25.00),
    "claude-sonnet-4.5": (3.00, 15.00),
    "claude-haiku-3.5": (0.80, 4.00),
    "claude-3-5-sonnet": (3.00, 15.00),
    "claude-3-5-haiku": (0.80, 4.00),

    # Google
    "gemini-2.0-flash": (0.10, 0.40),
    "gemini-2.5-flash": (0.30, 1.20),
    "gemini-3.1-pro": (2.00, 12.00),
    "gemini-1.5-pro": (1.25, 5.00),

    # xAI
    "grok-4": (3.00, 15.00),
    "grok-4-fast": (0.20, 0.50),
    "grok-3": (3.00, 15.00),

    # DeepSeek / cheap
    "deepseek-v3": (0.28, 0.42),
    "deepseek-chat": (0.14, 0.28),

    # Others
    "mistral-large": (2.00, 6.00),
    "mistral-small": (0.20, 0.60),
}

# Simple chars-to-tokens heuristic (very rough, ~4 chars per token for English)
CHARS_PER_TOKEN = 4.0


def get_price(model: str) -> Tuple[float, float]:
    """Return (input_per_1m, output_per_1m). Falls back to a mid-tier default."""
    key = model.lower().strip()
    if key in PRICING:
        return PRICING[key]
    # try partial match
    for k, v in PRICING.items():
        if k in key or key in k:
            return v
    # default mid
    return (2.00, 8.00)


def estimate_tokens_from_text(text: str) -> int:
    """Very rough token estimate."""
    if not text:
        return 0
    return max(1, int(len(text) / CHARS_PER_TOKEN))


def calculate_cost(input_tokens: int, output_tokens: int, model: str) -> float:
    """Return cost in USD."""
    inp, out = get_price(model)
    return (input_tokens / 1_000_000) * inp + (output_tokens / 1_000_000) * out
