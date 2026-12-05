"""Chat with the agent in the terminal about a synthetic quote.

uv run python -m reste_a_charge.agent.cli --case D08
"""

import argparse
from datetime import UTC, datetime

from reste_a_charge.agent.loop import run_turn
from reste_a_charge.agent.session import golden_quote, new_conversation
from reste_a_charge.config import load_settings
from reste_a_charge.llm.factory import make_llm
from reste_a_charge.llm.tracing import TracedLLM


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", default="D08", help="golden case whose quote to load (e.g. D08)")
    args = parser.parse_args()

    settings = load_settings()
    conversation_id = f"cli-{args.case}-{datetime.now(UTC):%Y%m%dT%H%M%S}"
    llm = TracedLLM(
        make_llm(settings.llm_provider, settings.agent_model),
        settings.traces_dir / f"{conversation_id}.jsonl",
        conversation_id,
    )
    conversation = new_conversation(golden_quote(args.case))
    print(f"Quote {args.case} loaded. Ask a question (empty line to quit).")
    while question := input("> ").strip():
        turn = run_turn(llm, conversation, question)
        print(turn.answer)
        tools = ", ".join(c.name for c in turn.tool_calls) or "none"
        handoff = f" | HANDOFF: {turn.handoff_reason}" if turn.handed_off else ""
        print(f"  [tools: {tools}{handoff}]")
    print(f"Trace: {llm.trace_file}")


if __name__ == "__main__":
    main()
