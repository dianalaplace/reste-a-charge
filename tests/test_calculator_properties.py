"""Invariants that must hold for any quote, not just the golden ones (hypothesis)."""

from decimal import Decimal

from hypothesis import given, settings
from hypothesis import strategies as st

from reste_a_charge.calculator import Reimbursement, compute
from reste_a_charge.coverage import load_coverage_table, load_rules
from reste_a_charge.domain import Basket, DentalLine, GlassesLine, OpticalItem, Quote

TABLE = load_coverage_table("mef26-base")
RULES = load_rules()

money = st.decimals(min_value=Decimal("0"), max_value=Decimal("5000"), places=2)
dental_acts = st.sampled_from(
    [
        ("crown_ceramometal_front", Basket.SANTE_100),
        ("crown_zirconia_molar", Basket.SANTE_100),
        ("crown_ceramic_monolithic_back", Basket.MAITRISE),
        ("crown_temporary", Basket.MAITRISE),
        ("crown_ceramic", Basket.LIBRE),
    ]
)
teeth = st.integers(min_value=1, max_value=4).flatmap(
    lambda q: st.integers(min_value=1, max_value=8).map(lambda p: q * 10 + p)
)


@st.composite
def dental_line(draw: st.DrawFn) -> DentalLine:
    act, basket = draw(dental_acts)
    brss = Decimal("10.00") if act == "crown_temporary" else Decimal("120.00")
    return DentalLine(
        id="l", act_type=act, basket=basket, tooth=draw(teeth), price=draw(money), brss=brss
    )


@st.composite
def glasses_line(draw: st.DrawFn) -> GlassesLine:
    cls = draw(st.sampled_from(["A", "B"]))
    brss_frame, brss_lenses = (
        (Decimal("9.00"), Decimal("24.00")) if cls == "A" else (Decimal("0.05"), Decimal("0.10"))
    )
    return GlassesLine(
        id="l",
        complexity=draw(
            st.sampled_from(
                ["simple", "complex_single_vision", "complex_multifocal", "very_complex"]
            )
        ),
        frame=OpticalItem(optical_class=cls, price=draw(money), brss=brss_frame),
        lenses=OpticalItem(optical_class=cls, price=draw(money), brss=brss_lenses),
    )


@settings(max_examples=300, deadline=None)
@given(line=st.one_of(dental_line(), glasses_line()))
def test_invariants(line: DentalLine | GlassesLine) -> None:
    result = compute(Quote(id="q", lines=(line,)), TABLE, RULES)
    assert isinstance(result, Reimbursement)
    r = result.lines[0]
    assert r.secu >= 0 and r.insurer >= 0 and r.out_of_pocket >= 0
    assert r.secu + r.insurer <= r.price
    assert r.out_of_pocket == r.price - r.secu - r.insurer
    for amount in (r.secu, r.insurer, r.out_of_pocket):
        assert amount == amount.quantize(Decimal("0.01"))
    if isinstance(line, GlassesLine) and line.frame.optical_class == "B":
        clause = TABLE.get(r.clause_id)
        assert clause is not None and clause.formula.kind == "flat_amount"
        assert r.secu + r.insurer <= clause.formula.amount  # ceiling respected
