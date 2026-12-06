"""Our own orchestration loop (ADR 0001): model decides -> tool runs -> result back -> answer."""

from dataclasses import dataclass, field
from pathlib import Path

from reste_a_charge.agent.guard import unsupported_amounts
from reste_a_charge.agent.tools import TOOLS, AgentContext, run_tool
from reste_a_charge.llm import LLMClient, Message, TextBlock, ToolResultBlock

PLAYBOOK = (Path(__file__).parent / "playbook.md").read_text(encoding="utf-8")
MAX_STEPS = 8
HANDOFF_MESSAGE = (
    "Je ne peux pas vous donner un montant fiable pour cette demande. "
    "Je transmets votre dossier à un conseiller, qui reviendra vers vous."
)


@dataclass(frozen=True)
class ToolCallRecord:
    name: str
    is_error: bool


@dataclass(frozen=True)
class TurnResult:
    answer: str
    handed_off: bool
    handoff_reason: str | None
    tool_calls: tuple[ToolCallRecord, ...]
    steps: int


@dataclass
class Conversation:
    """One member conversation: context for the tools and the message history."""

    ctx: AgentContext
    messages: list[Message] = field(default_factory=list)


def run_turn(llm: LLMClient, conversation: Conversation, user_text: str) -> TurnResult:
    """Handle one member message, looping over tool calls until a checked answer."""
    conversation.messages.append(Message.user(user_text))
    tool_specs = [tool.spec for tool in TOOLS.values()]
    calls: list[ToolCallRecord] = []
    for step in range(1, MAX_STEPS + 1):
        response = llm.complete(system=PLAYBOOK, messages=conversation.messages, tools=tool_specs)
        conversation.messages.append(Message(role="assistant", content=response.content))

        if response.tool_calls:
            results = []
            for call in response.tool_calls:
                output = run_tool(conversation.ctx, call.name, call.input)
                calls.append(ToolCallRecord(call.name, output.is_error))
                results.append(
                    ToolResultBlock(
                        tool_use_id=call.id, content=output.content, is_error=output.is_error
                    )
                )
            conversation.messages.append(Message(role="user", content=list(results)))
            continue

        answer = response.text.strip()
        bad = unsupported_amounts(
            answer, conversation.ctx.computations, conversation.ctx.clause_amounts
        )
        if bad:
            # Non-negotiable 2: no euro figure the calculator did not produce reaches the member.
            listed = ", ".join(f"{a} €" for a in bad)
            conversation.messages.append(
                Message(
                    role="user",
                    content=[
                        TextBlock(
                            text=f"[system check] Your answer contains euro amounts not produced "
                            f"by compute_reimbursement: {listed}. Call compute_reimbursement if "
                            f"needed and rewrite using only its amounts, or hand off."
                        )
                    ],
                )
            )
            continue
        if conversation.ctx.required_handoff and conversation.ctx.handoff_reason is None:
            # A computation failed or depended on an unclear term: the case goes to a human
            # even if the model forgot to call handoff_to_human (enforced in code, ADR 0003).
            conversation.ctx.handoff_reason = conversation.ctx.required_handoff
        return _result(conversation, answer, calls, step)

    conversation.ctx.handoff_reason = conversation.ctx.handoff_reason or "max_steps_reached"
    return _result(conversation, HANDOFF_MESSAGE, calls, MAX_STEPS)


def _result(
    conversation: Conversation, answer: str, calls: list[ToolCallRecord], steps: int
) -> TurnResult:
    reason = conversation.ctx.handoff_reason
    if reason is not None and not answer:
        answer = HANDOFF_MESSAGE
    return TurnResult(
        answer=answer,
        handed_off=reason is not None,
        handoff_reason=reason,
        tool_calls=tuple(calls),
        steps=steps,
    )
