import json
from decimal import Decimal
from pathlib import Path

from reste_a_charge.evals.scenarios import (
    ScenarioResult,
    median_cost,
    pass_hat_k,
    usage_from_trace,
)


def _r(scenario: str, trial: int, passed: bool) -> ScenarioResult:
    return ScenarioResult(scenario, trial, passed, [], "", [], False, 0.0, "")


def test_pass_hat_k_needs_every_trial_to_pass() -> None:
    results = [_r("S1", 1, True), _r("S1", 2, True), _r("S2", 1, True), _r("S2", 2, False)]
    assert pass_hat_k(results) == 0.5


def test_pass_hat_k_empty() -> None:
    assert pass_hat_k([]) == 0.0


def test_usage_from_trace_sums_calls_and_prices_them(tmp_path: Path) -> None:
    record = {
        "model": "gemini-3.5-flash-lite",
        "usage": {"input_tokens": 1_000_000, "output_tokens": 0},
    }
    trace = tmp_path / "t.jsonl"
    trace.write_text(json.dumps(record) + "\n" + json.dumps(record) + "\n", encoding="utf-8")
    assert usage_from_trace(trace) == (2_000_000, 0, Decimal("0.60"))


def test_median_cost_unknown_when_a_price_is_missing() -> None:
    assert median_cost([_r("S1", 1, True)]) is None
