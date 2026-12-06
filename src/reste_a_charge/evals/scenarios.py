"""Run the scripted Phase 3 scenarios against the real configured model and check them by code.

    uv run python -m reste_a_charge.evals.scenarios
Checks per scenario: no unsupported euro amount, expected out-of-pocket present, handoff as
expected, expected tools called. Writes a JSON report and one trace file per scenario.
"""

import json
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
from reste_a_charge.llm.factory import make_llm
from reste_a_charge.llm.tracing import TracedLLM

SCENARIOS = DATA_DIR.parent / "evals" / "scenarios.json"
PAUSE_SECONDS = 4.0  # stay under free-tier rate limits


@dataclass
class ScenarioResult:
    id: str
    passed: bool
    failures: list[str]
    answer: str
    tools: list[str]
    handed_off: bool
    latency_s: float
    trace: str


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


def run(out_dir: Path) -> list[ScenarioResult]:
    settings = load_settings()
    scenarios: list[dict[str, Any]] = json.loads(SCENARIOS.read_text(encoding="utf-8"))
    results: list[ScenarioResult] = []
    for scenario in scenarios:
        llm = TracedLLM(
            make_llm(settings.llm_provider, settings.agent_model),
            out_dir / f"{scenario['id']}.jsonl",
            scenario["id"],
        )
        conversation = new_conversation(golden_quote(scenario["case"]))
        started = time.perf_counter()
        turn = run_turn(llm, conversation, scenario["message"])
        latency = time.perf_counter() - started
        tools = [c.name for c in turn.tool_calls]
        bad = unsupported_amounts(turn.answer, conversation.ctx.computations)
        failures = check(scenario, turn.answer, tools, turn.handed_off, bad)
        results.append(
            ScenarioResult(
                id=scenario["id"],
                passed=not failures,
                failures=failures,
                answer=turn.answer,
                tools=tools,
                handed_off=turn.handed_off,
                latency_s=round(latency, 1),
                trace=str(llm.trace_file),
            )
        )
        mark = "PASS" if not failures else "FAIL"
        print(f"{scenario['id']} {mark} ({latency:.1f}s) tools={tools} {'; '.join(failures)}")
        time.sleep(PAUSE_SECONDS)
    return results


def main() -> None:
    settings = load_settings()
    stamp = f"{datetime.now(UTC):%Y%m%dT%H%M%S}"
    out_dir = settings.traces_dir / f"scenarios-{stamp}"
    results = run(out_dir)
    report = {
        "model": settings.agent_model,
        "passed": sum(r.passed for r in results),
        "total": len(results),
        "results": [asdict(r) for r in results],
    }
    report_path = Path("evals") / "reports" / f"scenarios-{stamp}.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{report['passed']}/{report['total']} passed — report {report_path}")


if __name__ == "__main__":
    main()
