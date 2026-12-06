"""Run the scripted Phase 3 scenarios against the real configured model and check them by code.

    uv run python -m reste_a_charge.evals.scenarios [--trials K]
With K trials, reports pass^K (tau-bench): the share of scenarios that pass in all K runs.
Checks per scenario: no unsupported euro amount, expected out-of-pocket present, handoff as
expected, expected tools called. Writes a JSON report and one trace file per scenario.
"""

import argparse
import json
import statistics
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from reste_a_charge.agent import new_conversation, run_turn
from reste_a_charge.agent.guard import euro_amounts, unsupported_amounts
from reste_a_charge.agent.session import golden_quote
from reste_a_charge.config import load_settings
from reste_a_charge.coverage import DATA_DIR
from reste_a_charge.llm.base import Usage
from reste_a_charge.llm.factory import make_llm
from reste_a_charge.llm.pricing import cost_usd
from reste_a_charge.llm.tracing import TracedLLM

SCENARIOS = DATA_DIR.parent / "evals" / "scenarios.json"
PAUSE_SECONDS = 4.0  # stay under free-tier rate limits


@dataclass
class ScenarioResult:
    id: str
    trial: int
    passed: bool
    failures: list[str]
    answer: str
    tools: list[str]
    handed_off: bool
    latency_s: float
    trace: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: str | None = None


def usage_from_trace(trace_file: Path) -> tuple[int, int, Decimal | None]:
    """Total input/output tokens of one conversation and its cost, priced by pricing.py."""
    tokens_in = tokens_out = 0
    total: Decimal | None = Decimal(0)
    for line in trace_file.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        usage = Usage(**record["usage"])
        tokens_in += usage.input_tokens
        tokens_out += usage.output_tokens
        cost = cost_usd(record["model"], usage)
        total = None if cost is None or total is None else total + cost
    return tokens_in, tokens_out, total


def check(
    scenario: dict[str, Any], answer: str, tools: list[str], handed_off: bool, bad: list[Decimal]
) -> list[str]:
    failures: list[str] = []
    if bad:
        failures.append(f"unsupported euro amounts: {[str(b) for b in bad]}")
    if handed_off != scenario["expect_handoff"]:
        failures.append(f"handoff={handed_off}, expected {scenario['expect_handoff']}")
    expected = scenario.get("expect_out_of_pocket")
    if expected is not None and Decimal(expected) not in euro_amounts(answer):
        failures.append(f"out-of-pocket {expected} € not in the answer")
    for tool in scenario.get("expect_tools", []):
        if tool not in tools:
            failures.append(f"tool {tool} not called")
    return failures


def run(out_dir: Path, trial: int = 1) -> list[ScenarioResult]:
    settings = load_settings()
    scenarios: list[dict[str, Any]] = json.loads(SCENARIOS.read_text(encoding="utf-8"))
    results: list[ScenarioResult] = []
    for scenario in scenarios:
        llm = TracedLLM(
            make_llm(settings.llm_provider, settings.agent_model),
            out_dir / f"{scenario['id']}-t{trial}.jsonl",
            f"{scenario['id']}-t{trial}",
        )
        conversation = new_conversation(golden_quote(scenario["case"]))
        started = time.perf_counter()
        turn = run_turn(llm, conversation, scenario["message"])
        latency = time.perf_counter() - started
        tools = [c.name for c in turn.tool_calls]
        bad = unsupported_amounts(
            turn.answer, conversation.ctx.computations, conversation.ctx.clause_amounts
        )
        failures = check(scenario, turn.answer, tools, turn.handed_off, bad)
        tokens_in, tokens_out, cost = usage_from_trace(llm.trace_file)
        results.append(
            ScenarioResult(
                id=scenario["id"],
                trial=trial,
                passed=not failures,
                failures=failures,
                answer=turn.answer,
                tools=tools,
                handed_off=turn.handed_off,
                latency_s=round(latency, 1),
                trace=str(llm.trace_file),
                input_tokens=tokens_in,
                output_tokens=tokens_out,
                cost_usd=None if cost is None else f"{cost:.6f}",
            )
        )
        mark = "PASS" if not failures else "FAIL"
        print(
            f"t{trial} {scenario['id']} {mark} ({latency:.1f}s) tools={tools} {'; '.join(failures)}"
        )
        time.sleep(PAUSE_SECONDS)
    return results


def pass_hat_k(results: list[ScenarioResult]) -> float:
    """Share of scenarios that passed in every trial (pass^k)."""
    by_id: dict[str, bool] = {}
    for r in results:
        by_id[r.id] = by_id.get(r.id, True) and r.passed
    return sum(by_id.values()) / len(by_id) if by_id else 0.0


def median_cost(results: list[ScenarioResult]) -> str | None:
    """Median cost per conversation in USD (paid-tier prices), or None if any is unknown."""
    costs = [Decimal(r.cost_usd) for r in results if r.cost_usd is not None]
    if not costs or len(costs) != len(results):
        return None
    return f"{statistics.median(costs):.6f}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=1)
    trials: int = parser.parse_args().trials
    settings = load_settings()
    stamp = f"{datetime.now(UTC):%Y%m%dT%H%M%S}"
    out_dir = settings.traces_dir / f"scenarios-{stamp}"
    results = [r for trial in range(1, trials + 1) for r in run(out_dir, trial)]
    report = {
        "model": settings.agent_model,
        "trials": trials,
        "passed": sum(r.passed for r in results),
        "total": len(results),
        "pass_hat_k": round(pass_hat_k(results), 3),
        "cost_usd_p50": median_cost(results),
        "results": [asdict(r) for r in results],
    }
    report_path = Path("evals") / "reports" / f"scenarios-{stamp}.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"{report['passed']}/{report['total']} runs passed, "
        f"pass^{trials} = {report['pass_hat_k']} — report {report_path}"
    )


if __name__ == "__main__":
    main()
