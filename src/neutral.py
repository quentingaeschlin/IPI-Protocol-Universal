"""#16: IPI bins mapped to VAT values; a state's receipts today (CMO) against the IPI (FMO), and the factor k
that slides a state's design thresholds to revenue neutrality.

A cohort is the scored products of one category: each has `ipi`, `base_price_ht` and `sales` (units sold,
a mock-up for the simulation). A state has `nominal_rate` (what the category pays today), `rates` (its VAT
ladder, ascending) and `design_thresholds` (the upper IPI bound of each bin, ascending, the last 200.0);
once solved, `thresholds` maps a CPA code to the bin bounds in force for that cohort.

#23: a state may add `open_top` ({"step_per_doubling", "ceiling"}). Its top bin then charges the top rung at the
bin's lower bound and `step_per_doubling` more for each doubling of the impact multiple r = S / (200 - S) above
it, never more than `ceiling`; a score of 200 pays the ceiling.

#87: a product scored by src/scoring.py carries its DQR level, whether it is a compliant declaration, and its impact
multiple; wherever a state meets it, a compliant product is read at the score its penalty ladder gives
(src/penalty.py), and any other pays the state's `non_declaration_rate`, above every rung. A bare score, or a
product without that record, is read as it is.
"""
import math

from . import penalty
from .scoring import SCALE_TOP as TOP
from .vat_bridge import VATBridge

K_LOW, K_HIGH = 0.05, 5.0
K_WIDTH = 1e-6


def _ladder(state, thresholds):
    return VATBridge(bins=[{"threshold": t, "rate": r} for r, t in zip(state["rates"], thresholds)])


def _scaled(state, k):
    """The design shape with every bound but the top multiplied by k, rounded to 0.1."""
    shape = state["design_thresholds"]
    return [round(min(TOP, t * k), 1) for t in shape[:-1]] + [TOP]


def _multiple(ipi):
    return math.inf if ipi >= TOP else ipi / (TOP - ipi)


def score(state, product):
    """The score the state's VAT ladder reads: the product's adjusted by the state's penalty ladder (#87), or a bare score."""
    if isinstance(product, dict):
        if product.get("ipi") is None:
            return None
        if "declared_multiple" in product:
            return penalty.adjusted_ipi(state, product)
        return product["ipi"]
    return product


def rate(state, thresholds, product):
    """The VAT rate a product pays under the state's ladder and these bin bounds (#16, #23); `product` is a scored
    product or a bare IPI (#87)."""
    if isinstance(product, dict) and not product.get("compliant", True):
        penalty.check(state)
        return state["non_declaration_rate"]
    ipi = score(state, product)
    ladder_rate = _ladder(state, thresholds).get_vat_by_bin(ipi)
    open_top = state.get("open_top")
    if not open_top or len(thresholds) < 2 or ipi <= thresholds[-2]:
        return ladder_rate
    r = _multiple(ipi)
    if math.isinf(r):
        return open_top["ceiling"]
    steps = math.log2(r / _multiple(thresholds[-2]))
    return min(open_top["ceiling"], state["rates"][-1] + open_top["step_per_doubling"] * steps)


def break_even(r_good, r_bad):
    """The pre-VAT cost premium below which a product on rate `r_good` is cheaper at the till than one on `r_bad` (#83)."""
    return (1 + r_bad) / (1 + r_good) - 1


def break_even_table(state):
    """Each rung of the state's ladder against each higher rung: the break-even premium, None where there is none."""
    rates = state["rates"]
    return [[break_even(low, high) if high > low else None for high in rates] for low in rates]


def _check(cohort, state):
    for product in cohort:
        if product.get("ipi") is not None and "sales" not in product:
            raise ValueError(f"{product.get('name')}: no sales figure, the simulation needs units sold")
    for key in ("nominal_rate", "rates", "design_thresholds"):
        if key not in state:
            raise ValueError(f"{state.get('state_name')}: no {key}")


def _thresholds_for(state, cpa_code, k):
    if k is not None:
        return _scaled(state, k)
    if cpa_code is not None and cpa_code in state.get("thresholds", {}):
        return list(state["thresholds"][cpa_code])
    return _scaled(state, 1.0)


def fmo_receipts(cohort, state, k=1.0, thresholds=None):
    """The state's receipts on the cohort by IPI bins, with the design shape slid by `k` unless `thresholds` is given."""
    _check(cohort, state)
    bounds = thresholds if thresholds is not None else _scaled(state, k)
    return math.fsum(p["base_price_ht"] * p["sales"] * rate(state, bounds, p)
               for p in cohort if p["ipi"] is not None)


def bins(cohort, state, cpa_code=None, k=None):
    """The IPI bin table for the cohort under the state: per bin its IPI range, VAT value, products, mean pre-VAT
    price, units sold and receipts (with an open top tier, `rate_max` is the highest rate paid in the bin), and a last
    row for the products that are not compliant (#87); then the CMO baseline and FMO total of the compliant
    declarations and their gap, what the others pay against today's (`surplus_percent`, of all today's receipts),
    and the refused products."""
    _check(cohort, state)
    thresholds = _thresholds_for(state, cpa_code, k)
    everyone = [p for p in cohort if p["ipi"] is not None]
    outside = [p for p in everyone if not p.get("compliant", True)]
    scored = [dict(p, ipi=score(state, p)) for p in everyone if p.get("compliant", True)]
    scored = [{k: v for k, v in p.items() if k != "declared_multiple"} for p in scored]
    excluded = [p["name"] for p in cohort if p["ipi"] is None]
    rows, low = [], 0.0
    for rung, high in zip(state["rates"], thresholds):
        members = [p for p in scored if low < p["ipi"] <= high] if low else [p for p in scored if p["ipi"] <= high]
        sales = sum(p["sales"] for p in members)
        paid = [rate(state, thresholds, p["ipi"]) for p in members]
        rows.append({"ipi_from": low, "ipi_to": high, "rate": rung, "rate_max": round(max(paid, default=rung), 4),
                     "products": len(members),
                     "mean_price": round(math.fsum(p["base_price_ht"] for p in members) / len(members), 2) if members else 0.0,
                     "sales": sales,
                     "receipts": round(math.fsum(p["base_price_ht"] * p["sales"] * r for p, r in zip(members, paid)), 2)})
        low = high
    if outside:
        ndr = rate(state, thresholds, outside[0])
        rows.append({"ipi_from": None, "ipi_to": None, "rate": ndr, "rate_max": ndr, "products": len(outside),
                     "mean_price": round(math.fsum(p["base_price_ht"] for p in outside) / len(outside), 2),
                     "sales": sum(p["sales"] for p in outside),
                     "receipts": round(math.fsum(p["base_price_ht"] * p["sales"] * ndr for p in outside), 2),
                     "not_declared": True})
    cmo = math.fsum(p["base_price_ht"] * p["sales"] * state["nominal_rate"] for p in scored)
    fmo = math.fsum(p["base_price_ht"] * p["sales"] * rate(state, thresholds, p["ipi"]) for p in scored)
    cmo_out = math.fsum(p["base_price_ht"] * p["sales"] * state["nominal_rate"] for p in outside)
    fmo_out = math.fsum(p["base_price_ht"] * p["sales"] * rate(state, thresholds, p) for p in outside)
    total_cmo = cmo + cmo_out
    return {"bins": rows, "thresholds": thresholds, "cmo": round(cmo, 2), "fmo": round(fmo, 2),
            "gap_percent": round((fmo - cmo) / cmo * 100, 1) if cmo else 0.0,
            "not_declared_cmo": round(cmo_out, 2), "not_declared_fmo": round(fmo_out, 2),
            "surplus_percent": round((fmo_out - cmo_out) / total_cmo * 100, 1) if total_cmo else 0.0,
            "excluded": excluded}


def neutral_thresholds(cohort, state, target=1.0):
    """The design shape slid by the k that brings FMO receipts nearest to `target` times CMO receipts.

    Neutrality is solved on the compliant declarations only (#87): what products that are not compliant pay at the
    non-declaration rate is a surplus on top, which falls to nothing as producers declare.

    Receipts fall as k rises (higher bounds, lower rates), in steps, one per product. Bisection narrows k to
    the step nearest the target; both sides of the final bracket are rounded to 0.1 and recomputed, and the
    nearer one is returned with its k, its receipts and the gap that remains.
    """
    _check(cohort, state)
    scored = [p for p in cohort if p["ipi"] is not None and p.get("compliant", True)]
    cmo = math.fsum(p["base_price_ht"] * p["sales"] * state["nominal_rate"] for p in scored)
    wanted = cmo * target
    low, high = K_LOW, K_HIGH
    while high - low > K_WIDTH:
        mid = (low + high) / 2
        if fmo_receipts(scored, state, thresholds=_scaled(state, mid)) > wanted:
            low = mid
        else:
            high = mid
    best = None
    for k in (low, high):
        thresholds = _scaled(state, k)
        fmo = fmo_receipts(scored, state, thresholds=thresholds)
        if best is None or abs(fmo - wanted) < abs(best[1] - wanted):
            best = (k, fmo, thresholds)
    k, fmo, thresholds = best
    return {"k": round(k, 3), "thresholds": thresholds, "fmo": round(fmo, 2), "cmo": round(cmo, 2),
            "gap_percent": round((fmo - cmo) / cmo * 100, 1) if cmo else 0.0}


def demand_shift(cohort, state, share, cpa_code=None):
    """The cohort with `share` of the units sold in the bins above the nominal rate moved to the bins below it.

    The units leave each malus product in proportion and reach each bonus product in proportion to its own
    sales; products in the nominal bin keep theirs. The impacts, hence the IPIs and the cohort mean, do not move:
    consumers switch, producers do not change. Used to show how receipts respond at fixed thresholds.
    """
    if not share:
        return cohort
    bounds = _thresholds_for(state, cpa_code, None)
    nominal = state["nominal_rate"]
    paid = {i: rate(state, bounds, p) for i, p in enumerate(cohort) if p["ipi"] is not None}
    malus = [i for i, r in paid.items() if r > nominal]
    bonus = [i for i, r in paid.items() if r < nominal]
    moved = math.fsum(cohort[i]["sales"] * share for i in malus)
    bonus_sales = sum(cohort[i]["sales"] for i in bonus)
    shifted = []
    for i, p in enumerate(cohort):
        if i in malus:
            shifted.append(dict(p, sales=p["sales"] * (1 - share)))
        elif i in bonus and bonus_sales:
            shifted.append(dict(p, sales=p["sales"] + moved * p["sales"] / bonus_sales))
        else:
            shifted.append(p)
    return shifted
