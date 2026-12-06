"""Create a conversation for a quote, loading the coverage table and Sécu rules."""

import json
from typing import Any

from reste_a_charge.agent.loop import Conversation
from reste_a_charge.agent.tools import AgentContext
from reste_a_charge.coverage import DATA_DIR, load_coverage_table, load_rules
from reste_a_charge.domain import Quote

DEFAULT_TABLE = "mef26-base"


def new_conversation(quote: Quote, table_id: str = DEFAULT_TABLE) -> Conversation:
    return Conversation(
        ctx=AgentContext(quote=quote, table=load_coverage_table(table_id), rules=load_rules())
    )


def golden_quote(case_id: str) -> Quote:
    """The quote of a golden case, handy for demos (all quotes are synthetic)."""
    cases: list[dict[str, Any]] = json.loads(
        (DATA_DIR / "golden" / "cases.json").read_text(encoding="utf-8")
    )
    for case in cases:
        if case["id"] == case_id:
            return Quote.model_validate(case["quote"])
    raise KeyError(f"No golden case {case_id!r}")
