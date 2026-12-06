import json
from decimal import Decimal
from pathlib import Path

import pytest

from reste_a_charge.llm.base import LLMResponse, Message, ToolResultBlock, ToolUseBlock, Usage
from reste_a_charge.llm.claude import _to_message_param
from reste_a_charge.llm.fake import FakeLLM, text_response
from reste_a_charge.llm.pricing import cost_usd
from reste_a_charge.llm.tracing import TracedLLM


def test_fake_llm_returns_scripted_responses_and_records_calls() -> None:
    llm = FakeLLM([text_response("bonjour")])
    response = llm.complete(system="s", messages=[Message.user("hi")])
    assert response.text == "bonjour"
    assert llm.calls[0][0].content[0].model_dump()["text"] == "hi"
    with pytest.raises(RuntimeError):
        llm.complete(system="s", messages=[])


def test_tool_calls_are_exposed() -> None:
    response = LLMResponse(
        model="m",
        content=[ToolUseBlock(id="t1", name="find_coverage", input={"act": "crown"})],
        stop_reason="tool_use",
        usage=Usage(input_tokens=1, output_tokens=1),
    )
    assert [c.name for c in response.tool_calls] == ["find_coverage"]
    assert response.text == ""


def test_cost_is_exact_decimal() -> None:
    usage = Usage(input_tokens=1_000_000, output_tokens=500_000)
    assert cost_usd("claude-sonnet-5-5", usage) == Decimal("7.00")  # 2.00 + 0.5 * 10.00
    assert cost_usd("gemini-3.5-flash-lite", usage) == Decimal("1.55")  # 0.30 + 0.5 * 2.50
    assert cost_usd("unknown-model", usage) is None


def test_traced_llm_writes_one_jsonl_line_per_call(tmp_path: Path) -> None:
    trace = tmp_path / "t.jsonl"
    llm = TracedLLM(FakeLLM([text_response("a"), text_response("b")]), trace, "conv-1")
    llm.complete(system="s", messages=[Message.user("q1")])
    llm.complete(system="s", messages=[Message.user("q2")])
    lines = [json.loads(line) for line in trace.read_text().splitlines()]
    assert len(lines) == 2
    assert lines[0]["conversation_id"] == "conv-1"
    assert lines[1]["usage"] == {
        "input_tokens": 10,
        "output_tokens": 5,
        "cache_read_input_tokens": 0,
        "cache_creation_input_tokens": 0,
    }
    assert lines[0]["latency_ms"] >= 0
    assert lines[0]["response"][0]["text"] == "a"


def test_claude_message_conversion_keeps_tool_results() -> None:
    message = Message(
        role="user",
        content=[ToolResultBlock(tool_use_id="t1", content="no clause", is_error=True)],
    )
    assert _to_message_param(message) == {
        "role": "user",
        "content": [
            {"type": "tool_result", "tool_use_id": "t1", "content": "no clause", "is_error": True}
        ],
    }
