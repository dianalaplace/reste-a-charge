"""Token prices, used to report the cost of each call.

Source: Anthropic model pricing table (USD per million tokens), checked 2026-12-05,
https://platform.claude.com/docs/en/about-claude/pricing . Update here only.
"""

from decimal import Decimal

from reste_a_charge.llm.base import Usage

PER_MILLION = Decimal(1_000_000)

# model -> (input, output, cache read) in USD per million tokens
PRICES_USD: dict[str, tuple[Decimal, Decimal, Decimal]] = {
    "claude-opus-5-5": (Decimal("4.00"), Decimal("20.00"), Decimal("0.20")),
    "claude-sonnet-5-5": (Decimal("2.00"), Decimal("10.00"), Decimal("0.10")),
    # Haiku cache-read price not in our source: assumed 10% of input like the others.
    "claude-haiku-5-5": (Decimal("0.10"), Decimal("0.50"), Decimal("0.01")),
}

# Writing to the 5-minute prompt cache costs 1.25x the input price.
CACHE_WRITE_MULTIPLIER = Decimal("1.25")


def cost_usd(model: str, usage: Usage) -> Decimal | None:
    """Cost of one call in USD, or None if the model has no known price."""
    prices = PRICES_USD.get(model)
    if prices is None:
        return None
    input_price, output_price, cache_read_price = prices
    total = (
        usage.input_tokens * input_price
        + usage.output_tokens * output_price
        + usage.cache_read_input_tokens * cache_read_price
        + usage.cache_creation_input_tokens * input_price * CACHE_WRITE_MULTIPLIER
    )
    return total / PER_MILLION
