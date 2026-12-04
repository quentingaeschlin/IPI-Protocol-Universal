"""Every figure the dossier quotes (#27), computed by the simulator and written for Quarto.

`python3 tools/results.py` writes `_variables.yml` (the figures quoted in sentences, read by Quarto's `var`
shortcode), `_generated/*.qmd` (the tables, read by `include`) and `figures/*.svg` (the charts, drawn by
tools/plots.py), then checks the claims the texts make on those
figures. `--check` exits 1 when a committed file differs from what this module computes, or a claim fails.
The module computes nothing of its own: it calls main, src and tools, and formats what they return.
"""
import inspect
import json
import math
import pathlib
import re
from decimal import ROUND_HALF_UP, Decimal
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from main import all_products  # noqa: E402
from src import __version__, neutral  # noqa: E402
from src import scoring  # noqa: E402
from src import penalty  # noqa: E402
from src.scoring import score_cohorts, weighted_impact  # noqa: E402
from tools import parameters, provenance, sensitivity, synthesise  # noqa: E402
from src.ipi_calculator import IPICalculator  # noqa: E402

TSHIRTS, BATTERIES, DIAMONDS = "C14.14.30", "C27.20.23", "C32.12.11"
COHORTS = ((TSHIRTS, "T-shirts"), (DIAMONDS, "Diamonds"), (BATTERIES, "E-bike batteries"))
STATES = (("fr", "state_fr.json", "France"), ("ch", "state_ch.json", "Switzerland"),
          ("a", "state_fictive_5bins.json", "Fictive A (5 bins)"), ("b", "state_fictive_7bins.json", "Fictive B (7 bins)"),
          ("c", "state_fictive_open_top.json", "Fictive C (open top)"))
CIRCULAR, LINEAR = "Circular-Local T-Shirt", "Linear-Global T-Shirt"
LONG_LIFE, BUDGET = "Long-Life Commuter Pack", "Budget Import Pack"
BOTSWANA, COAL = "Botswana Solar-Minimizer", "Global Coal-Maximized"
REMOVED = (20, 50)
VAR = re.compile(r"\{\{< var (\w+) >\}\}")
BUCKETS = (0.5, 1.0, 2.0, 3.5, 5.0, 10.0)
# The case studies' own tables (#25): Quarto drops a `var` inside a table cell in the PDF, so these are filled here.
CASE_TABLES = {
    'case_tee': (
        '| Product Name | IPI Score | Service Units | Net Price (excl. Tax) | France (2.1 to 35 %) | Switzerland (2.6 to 20 %) |\n'
        '| :--- | :---: | :---: | :---: | :---: | :---: |\n'
        '| **Circular-Local** | **{{< var circular_ipi >}}** | 90 wears | {{< var tee_net_good >}} | {{< var tee_fr_good >}} ({{< var tee_fr_rate_good >}}) | {{< var tee_ch_good >}} ({{< var tee_ch_rate_good >}}) |\n'
        '| **Linear-Global** | **{{< var linear_ipi >}}** | 20 wears | {{< var tee_net_bad >}} | {{< var tee_fr_bad >}} ({{< var tee_fr_rate_bad >}}) | {{< var tee_ch_bad >}} ({{< var tee_ch_rate_bad >}}) |\n'
    ),
    'case_pack': (
        '| Product | IPI | kWh delivered | Net (HT) | France (2.1 to 35 %) | Switzerland (2.6 to 20 %) |\n'
        '| :--- | :---: | :---: | :---: | :---: | :---: |\n'
        '| **Long-Life Commuter Pack** | **{{< var longlife_ipi >}}** | {{< var longlife_kwh >}} | {{< var pack_net_good >}} | {{< var pack_fr_good >}} ({{< var pack_fr_rate_good >}}) | {{< var pack_ch_good >}} ({{< var pack_ch_rate_good >}}) |\n'
        '| **Budget Import Pack** | **{{< var budget_ipi >}}** | {{< var budget_kwh >}} | {{< var pack_net_bad >}} | {{< var pack_fr_bad >}} ({{< var pack_fr_rate_bad >}}) | {{< var pack_ch_bad >}} ({{< var pack_ch_rate_bad >}}) |\n'
    ),
    'case_stone': (
        '| Product Origin | IPI Score | Service Unit | Net Price (HT) | France (2.1 to 35 %) | Switzerland (2.6 to 20 %) |\n'
        '| :--- | :---: | :---: | :---: | :---: | :---: |\n'
        '| **Botswana (Solar)** | **{{< var botswana_ipi >}}** | 1 carat | {{< var stone_net_good >}} | {{< var stone_fr_good >}} ({{< var stone_fr_rate_good >}}) | {{< var stone_ch_good >}} ({{< var stone_ch_rate_good >}}) |\n'
        '| **Global (Coal)** | **{{< var coal_ipi >}}** | 1 carat | {{< var stone_net_bad >}} | {{< var stone_fr_bad >}} ({{< var stone_fr_rate_bad >}}) | {{< var stone_ch_bad >}} ({{< var stone_ch_rate_bad >}}) |\n'
    ),
}
CLEAN_COPIES, CLEAN_SHARE, CLEAN_SEARCH = 10, 0.05, 100
TAIL_POINTS = (2.0, 3.5, 5.0, 10.0)
STATE_TODAY = {"fr": "{today} (CGI art. 278–281, 2026)", "ch": "{today} (MWSTG, since 1 January 2024)",
               "a": "none, a mock-up", "b": "none, a mock-up, stretched on purpose",
               "c": "none, a mock-up: state A with an open top tier"}
WEIGHTS_SHOWN = (("climate_change", "Climate Change", "kg CO2 eq"),
                 ("particulate_matter", "Fine Particulate Matter", "disease incidence"),
                 ("water_use", "Water Use", "m3 world eq"), ("land_use", "Land Use", "pt (dimensionless)"),
                 ("resource_use_minerals_metals", "Resource Depletion (Minerals)", "kg Sb eq"),
                 ("acidification", "Acidification", "mol H+ eq"))


def euro(x):
    """Euros to the cent, halves rounded up as a till does."""
    cents = Decimal(repr(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"€{cents:,.2f}"


def pct(x):
    """A gap: signed, one decimal; a gap that rounds to nothing is 0.0 %."""
    return "0.0 %" if round(x, 1) == 0 else f"{x:+.1f} %"


def rate(x):
    """A VAT rate as a state writes it: 5.5 %, 20 %, 28.6 %."""
    return f"{round(x * 100, 1):g} %"


def score_round(x):
    """A score or count as the whitepaper quotes it: a whole number (#35)."""
    return f"{x:.0f}"


def num(x, places=2):
    return f"{x:.{places}f}"


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def _scored(products, categories):
    return {s["name"]: s for s in score_cohorts(products, categories)}


def _cohort(products, scored, code):
    return [dict(p, **scored[p["name"]]) for p in products if p["cpa_code"] == code]


def cohort_for(code):
    """The scored products of one category, each with its IPI, its DQR split (#87), price and sales."""
    categories = load("pefcr_categories.json")["categories"]
    products = all_products(str(ROOT / "data"))
    return _cohort(products, _scored(products, categories), code)


def _shelf(state, code, price, product):
    return round(price * (1 + neutral.rate(state, state["thresholds"][code], product)), 2)


def _spearman(xs, ys):
    def ranks(values):
        order = sorted(range(len(values)), key=lambda i: values[i])
        out = [0] * len(values)
        for rank, i in enumerate(order):
            out[i] = rank
        return out
    a, b, n = ranks(xs), ranks(ys), len(xs)
    return 1 - 6 * sum((x - y) ** 2 for x, y in zip(a, b)) / (n * (n * n - 1))


def _normal_tail(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def _table(header, rows, align=None):
    align = align or [":---"] * len(header)
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join(align) + " |"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def sources_table():
    """One block per data file, from its own provenance (#32), as a list so nothing overflows in print (#42)."""
    blocks = []
    for path in provenance.data_files(ROOT):
        record = json.loads(path.read_text(encoding="utf-8"))["provenance"]
        blocks.append(f"- **{record['title']}**\\\n"
                      f"  `{path.name}` · last changed {record['date']} · mock-up: {'yes' if record['mockup'] else 'no'}"
                      f" · checksum `{record['checksum'][:12]}`\\\n"
                      f"  Sources: {'; '.join(record['sources']).rstrip('.')}.\n")
    return "\n".join(blocks)


def in_unit(value, unit):
    """A parameter's value as a reader expects it (#42)."""
    if unit in ("share", "rate"):
        return f"{value * 100:g} %"
    if unit == "factor":
        return f"{value:.1f}"
    if unit == "percentile":
        return f"{value:g}th percentile"
    if unit == "score":
        return f"{value:g}"
    return f"{value:g} {unit}"


def parameters_table():
    """One block per Protocol parameter, with the code that implements it or "not implemented" (#33, #42)."""
    blocks = []
    for name, entry in parameters.table(ROOT).items():
        code = ("Implemented by " + ", ".join(f"`{ref}`" for ref in entry["implemented_by"]) + "."
                if entry["implemented_by"] else "**Not implemented.**")
        blocks.append(f"- **{entry['meaning']}**\\\n  `{name}` = {in_unit(entry['value'], entry['unit'])}\\\n  {code}\n")
    return "\n".join(blocks)


def _ladder(rates):
    return " / ".join(f"{round(r * 100, 1):g}" for r in rates) + " %"


def _shape(bounds):
    return " / ".join(f"{b:g}" for b in bounds)


def _multiple(product, centre):
    """A flagship product's impact per functional unit, as a multiple of its category's centre (#33)."""
    key = next(iter(centre["per_unit"]))
    return f"{product['impacts'][key] / product['functional_unit'] / centre['per_unit'][key]:.2g}"


BAND_LABEL = {"excellent": "excellent", "very_good": "very good", "good": "good", "fair": "fair", "poor": "poor"}
BAND_RANGE = {"excellent": "up to 1.5", "very_good": "1.5 to 2.0", "good": "2.0 to 3.0", "fair": "3.0 to 4.0",
              "poor": "above 4.0"}


def penalty_ladders(v, t, states):
    """Each state's penalty ladder and non-declaration rate (#87), and the table of PEF levels for France."""
    rows = []
    for key, _, label in STATES:
        ladder = penalty.check(states[key])
        ndr = states[key]["non_declaration_rate"]
        rows.append([label.split(" (")[0].replace("Fictive ", "Fictive state ")]
                    + [f"{penalty.factor(states[key], band):g}" for band in ("excellent",) + penalty.RUNGS]
                    + [rate(max(states[key]["rates"] + ([states[key]["open_top"]["ceiling"]] if states[key].get("open_top") else [])))
                       if states[key].get("open_top") else rate(max(states[key]["rates"])), rate(ndr)])
        for band in penalty.RUNGS:
            v[f"{key}_penalty_{band}"] = f"{ladder[band]:g}"
            v[f"{key}_penalty_{band}_pct"] = f"{(ladder[band] - 1) * 100:g} %"
        v[f"{key}_ndr"] = rate(ndr)
    t["penalty_ladders"] = _table(["State", "Excellent", "Very good", "Good", "Highest rate a declarer pays",
                                   "Not declared"], rows)
    fr = states["fr"]
    t["dqr_bands"] = _table(["PEF data quality level", "DQR", "In France"],
                            [[BAND_LABEL[b].capitalize(), BAND_RANGE[b],
                              f"factor {penalty.factor(fr, b):g}" if b in ("excellent",) + penalty.RUNGS
                              else f"not compliant: {rate(fr['non_declaration_rate'])}"]
                             for b in ("excellent", "very_good", "good", "fair", "poor")]
                            + [["A required impact category left out", "any", f"{rate(fr['non_declaration_rate'])}"]])
    v["penalty_order"] = penalty.ORDER.replace("very_good", "very good")
    v["compliant_dqr"] = f"{scoring.COMPLIANT_DQR:.1f}"


def non_declaration(v, t, claims, states, cohorts, products, categories):
    """The non-declaration rung (#87): who pays it in each cohort, and that it is above anything a declarer pays."""
    rows = []
    silent = {"name": "Silent T-shirt", "cpa_code": TSHIRTS, "unit_type": categories[TSHIRTS]["unit_type"],
              "functional_unit": categories[TSHIRTS]["synthetic_centre"]["units"], "dqr": 1.3, "impacts": {},
              "base_price_ht": 1.0, "sales": 1}
    silent_scored = _scored(products + [silent], categories)[silent["name"]]
    v["silent_ipi"] = num(silent_scored["ipi"])
    counts = [sum(1 for p in cohorts[code] if not p["compliant"]) for code, _ in COHORTS]
    v["not_compliant_tshirts"], v["not_compliant_diamonds"], v["not_compliant_batteries"] = (str(c) for c in counts)
    v["not_compliant_total"] = str(sum(counts))
    v["cohort_products_total"] = str(sum(len(cohorts[code]) for code, _ in COHORTS))
    for key, _, label in STATES:
        state = states[key]
        worst_declarer = max(neutral.rate(state, state["thresholds"][code], p)
                             for code, _ in COHORTS for p in cohorts[code] if p["compliant"])
        paid = neutral.rate(state, state["thresholds"][TSHIRTS], silent_scored)
        rows.append([label.split(" (")[0].replace("Fictive ", "Fictive state "), rate(worst_declarer), rate(paid)])
        claims.append((f"under {label}, not declaring costs more than any declaration in the three cohorts",
                       paid > worst_declarer))
    t["non_declaration"] = _table(["State", "The worst declarer in the three cohorts pays", "Not declared"], rows)


def inputs(v, t, states, categories, products):
    """The inputs and parameters the texts name, from the data files and the code (#33)."""
    table = parameters.table(ROOT)
    top = table["scale_top"]["value"]
    v["scale_top"], v["scale_mean"] = f"{top:g}", f"{top / 2:g}"
    v["scale_bottom"] = f"{scoring.bounded_score(0.0, 1.0):g}"
    v["neutral_target"] = f"{inspect.signature(neutral.neutral_thresholds).parameters['target'].default:.1f}"
    penalty_ladders(v, t, states)
    for name, multiple in (("double", 2.0), ("triple", 3.0), ("tenfold", 10.0)):
        v[f"score_at_{name}"] = f"{scoring.bounded_score(multiple, 1.0):.0f}"
    v["validity_months"] = f"{table['certification_validity']['value']:g}"
    v["warning_days"] = f"{table['expiry_warning']['value']:g}"
    v["vat_ceiling"] = rate(table["vat_ceiling"]["value"])
    v["ef_categories"] = str(len(IPICalculator.WEIGHTING_FACTORS))
    weights = IPICalculator.WEIGHTING_FACTORS
    others = [w for k, w in weights.items() if k not in {key for key, _, _ in WEIGHTS_SHOWN}]
    t["weights"] = _table(["Impact Category", "Weight (%)", "Unit"],
                          [[f"**{label}**", f"{weights[key]:.2f}", unit] for key, label, unit in WEIGHTS_SHOWN]
                          + [[f"*Other {len(others)} categories...*", f"*{sum(others):.2f}*", "-"]])
    for key, state in states.items():
        today = [r for r in state["rates"] if r <= state["nominal_rate"]]
        projected = [r for r in state["rates"] if r > state["nominal_rate"]]
        v[f"{key}_nominal"] = rate(state["nominal_rate"])
        v[f"{key}_ladder"] = _ladder(state["rates"])
        v[f"{key}_today"] = _ladder(today)
        v[f"{key}_projected"] = _ladder(projected)
        v[f"{key}_shape"] = _shape(state["design_thresholds"])
        v[f"{key}_top_rate"] = rate(state["rates"][-1])
        v[f"{key}_bins"] = str(len(state["rates"]))
    top_tier = states["c"]["open_top"]
    v["open_top_step"] = f"{top_tier['step_per_doubling'] * 100:g}"
    v["open_top_ceiling"] = rate(top_tier["ceiling"])
    rows = []
    for key, name, label in STATES:
        state = states[key]
        ladder = " / ".join(f"{round(r * 100, 1):g}" + ("*" if r == state["nominal_rate"] else "") for r in state["rates"]) + " %"
        if state.get("open_top"):
            ladder += (f", then +{v['open_top_step']} points per doubling of the impact, up to {v['open_top_ceiling']} "
                       "(@sec-vat-open-top)")
        today = ", ".join(rate(r) for r in state["rates"] if r <= state["nominal_rate"])
        state_label = label.split(" (")[0].replace("Fictive ", "Fictive state ")
        rows.append([f"{state_label} (`data/{name}`)", STATE_TODAY[key].format(today=today), ladder,
                     _shape(state["design_thresholds"])])
    t["states"] = _table(["State", "Rates the state has today", "FMO ladder in this repository (nominal starred)",
                          "Design shape (IPI upper bounds)"], rows)
    v["demand_small"], v["demand_large"] = (rate(s) for s in sensitivity.SHARES)
    cuts = [cut for _, cut, _, _ in synthesise.DQR_CUTS]
    shares = [(BAND_LABEL[band], (cut - low) * 100) for (band, cut, _, _), low in zip(synthesise.DQR_CUTS, [0.0] + cuts)]
    v["dqr_shares_phrase"] = (", ".join(f"{label} for {share:.0f} %" for label, share in shares[:-1])
                              + f" and {shares[-1][0]} for {shares[-1][1]:.0f} %")
    v["dqr_shares"] = " / ".join(f"{share:.0f} %" for _, share in shares)
    v["impact_sd"], v["impact_floor"] = f"{synthesise.IMPACT_SD:g}", f"{synthesise.IMPACT_FLOOR:g}"
    v["impact_mean"] = f"{synthesise.IMPACT_MEAN:g}"
    v["m_median"] = f"{synthesise.FLOOR + (1 - synthesise.FLOOR):g}"
    centre = {code: row["synthetic_centre"] for code, row in categories.items()}
    by_name = {p["name"]: p for p in products}
    for tag, name, code in (("circular", CIRCULAR, TSHIRTS), ("linear", LINEAR, TSHIRTS),
                            ("longlife", LONG_LIFE, BATTERIES), ("budget", BUDGET, BATTERIES)):
        v[f"{tag}_drawn_at"] = _multiple(by_name[name], centre[code])
    v["battery_centre_units"] = f"{centre[BATTERIES]['units']:,g}"
    v["tshirt_centre_units"] = f"{centre[TSHIRTS]['units']:g}"
    v["batteries_scored_categories"] = str(len(categories[BATTERIES]["required_categories"]))


def compute():
    """(variables, tables, claims): the figures quoted in sentences, the tables, and the claims on them."""
    categories = load("pefcr_categories.json")["categories"]
    products = all_products(str(ROOT / "data"))
    scored = _scored(products, categories)
    states = {key: load(name) for key, name, _ in STATES}
    v, t, claims = {"version": __version__}, {}, []
    t["sources"] = sources_table()
    t["parameters"] = parameters_table()
    inputs(v, t, {key: load(name) for key, name, _ in STATES}, categories, products)
    by_name = {p["name"]: p for p in products}

    # Cohorts.
    synthetic = {code: [p for p in products if p["cpa_code"] == code and p["_file"].endswith("_synthetic.json")]
                 for code, _ in COHORTS}
    v["cohort_size"] = str(scored[CIRCULAR]["cohort_size"])
    v["synthetic_count"] = str(len(synthetic[TSHIRTS]))
    v["tshirt_penalised"] = str(sum(1 for p in products if p["cpa_code"] == TSHIRTS and scored[p["name"]]["band"] != "excellent"))
    claims.append(("every cohort has the same size",
                   len({scored[n]["cohort_size"] for n in (CIRCULAR, LONG_LIFE, BOTSWANA)}) == 1))

    # The flagship products.
    for key, name in (("circular", CIRCULAR), ("linear", LINEAR), ("longlife", LONG_LIFE), ("budget", BUDGET),
                      ("botswana", BOTSWANA), ("coal", COAL)):
        v[f"{key}_ipi"] = num(scored[name]["ipi"])
        v[f"{key}_multiple"] = num(scored[name]["impact_multiple"])
        v[f"{key}_multiple_pct"] = f"{scored[name]['impact_multiple'] * 100:.0f} %"
        v[f"{key}_dqr"], v[f"{key}_band"] = f"{scored[name]['dqr']:g}", BAND_LABEL[scored[name]["band"]]
        v[f"{key}_fr_seen"] = num(neutral.score(states["fr"], scored[name]))
    coal_vs_botswana = (weighted_impact(by_name[COAL]["impacts"], by_name[COAL]["functional_unit"])
                        / weighted_impact(by_name[BOTSWANA]["impacts"], by_name[BOTSWANA]["functional_unit"]))
    v["coal_vs_botswana"] = num(coal_vs_botswana, 1)
    v["coal_ipi_round"] = f"{scored[COAL]['ipi']:.0f}"
    v["botswana_ipi_round"] = f"{scored[BOTSWANA]['ipi']:.0f}"
    for key, name in (("circular", CIRCULAR), ("linear", LINEAR), ("longlife", LONG_LIFE), ("budget", BUDGET)):
        v[f"{key}_ipi_round"] = score_round(scored[name]["ipi"])

    # The representative T-shirt, scored inside its cohort.
    centre = categories[TSHIRTS]["synthetic_centre"]
    units = centre["units"]
    rp = {"name": "Representative T-shirt", "cpa_code": TSHIRTS, "unit_type": categories[TSHIRTS]["unit_type"],
          "functional_unit": units, "dqr": 1.3, "base_price_ht": centre["price"]["mean"], "sales": 1,
          "impacts": {k: value * units for k, value in centre["per_unit"].items()}}
    rp_scored = _scored(products + [rp], categories)[rp["name"]]
    v["rp_ipi"] = num(rp_scored["ipi"])
    v["rp_mean_over"] = f"{(1 / rp_scored['impact_multiple'] - 1) * 100:.0f} %"
    v["rp_mean_ratio"] = num(1 / rp_scored["impact_multiple"], 3)
    whole = weighted_impact(rp["impacts"], units)
    v["silence_ratio"] = num(weighted_impact({"climate_change": rp["impacts"]["climate_change"]}, units) / whole, 3)

    # Who is in the cohort.
    others = [p for p in products if p not in synthetic[TSHIRTS]]
    for n in REMOVED:
        v[f"circular_without_{n}"] = num(_scored(others + synthetic[TSHIRTS][:-n], categories)[CIRCULAR]["ipi"])
    clean = [dict(by_name[CIRCULAR], name=f"Clean {i}",
                  impacts={k: x * CLEAN_SHARE for k, x in by_name[CIRCULAR]["impacts"].items()}) for i in range(CLEAN_COPIES)]
    with_clean = _scored(products + clean, categories)[CIRCULAR]["ipi"]
    v["circular_with_clean"] = num(with_clean)
    fr_t = load("state_fr.json")["thresholds"][TSHIRTS]
    v["clean_rate_before"] = rate(neutral.rate(load("state_fr.json"), fr_t, scored[CIRCULAR]))
    v["clean_rate_after"] = rate(neutral.rate(load("state_fr.json"), fr_t, with_clean))
    needed = None
    for n in range(1, CLEAN_SEARCH + 1):
        more = [dict(by_name[CIRCULAR], name=f"Clean {i}",
                     impacts={k: x * CLEAN_SHARE for k, x in by_name[CIRCULAR]["impacts"].items()}) for i in range(n)]
        moved = _scored(products + more, categories)[CIRCULAR]
        if neutral.rate(load("state_fr.json"), fr_t, moved) != neutral.rate(load("state_fr.json"), fr_t, scored[CIRCULAR]):
            needed = (n, moved)
            break
    claims.append(("enough clean entrants move the Circular-Local shirt into another French bin", needed is not None))
    if needed:
        v["clean_copies_to_move"] = str(needed[0])
        v["clean_rate_moved"] = rate(neutral.rate(load("state_fr.json"), fr_t, needed[1]))
    v["clean_copies"] = str(CLEAN_COPIES)
    v["removed_small"], v["removed_large"] = (str(n) for n in REMOVED)
    v["clean_share"] = f"{CLEAN_SHARE * 100:g} %"

    # The curve.
    v["slope_half"] = f"{200 / 1.5 ** 2:.0f}"
    v["slope_ten"] = num(200 / 11 ** 2)

    # Shelf prices.
    cohorts = {code: _cohort(products, scored, code) for code, _ in COHORTS}
    non_declaration(v, t, claims, states, cohorts, products, categories)
    for code, good, bad, tag in ((TSHIRTS, CIRCULAR, LINEAR, "tee"), (BATTERIES, LONG_LIFE, BUDGET, "pack"),
                                 (DIAMONDS, BOTSWANA, COAL, "stone")):
        g, b = by_name[good], by_name[bad]
        fr, ch = states["fr"], states["ch"]
        cmo_g, cmo_b = round(g["base_price_ht"] * (1 + fr["nominal_rate"]), 2), round(b["base_price_ht"] * (1 + fr["nominal_rate"]), 2)
        fmo_g, fmo_b = (_shelf(fr, code, g["base_price_ht"], scored[good]),
                        _shelf(fr, code, b["base_price_ht"], scored[bad]))
        v.update({f"{tag}_net_good": euro(g["base_price_ht"]), f"{tag}_net_bad": euro(b["base_price_ht"]),
                  f"{tag}_cmo_good": euro(cmo_g), f"{tag}_cmo_bad": euro(cmo_b),
                  f"{tag}_cmo_gap": euro(abs(cmo_g - cmo_b)),
                  f"{tag}_fr_good": euro(fmo_g), f"{tag}_fr_bad": euro(fmo_b), f"{tag}_fr_gap": euro(abs(fmo_g - fmo_b)),
                  f"{tag}_fr_rate_good": rate(neutral.rate(fr, fr["thresholds"][code], scored[good])),
                  f"{tag}_fr_rate_bad": rate(neutral.rate(fr, fr["thresholds"][code], scored[bad])),
                  f"{tag}_ch_good": euro(_shelf(ch, code, g["base_price_ht"], scored[good])),
                  f"{tag}_ch_bad": euro(_shelf(ch, code, b["base_price_ht"], scored[bad])),
                  f"{tag}_ch_rate_good": rate(neutral.rate(ch, ch["thresholds"][code], scored[good])),
                  f"{tag}_ch_rate_bad": rate(neutral.rate(ch, ch["thresholds"][code], scored[bad]))})
        if cmo_g != cmo_b:
            v[f"{tag}_closed"] = f"{(1 - abs(fmo_g - fmo_b) / abs(cmo_g - cmo_b)) * 100:.0f} %"
        r_good = neutral.rate(fr, fr["thresholds"][code], scored[good])
        r_bad = neutral.rate(fr, fr["thresholds"][code], scored[bad])
        v[f"{tag}_fr_points"] = f"{(r_bad - r_good) * 100:g}"
        v[f"{tag}_inversion"] = num((1 + r_bad) / (1 + r_good))
        v[f"{tag}_inversion_pct"] = f"{((1 + r_bad) / (1 + r_good) - 1) * 100:.0f} %"
        v[f"{tag}_factor_good"], v[f"{tag}_factor_bad"] = f"{1 + r_good:g}", f"{1 + r_bad:g}"
        v[f"{tag}_cost_ratio"] = num(g["base_price_ht"] / b["base_price_ht"])
        v[f"{tag}_net_gap"] = euro(abs(g["base_price_ht"] - b["base_price_ht"]))
        if tag == "stone":
            v["stone_advantage"] = euro(fmo_b - fmo_g)
        ch_g, ch_b = (_shelf(ch, code, g["base_price_ht"], scored[good]),
                      _shelf(ch, code, b["base_price_ht"], scored[bad]))
        r_good_ch = neutral.rate(ch, ch["thresholds"][code], scored[good])
        r_bad_ch = neutral.rate(ch, ch["thresholds"][code], scored[bad])
        v[f"{tag}_median"] = euro(g["base_price_ht"])
        v[f"{tag}_fr_saving"], v[f"{tag}_ch_saving"] = euro(fmo_b - fmo_g), euro(ch_b - ch_g)
        v[f"{tag}_fr_saving_pct"] = f"{(1 - fmo_g / fmo_b) * 100:.1f} %"
        v[f"{tag}_ch_saving_pct"] = f"{(1 - ch_g / ch_b) * 100:.1f} %"
        v[f"{tag}_fr_break_even"] = f"{neutral.break_even(r_good, r_bad) * 100:.1f} %"
        shelf = 100.0  # any equal shelf price, VAT included
        claims.append((f"at an equal shelf price the cleaner {tag} keeps the break-even premium more before VAT",
                       abs((shelf / (1 + r_good)) / (shelf / (1 + r_bad)) - 1 - neutral.break_even(r_good, r_bad)) < 1e-12))
        v[f"{tag}_ch_break_even"] = f"{neutral.break_even(r_good_ch, r_bad_ch) * 100:.1f} %"
        claims.append((f"the two {tag} products share their cohort's median price",
                       g["base_price_ht"] == b["base_price_ht"]))
        claims.append((f"at the same price, the cleaner {tag} is cheaper at the till in France and in Switzerland",
                       fmo_g < fmo_b and ch_g < ch_b))
    fr = states["fr"]
    v["inversion_extremes"] = num((1 + fr["rates"][-1]) / (1 + fr["rates"][0]))
    for key, _, label in STATES:
        rates = states[key]["rates"]
        table = neutral.break_even_table(states[key])
        t[f"break_even_{key}"] = _table(["Cleaner product's rate"] + [f"against {rate(r)}" for r in rates[1:]],
                                        [[rate(low)] + ["–" if cell is None else f"{cell * 100:.1f} %" for cell in row[1:]]
                                         for low, row in zip(rates[:-1], table[:-1])])
    claims.append(("the cleaner diamond wins at the till",
                   _shelf(fr, DIAMONDS, by_name[BOTSWANA]["base_price_ht"], scored[BOTSWANA])
                   < _shelf(fr, DIAMONDS, by_name[COAL]["base_price_ht"], scored[COAL])))
    lg, bd = by_name[LONG_LIFE], by_name[BUDGET]
    for tag, product, name in (("longlife", lg, LONG_LIFE), ("budget", bd, BUDGET)):
        net = product["base_price_ht"] / product["functional_unit"]
        v[f"{tag}_per_kwh_net"] = euro(net)
        v[f"{tag}_per_kwh_fr"] = euro(_shelf(fr, BATTERIES, product["base_price_ht"], scored[name]) / product["functional_unit"])
        v[f"{tag}_kwh"] = f"{product['functional_unit']:g}"

    # Receipts per state and cohort.
    gaps, ks, surplus = {}, [], {}
    for key, _, label in STATES:
        for code, _ in COHORTS:
            table = neutral.bins(cohorts[code], states[key], cpa_code=code)
            gaps[(key, code)] = table["gap_percent"]
            surplus[(key, code)] = table["surplus_percent"]
            ks.append(neutral.neutral_thresholds(cohorts[code], states[key])["k"])
            tag = f"{key}_{code.replace('.', '_')}"
            v[f"{tag}_gap"], v[f"{tag}_cmo"], v[f"{tag}_fmo"] = pct(table["gap_percent"]), euro(table["cmo"]), euro(table["fmo"])
    v["pairs"] = str(len(gaps))
    v["surplus_fr_tshirts"] = pct(surplus[("fr", TSHIRTS)])
    v["surplus_low"], v["surplus_high"] = (f"{x:.1f} %" for x in (min(surplus.values()), max(surplus.values())))
    v["surplus_real_low"], v["surplus_real_high"] = (f"{x:.1f} %" for x in (
        min(s for (key, _), s in surplus.items() if key in ("fr", "ch")),
        max(s for (key, _), s in surplus.items() if key in ("fr", "ch"))))
    t["surplus"] = _table(["Cohort"] + [label for _, _, label in STATES],
                          [[f"{label} ({code})"] + [pct(surplus[(key, code)]) for key, _, _ in STATES] for code, label in COHORTS])
    v["max_gap"] = f"{max(abs(g) for g in gaps.values()):.1f} %"
    v["k_min"], v["k_max"] = num(min(ks), 3), num(max(ks), 3)
    v["states_count"] = str(len(STATES))
    claims.append(("every state and cohort pair is within 5 % of neutral", max(abs(g) for g in gaps.values()) <= 5.0))
    t["gaps"] = _table(["Cohort"] + [label for _, _, label in STATES],
                       [[f"{label} ({code})"] + [pct(gaps[(key, code)]) for key, _, _ in STATES] for code, label in COHORTS])

    # The bins of the T-shirt cohort under France and fictive state B.
    for key in ("fr", "b"):
        state, bounds, low, rows = states[key], states[key]["thresholds"][TSHIRTS], None, []
        for r, high in zip(state["rates"], bounds):
            label = rate(r) + (" (nominal)" if r == state["nominal_rate"] else "")
            if r > state["nominal_rate"] and key == "fr":
                label += " (projected)"
            rows.append([f"up to {high:.1f}" if low is None else f"{low:.1f} to {high:g}" if high == 200 else
                         f"{low:.1f} to {high:.1f}", label])
            low = high
        t[f"bins_{key}_tshirts"] = _table(["IPI bin", "VAT rate"], rows)
    shirts = [[name, v[f"{tag}_ipi"], euro(by_name[name]["base_price_ht"]),
               f"{euro(_shelf(fr, TSHIRTS, by_name[name]['base_price_ht'], scored[name]))} "
               f"({rate(neutral.rate(fr, fr['thresholds'][TSHIRTS], scored[name]))})",
               f"{euro(_shelf(states['b'], TSHIRTS, by_name[name]['base_price_ht'], scored[name]))} "
               f"({rate(neutral.rate(states['b'], states['b']['thresholds'][TSHIRTS], scored[name]))})"]
              for name, tag in ((CIRCULAR, "circular"), (LINEAR, "linear"))]
    t["shelf_fr_b_tshirts"] = _table(["Product Name", "IPI", "Net (HT)", "Shelf price, France", "Shelf price, fictive B"], shirts)
    bounds = fr["thresholds"][TSHIRTS]
    v["fr_tshirt_nominal_from"], v["fr_tshirt_nominal_to"] = f"{bounds[2]:.1f}", f"{bounds[3]:.1f}"
    v["fr_tshirt_25_to"] = f"{bounds[4]:.1f}"
    v["fr_good_score"] = num(scoring.bounded_score(penalty.factor(fr, "good"), 1.0))
    for tag, score in (("100", 100.0), ("good", scoring.bounded_score(penalty.factor(fr, "good"), 1.0))):
        r = neutral.rate(fr, bounds, score)
        i = fr["rates"].index(r)
        v[f"fr_rate_at_{tag}"] = rate(r) + (" (nominal)" if r == fr["nominal_rate"] else " (projected)" if r > fr["nominal_rate"] else "")
        v[f"fr_bin_at_{tag}"] = f"{bounds[i - 1]:.1f} to {bounds[i]:.1f}" if i else f"up to {bounds[i]:.1f}"
    t["fr_thresholds_tshirts"] = _table(["IPI up to", "VAT rate"],
                                        [[f"{high:.1f}" if high < 200 else "200",
                                          rate(r) + (" (nominal)" if r == fr["nominal_rate"] else
                                                     " (projected)" if r > fr["nominal_rate"] else "")]
                                         for r, high in zip(fr["rates"], bounds)])

    # When the market moves.
    rows = sensitivity.demand_rows(ROOT)
    v["demand_fr_tshirts_10"] = pct(next(r[3] for r in rows if r[0] == "France" and r[1] == TSHIRTS))
    v["demand_fr_tshirts_25"] = pct(next(r[4] for r in rows if r[0] == "France" and r[1] == TSHIRTS))
    v["demand_fr_tshirts_10_abs"] = v["demand_fr_tshirts_10"].lstrip("+-")
    v["demand_fr_tshirts_25_abs"] = v["demand_fr_tshirts_25"].lstrip("+-")
    v["demand_fr_batteries_10"] = pct(next(r[3] for r in rows if r[0] == "France" and r[1] == BATTERIES))
    v["demand_fr_batteries_10_abs"] = v["demand_fr_batteries_10"].lstrip("+-")
    for i, share in ((2, "today"), (3, "10"), (4, "25")):
        values = sorted((r[i] for r in rows), key=abs) if share != "today" else sorted(r[i] for r in rows)
        v[f"demand_{share}_range"] = f"{values[0]:+.1f} to {values[-1]:+.1f} %"
        v[f"demand_{share}_abs_range"] = f"{abs(values[0]):.1f} to {abs(values[-1]):.1f} %"
    claims.append(("receipts fall as demand moves, in every pair", all(r[2] > r[3] > r[4] for r in rows)))
    t["demand"] = _table(["Units moved to the bonus bins", "France, T-shirts", f"All {len(rows)} pairs"],
                         [["none (today)", pct(next(r[2] for r in rows if r[0] == "France" and r[1] == TSHIRTS)),
                           v["demand_today_range"]],
                          ["10 %", v["demand_fr_tshirts_10"], v["demand_10_range"]],
                          ["25 %", v["demand_fr_tshirts_25"], v["demand_25_range"]]])
    movers, supply = sensitivity.supply_case(ROOT)
    v["supply_improvers"], v["supply_cut"] = str(sensitivity.IMPROVERS), f"{sensitivity.IMPROVEMENT * 100:g} %"
    v["supply_gap"] = pct(supply["after"][0])
    v["supply_circular_before"], v["supply_circular_after"] = num(supply["before"][1]["ipi"]), num(supply["after"][1]["ipi"])
    v["supply_linear_before"], v["supply_linear_after"] = num(supply["before"][2]["ipi"]), num(supply["after"][2]["ipi"])

    # The race, on each case (#36): the best sellers above 100 improve; the clean product, unchanged, is measured again.
    france = states["fr"]
    for key, code, good, bad in (("tee", TSHIRTS, CIRCULAR, LINEAR), ("pack", BATTERIES, LONG_LIFE, BUDGET),
                                 ("stone", DIAMONDS, BOTSWANA, COAL)):
        _, race = sensitivity.supply_case(ROOT, code=code, good=good, bad=bad)
        before, after = race["before"][1], race["after"][1]
        v[f"race_{key}_before"], v[f"race_{key}_after"] = score_round(before["ipi"]), score_round(after["ipi"])
        v[f"race_{key}_rate_before"] = rate(neutral.rate(france, france["thresholds"][code], before))
        v[f"race_{key}_rate_after"] = rate(neutral.rate(france, france["thresholds"][code], after))
        v[f"race_{key}_gap"] = pct(race["after"][0])
        v[f"race_{key}_bad_before"], v[f"race_{key}_bad_after"] = (score_round(race["before"][2]["ipi"]),
                                                                    score_round(race["after"][2]["ipi"]))
        v[f"race_{key}_bad_rate_before"] = rate(neutral.rate(france, france["thresholds"][code], race["before"][2]))
        v[f"race_{key}_bad_rate_after"] = rate(neutral.rate(france, france["thresholds"][code], race["after"][2]))
        claims.append((f"an unchanged {key} scores worse when its competitors improve", after["ipi"] > before["ipi"]))

    # The open top tier.
    multiples = sensitivity.rate_by_multiple(ROOT)
    by_r = {r: (ra, rc) for r, _, ra, rc in multiples}
    claims.append(("under state A's T-shirt bins, five and twenty times the mean both pay the top rate",
                   by_r[5.0][0] == by_r[20.0][0] == states["a"]["rates"][-1]))
    t["open_top"] = _table(["Impact multiple r"] + [f"{r:g}" for r, *_ in multiples],
                           [["IPI"] + [num(ipi) for _, ipi, _, _ in multiples],
                            ["State A"] + [rate(a) for *_, a, _ in multiples],
                            ["State C"] + [rate(c) for *_, c in multiples]])
    tops = [states["a"]["thresholds"][code][-2] for code, _ in COHORTS]
    declared = {code: [p for p in cohorts[code] if p["compliant"]] for code, _ in COHORTS}
    worst = [max(neutral.score(states["a"], p) for p in declared[code]) for code, _ in COHORTS]
    v["a_top_from_low"], v["a_top_from_high"] = f"{min(tops):.1f}", f"{max(tops):.1f}"
    v["worst_tshirts"], v["worst_diamonds"], v["worst_batteries"] = (num(w) for w in worst)
    in_top = sum(1 for (code, _), top in zip(COHORTS, tops) for p in declared[code] if neutral.score(states["a"], p) > top)
    v["a_top_products"] = str(in_top)
    claims.append(("products in every cohort reach state A's top bin", all(w > top for w, top in zip(worst, tops))))
    a_bounds, c_bounds = states["a"]["thresholds"][TSHIRTS], states["c"]["thresholds"][TSHIRTS]
    v["a_bounds_tshirts"] = " / ".join(f"{b:g}" for b in a_bounds[:-1])
    v["c_bounds_tshirts"] = " / ".join(f"{b:g}" for b in c_bounds[:-1])
    claims.append(("state C's solved bonus bins are at least as wide as state A's on every cohort",
                   all(c >= a for code, _ in COHORTS
                       for a, c in zip(states["a"]["thresholds"][code][:-1], states["c"]["thresholds"][code][:-1]))))
    c_rates = [neutral.rate(states["c"], c_bounds, p) for p in declared[TSHIRTS] if neutral.score(states["c"], p) > c_bounds[-2]]
    v["c_top_rate_max"] = rate(max(c_rates)) if c_rates else rate(states["c"]["rates"][-1])
    tail = sensitivity.tail_case(ROOT)
    (ipi_a, paid_a, gap_a, solved_a, _), (_, paid_c, gap_c, solved_c, _) = (tail[states["a"]["state_name"]],
                                                                            tail[states["c"]["state_name"]])
    v["tail_factor"] = f"{sensitivity.TAIL_FACTOR:g}"
    v["tail_ipi"], v["tail_paid_a"], v["tail_paid_c"] = num(ipi_a), rate(paid_a), rate(paid_c)
    v["tail_gap_a"], v["tail_gap_c"] = pct(gap_a), pct(gap_c)
    v["tail_drop_low"], v["tail_drop_high"] = f"{abs(gap_c):.0f}", f"{abs(gap_a):.0f} %"
    v["tail_bounds_a"] = " / ".join(f"{b:g}" for b in solved_a[:-1])
    v["tail_bounds_c"] = " / ".join(f"{b:g}" for b in solved_c[:-1])
    claims.append(("state C's bonus bins are wider than state A's in the tail case",
                   all(c > a for a, c in zip(solved_a[:-1], solved_c[:-1]))))

    # The 100 (#26): a trimmed mean, against the plain one.
    anchor = sensitivity.anchor_case(ROOT)
    v["anchor_trimmed_before"], v["anchor_trimmed_after"] = (num(x) for x in anchor["trimmed"])
    v["anchor_plain_before"], v["anchor_plain_after"] = (num(x) for x in anchor["plain"])
    claims.append(("one extreme product moves another's score less under the trimmed mean than under the plain one",
                   abs(anchor["trimmed"][1] - anchor["trimmed"][0]) < abs(anchor["plain"][1] - anchor["plain"][0])))
    flood = sensitivity.flood_case(ROOT)
    for (label, factor), (drop, needed) in flood.items():
        tag = f"flood_{label}_{factor:g}"
        v[f"{tag}_drop"], v[f"{tag}_needed"] = num(drop), str(needed)
    claims.append(("under the trimmed mean, a copy ten times dirtier moves the 100 no more than a plain copy",
                   flood[("trimmed", sensitivity.TAIL_FACTOR)][0] <= flood[("trimmed", 1.0)][0]))
    v["trim_share"], v["trim_min"] = f"{scoring.TRIM_SHARE * 100:g} %", str(scoring.TRIM_MIN)
    v["trimmed_count"] = str(sum(1 for name, s in scored.items() if s.get("trimmed") and s["cpa_code"] == TSHIRTS))

    # The synthetic distribution (#26): the formula's figures, then what each drawn cohort shows.
    f, sigma, mu = synthesise.FLOOR, synthesise.SIGMA, math.log(1 - synthesise.FLOOR)
    v["m_floor"], v["m_sigma"], v["m_mu"] = f"{f:g}", f"{sigma:g}", num(mu, 3)
    v["m_mean"] = num(f + (1 - f) * math.exp(sigma ** 2 / 2))
    for k in TAIL_POINTS:
        v[f"m_above_{k:g}".replace(".", "_")] = f"{_normal_tail((math.log(k - f) - mu) / sigma) * 100:.1f} %"
    v["m_tail_shares"] = ", ".join(f"{_normal_tail((math.log(k - f) - mu) / sigma) * 100:.1f} % above {k:g} times"
                                   for k in TAIL_POINTS)
    v["price_elasticity"] = f"{synthesise.PRICE_ELASTICITY:g}"
    rows, rhos = [], []
    for code, label in COHORTS:
        multiples = [scored[p["name"]]["impact_multiple"] for p in synthetic[code]]
        edges = (0.0,) + BUCKETS + (math.inf,)
        counts = [sum(1 for m in multiples if lo <= m < hi) for lo, hi in zip(edges, edges[1:])]
        ordered = sorted(multiples)
        rho = _spearman([weighted_impact(p["impacts"], p["functional_unit"]) for p in synthetic[code]],
                        [p["base_price_ht"] for p in synthetic[code]])
        rhos.append(rho)
        v[f"rho_{code.replace('.', '_')}"] = num(rho)
        rows.append([f"{label} ({code})"] + [str(c) for c in counts]
                    + [num((ordered[len(ordered) // 2 - 1] + ordered[len(ordered) // 2]) / 2), num(math.fsum(multiples) / len(multiples)),
                       num(max(multiples))])
    claims.append(("price falls as impact rises in every synthetic cohort", all(r < 0 for r in rhos)))
    headers = ["Cohort"] + [f"below {BUCKETS[0]:g}"] + [f"{lo:g} to {hi:g}" for lo, hi in zip(BUCKETS, BUCKETS[1:])] \
        + [f"{BUCKETS[-1]:g} and above", "median", "mean", "worst"]
    t["distribution"] = _table(headers, rows)
    for name, template in CASE_TABLES.items():
        t[name] = VAR.sub(lambda m: v[m.group(1)], template)
    for key in ("circular_with_clean", "circular_without_50", "rp_ipi", "score_at_double", "score_at_tenfold",
                "fr_tshirt_nominal_from", "fr_tshirt_nominal_to", "fr_tshirt_25_to", "score_at_triple"):
        v[f"{key}_round"] = score_round(float(v[key]))
    return v, t, claims


def files():
    """Relative path -> text, for _variables.yml and every table."""
    variables, tables, _ = compute()
    out = {"_variables.yml": "# Written by tools/results.py; do not edit.\n"
                             + "".join(f"{k}: {json.dumps(variables[k], ensure_ascii=False)}\n" for k in sorted(variables))}
    for name, text in tables.items():
        out[f"_generated/{name}.qmd"] = text
    from tools import plots  # the charts (#25) read this module's cohorts, so they load after it
    out.update(plots.files(ROOT))
    return out


def failed_claims():
    return [claim for claim, holds in compute()[2] if not holds]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    failed = failed_claims()
    for claim in failed:
        print(f"claim no longer holds: {claim}")
    if argv == ["--check"]:
        differing = [path for path, text in files().items()
                     if not (ROOT / path).exists() or (ROOT / path).read_text(encoding="utf-8") != text]
        for path in differing:
            print(f"{path}: differs from tools/results.py")
        return 1 if differing or failed else 0
    if failed:
        return 1
    (ROOT / "_generated").mkdir(exist_ok=True)
    (ROOT / "figures").mkdir(exist_ok=True)
    for path, text in files().items():
        (ROOT / path).write_text(text, encoding="utf-8")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
