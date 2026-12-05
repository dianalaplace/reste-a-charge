"""Scripted LLM for tests: no network, no cost, fully deterministic."""

from collections.abc import Sequence

from reste_a_charge.llm.base import LLMResponse, Message, TextBlock, ToolSpec, Usage


class FakeLLM:
    """Returns pre-written responses in order and records every call it received."""

    def __init__(self, responses: Sequence[LLMResponse], model: str = "fake-model") -> None:
        self._responses = list(responses)
        self._model = model
        self.calls: list[list[Message]] = []

    @property
    def model(self) -> str:
        return self._model

    def complete(
        self,
        *,
        system: str,
        messages: Sequence[Message],
        tools: Sequence[ToolSpec] = (),
        max_tokens: int = 16000,
    ) -> LLMResponse:
        self.calls.append(list(messages))
        if not self._responses:
            raise RuntimeError("FakeLLM ran out of scripted responses")
        return self._responses.pop(0)


def text_response(text: str, model: str = "fake-model") -> LLMResponse:
    """Helper: a plain text answer with small fixed token counts."""
    return LLMResponse(
        model=model,
        content=[TextBlock(text=text)],
        stop_reason="end_turn",
        usage=Usage(input_tokens=10, output_tokens=5),
    )
