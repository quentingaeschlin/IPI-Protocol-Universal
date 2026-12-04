"""Score every product in data/ against its CPA category, price one case study under several states, and show what each state collects today (CMO) and by IPI bins (FMO)."""
import glob
import json
import os
import statistics
import sys

from src import neutral
from src.scoring import score_cohorts

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
COHORT_MEDIAN = "cohort_median"


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def all_products(data_dir=DATA):
    """Every product of every case study in data/, so a category's cohort spans the files that share it."""
    products = []
    for path in sorted(glob.glob(os.path.join(data_dir, "case_study_*.json"))):
        for product in load(path)["products"]:
            products.append(dict(product, _file=os.path.basename(path)))
    return _median_priced(products)


def _median_priced(products):
    """A product priced `cohort_median` takes the median pre-VAT price of its category's synthetic cohort (#83)."""
    prices = {}
    for product in products:
        if product["_file"].endswith("_synthetic.json"):
            prices.setdefault(product["cpa_code"], []).append(product["base_price_ht"])
    return [dict(p, base_price_ht=round(statistics.median(prices[p["cpa_code"]]), 2))
            if p["base_price_ht"] == COHORT_MEDIAN else p for p in products]


def _rate_text(row):
    """A bin's VAT value, or its range when an open top tier raises it inside the bin (#23)."""
    low, high = round(row["rate"] * 100, 1), round(row["rate_max"] * 100, 1)
    return f"{low:g} %" if high == low else f"{low:g}-{high:g} %"


def compare_tax_models(case_study_path, state_paths, categories_path=None):
    """Print each product of the case study with its IPI and its shelf price under each state."""
    if categories_path is None:
        categories_path = os.path.join(DATA, "pefcr_categories.json")
    case = load(case_study_path)
    categories = load(categories_path)["categories"]
    states = [load(p) for p in state_paths]
    products = all_products(os.path.dirname(os.path.abspath(case_study_path)))
    scored = {s["name"]: s for s in score_cohorts(products, categories)}
    code = case["metadata"]["cpa_code"]

    print(f"\nIPI: {case['metadata']['scenario_name']} (category {code})")
    for state in states:
        ladder = ", ".join(f"{r * 100:g} %" + (" (nominal)" if r == state["nominal_rate"] else "") for r in state["rates"])
        if state.get("open_top"):
            ladder += (f", then +{state['open_top']['step_per_doubling'] * 100:g} points per doubling of the impact, "
                       f"up to {state['open_top']['ceiling'] * 100:g} %")
        print(f"  {state['state_name']}: {ladder}")
        if state["provenance"]["mockup"]:
            print(f"    mock-up: {state['provenance']['mockup']}")
    print()
    header = f"{'Product':<26} | {'IPI':>7} | {'x mean':>6} | {'cohort':>6} | {'PEFCR':<8} | {'Net (HT)':>10}"
    header += "".join(f" | {state['state_name'][:18]:>18}" for state in states)
    print(header)
    print("-" * len(header))
    priced = {p["name"]: p for p in products}
    for product in (priced[p["name"]] for p in case["products"]):
        result = scored[product["name"]]
        if result["ipi"] is None:
            print(f"{product['name']:<26} | refused: {result['refused']}")
            continue
        pefcr = "approved" if result["pefcr_status"] == "approved" else "provis."
        line = (f"{product['name']:<26} | {result['ipi']:>7.2f} | {result['impact_multiple']:>6.2f} | {result['cohort_size']:>6} | "
                f"{pefcr:<8} | €{product['base_price_ht']:>9.2f}")
        for state in states:
            rate = neutral.rate(state, state["thresholds"][code], result)
            line += f" | €{round(product['base_price_ht'] * (1 + rate), 2):>9.2f} ({round(rate * 100, 1):g} %)"
        print(line)
    print("=" * len(header))
    print("x mean is the product's impact as a multiple of its cohort mean (IPI = 200 r / (1 + r)).")
    print("100 is the mean of the category's scored products; lower is better. provis. = no approved PEFCR for the category.")
    print("Prices are in EUR for every state, Switzerland's included, so the states compare on one scale.")

    cohort = [dict(p, **scored[p["name"]]) for p in products if p["cpa_code"] == code]
    print(f"\nIPI bins and receipts on the category's cohort ({len(cohort)} products; sales are illustrative, for the simulation only):")
    for state in states:
        table = neutral.bins(cohort, state, cpa_code=code)
        print(f"\n  {state['state_name']}: CMO at {state['nominal_rate'] * 100:g} % €{table['cmo']:,.2f}; "
              f"FMO by IPI bins €{table['fmo']:,.2f} ({table['gap_percent']:+.1f} %), on the compliant declarations; "
              f"the others pay €{table['not_declared_fmo']:,.2f} against €{table['not_declared_cmo']:,.2f} today "
              f"({table['surplus_percent']:+.1f} % of all receipts)")
        print(f"  {'IPI bin':>14} | {'VAT':>8} | {'products':>8} | {'mean HT':>10} | {'units':>8} | {'receipts':>13}")
        for row in table["bins"]:
            label = f"{'not declared':>14}" if row.get("not_declared") else f"{row['ipi_from']:>6g} - {row['ipi_to']:<5g}"
            print(f"  {label} | {_rate_text(row):>8} | {row['products']:>8} | "
                  f"€{row['mean_price']:>9.2f} | {row['sales']:>8,} | €{row['receipts']:>12,.2f}")


if __name__ == "__main__":
    case = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DATA, "case_study_textile.json")
    states = sys.argv[2:] or [os.path.join(DATA, "state_fr.json"), os.path.join(DATA, "state_ch.json")]
    compare_tax_models(case, states)
