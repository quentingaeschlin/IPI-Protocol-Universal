"""How a state's receipts respond when the market moves (#20, B4): demand shifts and supply improvements.

`python3 tools/sensitivity.py` prints, for every state and cohort, the gap between FMO and CMO receipts at the
committed thresholds today, then after 10 % and 25 % of the units sold in the malus bins move to the bonus bins.
Then one supply case: the three best-selling T-shirts above 100 cut their impact by 40 %, the cohort is scored
again, and its mean moves with them. Then the open top tier (#23): the rate a product pays at each impact multiple
under fictive state A (top rung capped) and fictive state C (open top), and one tail case, a T-shirt ten times
worse than today's Linear-Global one, with both states' thresholds solved again for neutrality. Sales volumes are
illustrative, for the simulation only.
"""
import glob
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from main import all_products  # noqa: E402
from src import neutral  # noqa: E402
from src import scoring  # noqa: E402
from src.scoring import score_cohorts  # noqa: E402

SHARES = (0.10, 0.25)
IMPROVERS = 3
IMPROVEMENT = 0.40
MULTIPLES = (1.0, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0)
CAPPED, OPEN = "state_fictive_5bins.json", "state_fictive_open_top.json"
TAIL_PRODUCT, TAIL_FACTOR = "Linear-Global T-Shirt", 10.0
PROBE = "Circular-Local T-Shirt"
FLOOD_LIMIT = 200


SCORED = ("ipi", "cohort_size", "pefcr_status", "filled", "trimmed", "impact_multiple", "band", "declared_multiple",
          "filled_multiple")


def scored(products, categories):
    scores = {s["name"]: s for s in score_cohorts(products, categories)}
    return [dict(p, **scores[p["name"]]) for p in products]


def demand_rows(root):
    """(state, cpa_code, gap today, gap after each share in SHARES), for every state file and cohort."""
    root = pathlib.Path(root)
    categories = json.loads((root / "data" / "pefcr_categories.json").read_text(encoding="utf-8"))["categories"]
    products = scored(all_products(str(root / "data")), categories)
    rows = []
    for path in sorted(glob.glob(str(root / "data" / "state_*.json"))):
        state = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        for code in sorted(state["thresholds"]):
            cohort = [p for p in products if p["cpa_code"] == code]
            gaps = [neutral.bins(neutral.demand_shift(cohort, state, share, cpa_code=code), state,
                                 cpa_code=code)["gap_percent"] for share in (0.0,) + SHARES]
            rows.append((state["state_name"], code, *gaps))
    return rows


def supply_case(root, code="C14.14.30", state_file="state_fr.json",
                good="Circular-Local T-Shirt", bad="Linear-Global T-Shirt"):
    """The gap and the two scored products before and after the best-selling products above 100 improve."""
    root = pathlib.Path(root)
    categories = json.loads((root / "data" / "pefcr_categories.json").read_text(encoding="utf-8"))["categories"]
    state = json.loads((root / "data" / state_file).read_text(encoding="utf-8"))
    before = scored(all_products(str(root / "data")), categories)
    above = sorted((p for p in before if p["cpa_code"] == code and p["ipi"] > 100), key=lambda p: -p["sales"])
    movers = {p["name"] for p in above[:IMPROVERS]}
    raw = [{k: v for k, v in p.items() if k not in SCORED} for p in before]
    improved = [dict(p, impacts={k: v * (1 - IMPROVEMENT) for k, v in p["impacts"].items()})
                if p["name"] in movers else p for p in raw]
    after = scored(improved, categories)
    result = {}
    for label, products in (("before", before), ("after", after)):
        cohort = [p for p in products if p["cpa_code"] == code]
        names = {p["name"]: p for p in cohort}
        result[label] = (neutral.bins(cohort, state, cpa_code=code)["gap_percent"],
                         names[good], names[bad])
    return sorted(movers), result


def _state(root, name):
    return json.loads((pathlib.Path(root) / "data" / name).read_text(encoding="utf-8"))


def rate_by_multiple(root, code="C14.14.30"):
    """(r, IPI, rate under state A, rate under state C) at the committed thresholds of the cohort."""
    capped, open_top = _state(root, CAPPED), _state(root, OPEN)
    rows = []
    for r in MULTIPLES:
        ipi = 200 * r / (1 + r)
        rows.append((r, round(ipi, 2), neutral.rate(capped, capped["thresholds"][code], ipi),
                     round(neutral.rate(open_top, open_top["thresholds"][code], ipi), 4)))
    return rows


def tail_case(root, code="C14.14.30"):
    """State name -> (the tail product's IPI, its rate, the gap at the committed thresholds, the re-solved
    thresholds and their gap) when TAIL_PRODUCT's impacts are TAIL_FACTOR times today's."""
    root = pathlib.Path(root)
    categories = json.loads((root / "data" / "pefcr_categories.json").read_text(encoding="utf-8"))["categories"]
    raw = [dict(p, impacts={k: v * TAIL_FACTOR for k, v in p["impacts"].items()}) if p["name"] == TAIL_PRODUCT else p
           for p in all_products(str(root / "data"))]
    cohort = [p for p in scored(raw, categories) if p["cpa_code"] == code]
    tail = next(p for p in cohort if p["name"] == TAIL_PRODUCT)
    result = {}
    for name in (CAPPED, OPEN):
        state = _state(root, name)
        solved = neutral.neutral_thresholds(cohort, state)
        result[state["state_name"]] = (neutral.score(state, tail), round(neutral.rate(state, state["thresholds"][code], tail), 4),
                                       neutral.bins(cohort, state, cpa_code=code)["gap_percent"],
                                       solved["thresholds"], solved["gap_percent"])
    return result


def _probe_score(products, categories, trim=True):
    """The PROBE product's IPI, under the trimmed mean (#26) or, with trim False, the plain mean."""
    saved = scoring.TRIM_SHARE
    scoring.TRIM_SHARE = saved if trim else 0.0
    try:
        return {s["name"]: s["ipi"] for s in score_cohorts(products, categories)}[PROBE]
    finally:
        scoring.TRIM_SHARE = saved


def anchor_case(root):
    """How far one extreme product moves another's score: {"trimmed"|"plain": (PROBE before, PROBE after)},
    when TAIL_PRODUCT's impacts are TAIL_FACTOR times today's."""
    root = pathlib.Path(root)
    categories = json.loads((root / "data" / "pefcr_categories.json").read_text(encoding="utf-8"))["categories"]
    products = all_products(str(root / "data"))
    tail = [dict(p, impacts={k: v * TAIL_FACTOR for k, v in p["impacts"].items()}) if p["name"] == TAIL_PRODUCT else p
            for p in products]
    return {label: (_probe_score(products, categories, trim), _probe_score(tail, categories, trim))
            for label, trim in (("trimmed", True), ("plain", False))}


def flood_case(root):
    """What dirty variants of TAIL_PRODUCT do to PROBE's score, under the trimmed mean and the plain mean:
    {(label, factor): (points PROBE loses to one copy at `factor` times the product's impact, copies needed to
    move it by one point or more, None past FLOOD_LIMIT)} for factor 1 and TAIL_FACTOR."""
    root = pathlib.Path(root)
    categories = json.loads((root / "data" / "pefcr_categories.json").read_text(encoding="utf-8"))["categories"]
    products = all_products(str(root / "data"))
    variant = next(p for p in products if p["name"] == TAIL_PRODUCT)
    result = {}
    for factor in (1.0, TAIL_FACTOR):
        copy = dict(variant, impacts={k: v * factor for k, v in variant["impacts"].items()})
        for label, trim in (("trimmed", True), ("plain", False)):
            before = _probe_score(products, categories, trim)
            def after(n):
                return _probe_score(products + [dict(copy, name=f"Flood {i}") for i in range(n)], categories, trim)
            needed = next((n for n in range(1, FLOOD_LIMIT + 1) if after(n) <= before - 1.0), None)
            result[(label, factor)] = (round(before - after(1), 2), needed)
    return result


def main():
    root = pathlib.Path(__file__).resolve().parents[1]
    print("Gap FMO - CMO at the committed thresholds; units moved from the malus bins to the bonus bins:")
    print(f"{'State':<26} {'Cohort':<10} {'today':>7} {'10 %':>7} {'25 %':>7}")
    for name, code, *gaps in demand_rows(root):
        print(f"{name:<26} {code:<10} " + " ".join(f"{g:>+6.1f}%" for g in gaps))
    movers, result = supply_case(root)
    print(f"\nSupply case, France, T-shirts: {', '.join(movers)} cut their impact by 40 %.")
    for label, (gap, circular, linear) in result.items():
        print(f"  {label:<6}: gap {gap:+.1f} %, Circular-Local {circular:.2f}, Linear-Global {linear:.2f}")
    print("\nOpen top tier, T-shirts, committed thresholds: the rate paid at each impact multiple r (IPI = 200 r / (1 + r)):")
    print(f"  {'r':>5} {'IPI':>7} {'state A':>8} {'state C':>8}")
    for r, ipi, capped, open_top in rate_by_multiple(root):
        print(f"  {r:>5g} {ipi:>7.2f} {capped * 100:>7.1f}% {open_top * 100:>7.1f}%")
    print(f"\nTail case, T-shirts: {TAIL_PRODUCT} at {TAIL_FACTOR:g} times its impact; thresholds solved again.")
    for name, (ipi, paid, gap, thresholds, solved_gap) in tail_case(root).items():
        print(f"  {name}: IPI {ipi:.2f}, pays {paid * 100:.1f} %; gap at today's thresholds {gap:+.1f} %; "
              f"re-solved {thresholds} ({solved_gap:+.1f} %)")
    print(f"\nAnchor case (#26): {PROBE} when {TAIL_PRODUCT} is {TAIL_FACTOR:g} times dirtier, before and after:")
    for label, (before, after) in anchor_case(root).items():
        print(f"  {label:<7} mean: {before:.2f} -> {after:.2f}")
    print(f"\nFlood case (#26): copies of {TAIL_PRODUCT} added to its cohort; points {PROBE} loses to one copy, "
          "and copies needed to move it by one point:")
    for (label, factor), (drop, needed) in flood_case(root).items():
        print(f"  {label:<7} mean, copies at {factor:g} times: {drop:.2f} points, {needed} copies")
    return 0


if __name__ == "__main__":
    sys.exit(main())
