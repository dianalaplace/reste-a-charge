"""Gemini adapter without network: request mapping and response parsing."""

from typing import Any

from google.genai import types

from reste_a_charge.llm import Message, ToolResultBlock, ToolSpec, ToolUseBlock
from reste_a_charge.llm.gemini import GeminiClient


class _FakeModels:
    def __init__(self, response: types.GenerateContentResponse) -> None:
        self.response = response
        self.kwargs: dict[str, Any] = {}

    def generate_content(self, **kwargs: Any) -> types.GenerateContentResponse:
        self.kwargs = kwargs
        return self.response


class _FakeClient:
    def __init__(self, response: types.GenerateContentResponse) -> None:
        self.models = _FakeModels(response)


def test_function_call_round_trip() -> None:
    response = types.GenerateContentResponse(
        candidates=[
            types.Candidate(
                content=types.Content(
                    role="model",
                    parts=[
                        types.Part(
                            function_call=types.FunctionCall(name="read_quote", args={}),
                            thought_signature=b"sig",
                        )
                    ],
                ),
                finish_reason=types.FinishReason.STOP,
            )
        ],
        usage_metadata=types.GenerateContentResponseUsageMetadata(
            prompt_token_count=12, candidates_token_count=3, thoughts_token_count=2
        ),
    )
    fake = _FakeClient(response)
    client = GeminiClient("gemini-test", client=fake)  # type: ignore[arg-type]
    history = [
        Message.user("Combien ?"),
        Message(
            role="assistant",
            content=[ToolUseBlock(id="t1", name="compute_reimbursement", input={})],
        ),
        Message(role="user", content=[ToolResultBlock(tool_use_id="t1", content="{}")]),
    ]
    result = client.complete(
        system="playbook",
        messages=history,
        tools=[ToolSpec(name="read_quote", description="d", input_schema={"type": "object"})],
    )
    call = result.tool_calls[0]
    assert call.name == "read_quote" and call.signature == "c2ln"  # base64 of b"sig"
    assert result.usage.input_tokens == 12 and result.usage.output_tokens == 5

    sent = fake.models.kwargs
    contents: list[types.Content] = sent["contents"]
    assert [c.role for c in contents] == ["user", "model", "user"]
    response_part = contents[2].parts[0]  # type: ignore[index]
    assert response_part.function_response.name == "compute_reimbursement"  # type: ignore[union-attr]
    assert sent["config"].automatic_function_calling.disable is True
