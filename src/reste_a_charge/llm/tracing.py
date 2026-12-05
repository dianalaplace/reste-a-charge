"""Trace every LLM call as one JSON line: what the model saw, what it said, tokens, time, cost.

`TracedLLM` wraps any `LLMClient`, so tracing does not depend on the provider.
"""

import json
import time
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from reste_a_charge.llm.base import LLMClient, LLMResponse, Message, ToolSpec
from reste_a_charge.llm.pricing import cost_usd


class TracedLLM:
    """An `LLMClient` that delegates to another one and appends a trace record per call."""

    def __init__(self, inner: LLMClient, trace_file: Path, conversation_id: str = "") -> None:
        self._inner = inner
        self.trace_file = trace_file
        self.conversation_id = conversation_id

    @property
    def model(self) -> str:
        return self._inner.model

    def complete(
        self,
        *,
        system: str,
        messages: Sequence[Message],
        tools: Sequence[ToolSpec] = (),
        max_tokens: int = 16000,
    ) -> LLMResponse:
        started = time.perf_counter()
        response = self._inner.complete(
            system=system, messages=messages, tools=tools, max_tokens=max_tokens
        )
        latency_ms = round((time.perf_counter() - started) * 1000)
        cost = cost_usd(response.model, response.usage)
        record = {
            "timestamp": datetime.now(UTC).isoformat(),
            "conversation_id": self.conversation_id,
            "model": response.model,
            "system": system,
            "messages": [m.model_dump() for m in messages],
            "tools": [t.name for t in tools],
            "response": [b.model_dump() for b in response.content],
            "stop_reason": response.stop_reason,
            "usage": response.usage.model_dump(),
            "latency_ms": latency_ms,
            "cost_usd": str(cost) if cost is not None else None,
        }
        self.trace_file.parent.mkdir(parents=True, exist_ok=True)
        with self.trace_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return response
