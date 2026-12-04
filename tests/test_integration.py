"""Both case studies scored against their categories, then priced under France and Switzerland."""
import glob
import importlib
import json

import pytest

from main import all_products
from src import VATBridge
from src.scoring import score_cohorts


def _load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


@pytest.fixture(scope="module")
def scored():
    categories = _load("data/pefcr_categories.json")["categories"]
    return {s["name"]: s for s in score_cohorts(all_products("data"), categories)}


def test_every_product_in_data_scores_between_0_and_200(scored):
    assert len(scored) == 306
    for result in scored.values():
        assert result["ipi"] is not None, result
        assert 0.0 < result["ipi"] < 200.0


def test_each_category_is_its_own_cohort_centred_on_100(scored):
    textile = [scored["Circular-Local T-Shirt"], scored["Linear-Global T-Shirt"]]
    mining = [scored["Botswana Solar-Minimizer"], scored["Global Coal-Maximized"]]
    # Two hand-written products and the 25 synthetic ones of data/case_study_*_synthetic.json (#8).
    assert {r["cpa_code"] for r in textile} == {"C14.14.30"} and {r["cohort_size"] for r in textile} == {102}
    assert {r["cpa_code"] for r in mining} == {"C32.12.11"} and {r["cohort_size"] for r in mining} == {102}
    assert textile[0]["ipi"] < 100 < textile[1]["ipi"]
    assert mining[0]["ipi"] < 100 < mining[1]["ipi"]


def test_the_pefcr_status_follows_the_category_table(scored):
    assert scored["Circular-Local T-Shirt"]["pefcr_status"] == "approved"
    assert scored["Botswana Solar-Minimizer"]["pefcr_status"] == "none"


def test_the_textile_figures_are_the_documented_ones(scored):
    assert 55 <= scored["Circular-Local T-Shirt"]["ipi"] <= 75
    assert 125 <= scored["Linear-Global T-Shirt"]["ipi"] <= 145
    botswana_values = [scored["Botswana Solar-Minimizer"]["ipi"], scored["Global Coal-Maximized"]["ipi"]]
    assert any(v < 100 for v in botswana_values) and any(v > 100 for v in botswana_values)


def _ladder(path, code):
    state = _load(path)
    return VATBridge(bins=[{"threshold": t, "rate": r} for r, t in zip(state["rates"], state["thresholds"][code])])


def test_fmo_prices_in_france_and_switzerland(scored):
    france, swiss = _ladder("data/state_fr.json", "C14.14.30"), _ladder("data/state_ch.json", "C14.14.30")
    circular, linear = scored["Circular-Local T-Shirt"]["ipi"], scored["Linear-Global T-Shirt"]["ipi"]
    # The circular shirt scores about 72 in its cohort of 102 (#26, #87), the linear one about 139, in the top projected
    # bin; the thresholds are solved on the compliant declarations (#87).
    assert (france.get_vat_by_bin(circular), france.get_vat_by_bin(linear)) == (0.10, 0.35)
    assert (swiss.get_vat_by_bin(circular), swiss.get_vat_by_bin(linear)) == (0.038, 0.12)
    assert france.get_final_price(25.0, circular) == pytest.approx(27.5, abs=0.01)
    assert france.get_final_price(12.0, linear) == pytest.approx(16.20, abs=0.01)


def test_every_state_file_uses_an_ascending_ladder_and_marks_what_is_a_mockup():
    for path in sorted(glob.glob("data/state_*.json")):
        state = _load(path)
        assert state["provenance"]["mockup"].endswith("The VAT rates used here are for illustration purposes only."), path
        rates = state["rates"]
        assert rates == sorted(rates) and 0.0 <= rates[0] and rates[-1] <= 0.50, path
        assert state["design_thresholds"] == sorted(state["design_thresholds"]), path


def test_the_battery_packs_score_in_their_expired_cohort(scored):
    result = [(scored[n]["cpa_code"], scored[n]["cohort_size"], scored[n]["pefcr_status"]) for n in ("Long-Life Commuter Pack", "Budget Import Pack")]
    assert result == [("C27.20.23", 102, "expired"), ("C27.20.23", 102, "expired")]


def test_the_good_pack_scores_below_the_poor_one(scored):
    result = (55 <= scored["Long-Life Commuter Pack"]["ipi"] <= 90, 120 <= scored["Budget Import Pack"]["ipi"] <= 150)
    assert result == (True, True)


def test_the_battery_row_names_its_cn_code_and_expiry(scored):
    categories = _load("data/pefcr_categories.json")["categories"]
    result = (categories["C27.20.23"]["cn_codes"], categories["C27.20.23"]["pefcr_valid_to"])
    assert result == (["8507.60"], "2021-12-31")


def test_every_state_carries_a_nominal_a_ladder_a_shape_and_solved_thresholds():
    checks = []
    for path in sorted(glob.glob("data/state_*.json")):
        state = _load(path)
        checks.append((state["nominal_rate"] in state["rates"], len(state["rates"]) == len(state["design_thresholds"]),
                       state["design_thresholds"][-1] == 200.0,
                       set(state["thresholds"]) == {"C14.14.30", "C32.12.11", "C27.20.23"}))
    assert checks == [(True, True, True, True)] * len(checks) and len(checks) == 5


def test_every_product_in_data_has_sales():
    assert all("sales" in p for p in all_products("data"))


def test_the_committed_thresholds_are_within_five_percent_of_neutral(scored):
    neutral = importlib.import_module("src.neutral")
    gaps = []
    for path in sorted(glob.glob("data/state_*.json")):
        state = _load(path)
        for code in state["thresholds"]:
            cohort = [dict(p, **scored[p["name"]]) for p in all_products("data") if p["cpa_code"] == code]
            gaps.append(abs(neutral.bins(cohort, state, cpa_code=code)["gap_percent"]))
    assert max(gaps) <= 5.0


def test_every_committed_product_declares_its_categorys_required_categories():
    categories = _load("data/pefcr_categories.json")["categories"]
    assert all(set(categories[p["cpa_code"]]["required_categories"]) <= set(p["impacts"])
               for p in all_products("data"))


def test_the_battery_row_names_what_the_eu_figures_do_not_cover():
    row = _load("data/pefcr_categories.json")["categories"]["C27.20.23"]
    assert (len(row["required_categories"]), row["not_available"]) == (12, [
        "ecotoxicity_freshwater", "human_toxicity_cancer", "human_toxicity_non_cancer", "particulate_matter"])


def test_the_sensitivity_tool_shows_receipts_falling_as_demand_moves_to_the_bonus_bins():
    sensitivity = importlib.import_module("tools.sensitivity")
    rows = sensitivity.demand_rows(".")
    assert len(rows) == 15 and all(today > ten > twenty_five for _, _, today, ten, twenty_five in rows)


def test_state_c_widens_the_bonus_bins_against_state_a():
    a, c = _load("data/state_fictive_5bins.json"), _load("data/state_fictive_open_top.json")
    assert (a["rates"], a["design_thresholds"]) == (c["rates"], c["design_thresholds"]) and "open_top" in c
    assert all(tc >= ta for code in a["thresholds"] for ta, tc in zip(a["thresholds"][code][:-1], c["thresholds"][code][:-1]))


def test_every_score_carries_its_impact_multiple(scored):
    scoring = importlib.import_module("src.scoring")
    assert all(s["ipi"] == pytest.approx(scoring.bounded_score(s["impact_multiple"], 1.0), abs=0.01)
               for s in scored.values() if s["ipi"] is not None)


def test_state_c_charges_more_than_state_a_only_above_the_top_bound_and_never_past_its_ceiling():
    rows = importlib.import_module("tools.sensitivity").rate_by_multiple(".")
    top = _load("data/state_fictive_open_top.json")["thresholds"]["C14.14.30"][-2]
    assert all(c == a for r, ipi, a, c in rows if ipi <= top) and all(a == 0.25 < c <= 1.0 for r, ipi, a, c in rows if ipi > top)
    assert [c for *_, c in rows] == sorted(c for *_, c in rows)


def test_a_tail_product_pays_more_in_state_c_and_widens_its_bonus_bins_once_solved_again():
    result = importlib.import_module("tools.sensitivity").tail_case(".")
    (ipi_a, paid_a, _, solved_a, gap_a), (ipi_c, paid_c, _, solved_c, gap_c) = result.values()
    assert ipi_a == ipi_c and paid_a == 0.25 < paid_c and abs(gap_a) <= 5.0 and abs(gap_c) <= 5.0
    assert all(tc > ta for ta, tc in zip(solved_a[:-1], solved_c[:-1]))


def test_the_synthetic_multiplier_has_a_floor_a_median_of_one_and_a_long_tail():
    synthesise = importlib.import_module("tools.synthesise")
    import random
    rng = random.Random(7)
    draws = sorted(synthesise.multiplier(rng) for _ in range(20000))
    share_above_two = sum(m > 2 for m in draws) / len(draws)
    assert draws[0] >= 0.3 and abs(draws[len(draws) // 2] - 1.0) < 0.03
    assert sum(draws) / len(draws) > 1.3 and abs(share_above_two - 0.187) < 0.01


def _ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0] * len(values)
    for rank, i in enumerate(order):
        ranks[i] = rank
    return ranks


def test_price_falls_as_impact_rises_in_every_synthetic_cohort():
    scoring = importlib.import_module("src.scoring")
    for path in sorted(glob.glob("data/case_study_*_synthetic.json")):
        products = _load(path)["products"]
        impact = _ranks([scoring.weighted_impact(p["impacts"], p["functional_unit"]) for p in products])
        price = _ranks([p["base_price_ht"] for p in products])
        n = len(products)
        rho = 1 - 6 * sum((a - b) ** 2 for a, b in zip(impact, price)) / (n * (n * n - 1))
        assert n == 100 and rho < -0.1, (path, rho)
