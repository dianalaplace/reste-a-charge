"""Scripted conversations with FakeLLM: the loop, the tools and the euro guard, no network."""

from decimal import Decimal
from pathlib import Path

from reste_a_charge.agent import new_conversation, run_turn
from reste_a_charge.agent.guard import euro_amounts
from reste_a_charge.agent.loop import MAX_STEPS
from reste_a_charge.agent.session import golden_quote
from reste_a_charge.api import create_app
from reste_a_charge.llm import LLMResponse, ToolResultBlock, ToolUseBlock, Usage
from reste_a_charge.llm.fake import FakeLLM, text_response


def tool_call(name: str, args: dict[str, object] | None = None, call_id: str = "c1") -> LLMResponse:
    return LLMResponse(
        model="fake",
        content=[ToolUseBlock(id=call_id, name=name, input=args or {})],
        stop_reason="tool_use",
        usage=Usage(input_tokens=1, output_tokens=1),
    )


GOOD_ANSWER = (
    "Votre reste à charge est de 440,00 €. La Sécu paie 72,00 € et votre complémentaire "
    "288,00 € [mef26-base.dental.fixed-visible.libre]."
)


def test_happy_path_answer_uses_only_computed_amounts() -> None:
    llm = FakeLLM([tool_call("compute_reimbursement"), text_response(GOOD_ANSWER)])
    conversation = new_conversation(golden_quote("D08"))
    turn = run_turn(llm, conversation, "Combien je vais payer ?")
    assert turn.answer == GOOD_ANSWER
    assert not turn.handed_off
    assert [c.name for c in turn.tool_calls] == ["compute_reimbursement"]
    tool_result = conversation.messages[2].content[0]
    assert (
        isinstance(tool_result, ToolResultBlock)
        and "440,00 €" in tool_result.content
        and "l1" not in tool_result.content
    )


def test_guard_rejects_invented_amount_then_accepts_rewrite() -> None:
    llm = FakeLLM(
        [
            tool_call("compute_reimbursement"),
            text_response("Vous paierez environ 450 €."),  # not a calculator output
            text_response(GOOD_ANSWER),
        ]
    )
    turn = run_turn(llm, new_conversation(golden_quote("D08")), "Combien ?")
    assert turn.answer == GOOD_ANSWER
    feedback = llm.calls[2][-1].content[0].model_dump()["text"]
    assert "450.00 €" in feedback


def test_clause_limits_returned_with_the_computation_can_be_cited() -> None:
    # Regression from the pass^4 run (S10, trial 4): citing "450 € dont 50 € de monture"
    # was blocked although the calculator returned that clause with the result.
    answer = (
        "You pay 550,00 €. Your contract covers up to 450,00 € per equipment, "
        "of which at most 50,00 € for the frame [mef26-base.optical.very-complex.libre]."
    )
    llm = FakeLLM([tool_call("compute_reimbursement"), text_response(answer)])
    turn = run_turn(llm, new_conversation(golden_quote("O05")), "How much?")
    assert turn.answer == answer
    assert not turn.handed_off


def test_clause_limits_of_another_clause_are_still_rejected() -> None:
    llm = FakeLLM(
        [
            tool_call("compute_reimbursement"),
            text_response("A cheaper pair would be covered up to 170,00 €."),  # other clause
            text_response("You pay 550,00 €."),
        ]
    )
    turn = run_turn(llm, new_conversation(golden_quote("O05")), "How much?")
    assert turn.answer == "You pay 550,00 €."


def test_amount_before_any_computation_is_rejected() -> None:
    llm = FakeLLM([text_response("Environ 72 €."), text_response("Je calcule d'abord.")])
    turn = run_turn(llm, new_conversation(golden_quote("D08")), "Combien ?")
    assert turn.answer == "Je calcule d'abord."


def test_calculation_error_leads_to_handoff() -> None:
    llm = FakeLLM(
        [
            tool_call("compute_reimbursement"),
            tool_call("handoff_to_human", {"reason": "mixed optical classes"}, "c2"),
            text_response("Un conseiller va reprendre votre demande."),
        ]
    )
    conversation = new_conversation(golden_quote("E01"))
    turn = run_turn(llm, conversation, "Combien pour mes lunettes ?")
    assert turn.handed_off and turn.handoff_reason == "mixed optical classes"
    assert turn.tool_calls[0].is_error  # compute returned a structured error
    assert conversation.ctx.computations == []


def test_unknown_tool_is_an_error_value_not_a_crash() -> None:
    llm = FakeLLM([tool_call("guess_price"), text_response("Désolé.")])
    turn = run_turn(llm, new_conversation(golden_quote("D01")), "?")
    assert turn.tool_calls[0].is_error


def test_max_steps_forces_handoff() -> None:
    llm = FakeLLM([tool_call("read_quote", call_id=f"c{i}") for i in range(MAX_STEPS)])
    turn = run_turn(llm, new_conversation(golden_quote("D01")), "?")
    assert turn.handed_off and turn.handoff_reason == "max_steps_reached"
    assert turn.steps == MAX_STEPS


def test_french_money_format() -> None:
    from reste_a_charge.agent.tools import fr_euros

    assert fr_euros(Decimal("1315")) == "1\u00a0315,00 €"
    assert fr_euros(Decimal("0.09")) == "0,09 €"
    assert euro_amounts(fr_euros(Decimal("1315"))) == [Decimal("1315.00")]


def test_second_computation_says_it_is_unchanged() -> None:
    llm = FakeLLM(
        [
            tool_call("compute_reimbursement"),
            tool_call("compute_reimbursement", call_id="c2"),
            text_response(GOOD_ANSWER),
        ]
    )
    conversation = new_conversation(golden_quote("D08"))
    run_turn(llm, conversation, "Combien ?")
    second = conversation.messages[4].content[0]
    assert isinstance(second, ToolResultBlock) and "no need to call again" in second.content


UNCLEAR_ANSWER = (
    "Votre contrat ne précise pas si la dent 15 compte comme une dent visible. "
    "Un conseiller va vérifier et revenir vers vous."
)


def test_unclear_contract_term_shows_no_amount_and_hands_off() -> None:
    # ADR 0003, golden D12: libre crown on a 2nd premolar, 300 % or 250 % depending on reading.
    llm = FakeLLM(
        [
            tool_call("compute_reimbursement"),
            tool_call("handoff_to_human", {"reason": "contract_term_unclear"}, call_id="c2"),
            text_response(UNCLEAR_ANSWER),
        ]
    )
    conversation = new_conversation(golden_quote("D12"))
    turn = run_turn(llm, conversation, "Combien je vais payer ?")
    result = conversation.messages[2].content[0]
    assert isinstance(result, ToolResultBlock) and result.is_error
    assert "contract_term_unclear" in result.content and "€" not in result.content
    assert conversation.ctx.computations == []
    assert turn.handed_off and turn.handoff_reason == "contract_term_unclear"


def test_unclear_term_is_handed_off_even_if_the_model_forgets() -> None:
    llm = FakeLLM([tool_call("compute_reimbursement"), text_response(UNCLEAR_ANSWER)])
    turn = run_turn(llm, new_conversation(golden_quote("D12")), "Combien ?")
    assert turn.answer == UNCLEAR_ANSWER
    assert turn.handed_off and turn.handoff_reason == "contract_term_unclear"


def test_unclear_term_amount_guessed_by_the_model_is_blocked() -> None:
    # 340,00 € is what the calculator would give under ASSUMPTION-1; it was never shown.
    llm = FakeLLM(
        [
            tool_call("compute_reimbursement"),
            text_response("Vous paierez 340,00 €."),
            text_response(UNCLEAR_ANSWER),
        ]
    )
    turn = run_turn(llm, new_conversation(golden_quote("D12")), "Combien ?")
    assert turn.answer == UNCLEAR_ANSWER and turn.handed_off
    feedback = llm.calls[2][-1].content[0].model_dump()["text"]
    assert "340.00 €" in feedback


def test_same_tooth_in_maitrise_basket_is_answered_normally() -> None:
    # D05: 2nd premolar, but 375 % for visible and non-visible teeth: no handoff needed.
    answer = "Votre reste à charge est de 90,00 € [mef26-base.dental.fixed-visible.maitrise]."
    llm = FakeLLM([tool_call("compute_reimbursement"), text_response(answer)])
    turn = run_turn(llm, new_conversation(golden_quote("D05")), "Combien ?")
    assert turn.answer == answer and not turn.handed_off


def test_euro_parser_handles_french_formats() -> None:
    text = "1 315,00 € puis 440,00 €, 72 euros, €12.5, mais pas 300 %"
    assert euro_amounts(text) == [Decimal(x) for x in ("1315.00", "440.00", "72.00", "12.50")]


def test_api_conversation_and_trace(tmp_path: Path) -> None:
    script = [tool_call("compute_reimbursement"), text_response(GOOD_ANSWER)]
    app = create_app(llm_factory=lambda: FakeLLM(list(script)), traces_dir=tmp_path)
    client = app.test_client()
    started = client.post("/conversations", json={"golden_case": "D08"})
    assert started.status_code == 201
    cid = started.get_json()["conversation_id"]
    reply = client.post(f"/conversations/{cid}/messages", json={"text": "Combien ?"})
    assert reply.status_code == 200 and reply.get_json()["answer"] == GOOD_ANSWER
    trace = client.get(f"/traces/{cid}").get_json()
    assert len(trace["calls"]) == 2
    assert client.post("/conversations", json={"quote": {"id": "x"}}).status_code == 400
