"""#87: what a state charges for the quality of the data behind a product's score.

The score is common (src/scoring.py). Each state's file holds its VAT ladder, keyed on the score, with one rung
above it for products that are not a compliant declaration (`non_declaration_rate`), and its penalty ladder, keyed
on the PEF's data quality levels a compliant declaration can reach: excellent, very good and good (DQR 3.0 or
better). To find a compliant product's rung, the state multiplies its impact multiple by the factor of its level
and reads the bin from the score of that adjusted multiple.

The principle: declaring, even as the worst in class, always costs less than not declaring. A study above DQR 3.0,
a gap or no declaration at all pays the non-declaration rate, above anything a declarer pays.
"""
import math

from .scoring import SCALE_TOP

EXCELLENT = 1.0
RUNGS = ("very_good", "good")
ORDER = f"{EXCELLENT:.1f} ≤ " + " ≤ ".join(RUNGS)


def check(state):
    """The state's penalty ladder and non-declaration rate, refused unless both are well formed."""
    name = state.get("state_name")
    ladder = state.get("penalty_ladder")
    if not isinstance(ladder, dict):
        raise ValueError(f"{name}: no penalty_ladder")
    if "excellent" in ladder:
        raise ValueError(f"{name}: penalty_ladder cannot set excellent, which is {EXCELLENT:.1f} for every state")
    unknown = sorted(set(ladder) - set(RUNGS))
    if unknown:
        raise ValueError(f"{name}: penalty_ladder has unknown rungs {', '.join(unknown)}; a study above DQR 3.0 "
                         "pays the non-declaration rate")
    missing = [rung for rung in RUNGS if rung not in ladder]
    if missing:
        raise ValueError(f"{name}: penalty_ladder lacks {', '.join(missing)}")
    values = [EXCELLENT] + [ladder[rung] for rung in RUNGS]
    if any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in values) or any(
            low > high for low, high in zip(values, values[1:])):
        raise ValueError(f"{name}: penalty_ladder must keep {ORDER}")
    top = max([max(state.get("rates") or [0.0])] + ([state["open_top"]["ceiling"]] if state.get("open_top") else []))
    ndr = state.get("non_declaration_rate")
    if not isinstance(ndr, (int, float)) or isinstance(ndr, bool):
        raise ValueError(f"{name}: no non_declaration_rate")
    if ndr <= top:
        raise ValueError(f"{name}: non_declaration_rate must be above every rate a declarer pays")
    return ladder


def factor(state, band):
    """The state's factor for a compliant DQR level; excellent is 1.0."""
    return EXCELLENT if band == "excellent" else check(state)[band]


def adjusted_multiple(state, scored):
    """The impact multiple the state's VAT ladder reads for a compliant product: its multiple times its level's factor.
    A product that is not compliant pays the non-declaration rate; its multiple is returned unpriced."""
    check(state)
    if not scored.get("compliant", True):
        return scored["declared_multiple"] + scored["filled_multiple"]
    return scored["declared_multiple"] * factor(state, scored["band"])


def adjusted_ipi(state, scored):
    """The score the state's VAT ladder reads for this product, on the same 0-200 curve as the common score."""
    r = adjusted_multiple(state, scored)
    if math.isinf(r):
        return SCALE_TOP
    return round(SCALE_TOP * r / (1 + r), 2)
