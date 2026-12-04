"""#87: the common score carries no data-quality factor. A compliant declaration is priced on the state's penalty
ladder; a study above DQR 3.0, a gap or no declaration pays the state's non-declaration rate, above every rung."""
import importlib
import math

import pytest

CATEGORIES = {"C14.14": {"pefcr": "Apparel and Footwear", "pefcr_status": "draft", "unit_type": "number_of_wears",
                         "required_categories": ["climate_change", "water_use"]}}
LADDER = {"very_good": 1.1, "good": 1.2}


def scoring():
    return importlib.import_module("src.scoring")


def penalty():
    return importlib.import_module("src.penalty")


def neutral():
    return importlib.import_module("src.neutral")


def product(name, dqr=1.3, impacts=None):
    return {"name": name, "cpa_code": "C14.14", "functional_unit": 1.0, "unit_type": "number_of_wears", "dqr": dqr,
            "impacts": {"climate_change": 1.0, "water_use": 1.0} if impacts is None else impacts}


def state(ndr=0.45, **ladder):
    return {"state_name": "Test", "nominal_rate": 0.2, "rates": [0.05, 0.2, 0.35],
            "design_thresholds": [80.0, 120.0, 200.0], "penalty_ladder": dict(LADDER, **ladder),
            "non_declaration_rate": ndr}


def by_name(products):
    return {s["name"]: s for s in scoring().score_cohorts(products, CATEGORIES)}


# The common score.
def test_the_same_impacts_score_the_same_whatever_the_dqr():
    scored = by_name([product("measured", dqr=1.2), product("averaged", dqr=2.8), product("other", dqr=1.9)])
    assert scored["measured"]["ipi"] == scored["averaged"]["ipi"] == scored["other"]["ipi"] == 100.0


def test_the_score_carries_its_dqr_level_and_whether_it_is_compliant():
    scored = by_name([product("a", dqr=2.8), product("b", dqr=3.4), product("c", impacts={"climate_change": 1.0})])
    assert (scored["a"]["band"], scored["a"]["compliant"]) == ("good", True)
    assert (scored["b"]["band"], scored["b"]["compliant"]) == ("fair", False)
    assert scored["c"]["compliant"] is False and scored["c"]["filled"] == ["water_use"]


@pytest.mark.parametrize("dqr, band", [(1.0, "excellent"), (1.5, "excellent"), (1.51, "very_good"), (2.0, "very_good"),
                                       (2.01, "good"), (3.0, "good"), (3.5, "fair"), (4.0, "fair"), (4.01, "poor"),
                                       (5.0, "poor")])
def test_a_dqr_falls_in_its_pef_level(dqr, band):
    assert scoring().dqr_band(dqr) == band


@pytest.mark.parametrize("dqr", [0.9, 5.1, "primary", None])
def test_a_dqr_outside_one_to_five_is_refused(dqr):
    assert scoring().product_problem(product("x", dqr=dqr), CATEGORIES) is not None


def test_a_study_at_the_pefs_limit_is_compliant():
    assert by_name([product("limit", dqr=3.0)])["limit"]["compliant"] is True


# The fill and the mean.
def test_a_missing_category_is_filled_at_the_cohorts_worst_declared_value():
    products = [product("low"), product("high", impacts={"climate_change": 1.0, "water_use": 9.0}),
                product("gap", impacts={"climate_change": 1.0})]
    scored = by_name(products)
    worst = scoring().weighted_impact({"water_use": 9.0}, 1.0)
    mean = (scoring().weighted_impact(products[0]["impacts"], 1.0) + scoring().weighted_impact(products[1]["impacts"], 1.0)) / 2
    assert math.isclose(scored["gap"]["filled_multiple"], worst / mean, rel_tol=1e-6)


def test_products_that_are_not_compliant_stay_out_of_the_mean():
    alone = by_name([product("a"), product("b")])
    with_others = by_name([product("a"), product("b"), product("gap", impacts={"climate_change": 1.0}),
                           product("fair", dqr=3.5, impacts={"climate_change": 9.0, "water_use": 9.0})])
    assert alone["a"]["ipi"] == with_others["a"]["ipi"] == 100.0


# The state's ladders, checked.
def test_a_state_without_a_penalty_ladder_or_a_non_declaration_rate_is_refused():
    bare = state()
    del bare["penalty_ladder"]
    with pytest.raises(ValueError, match="penalty_ladder"):
        penalty().check(bare)
    bare = state()
    del bare["non_declaration_rate"]
    with pytest.raises(ValueError, match="non_declaration_rate"):
        penalty().check(bare)


def test_the_non_declaration_rate_must_be_above_every_rate_a_declarer_pays():
    with pytest.raises(ValueError, match="above every rate"):
        penalty().check(state(ndr=0.35))
    open_top = dict(state(ndr=0.9), open_top={"step_per_doubling": 0.1, "ceiling": 1.0})
    for ndr in (0.9, 1.0):
        with pytest.raises(ValueError, match="above every rate"):
            penalty().check(dict(open_top, non_declaration_rate=ndr))
    penalty().check(dict(open_top, open_top={"step_per_doubling": 0.1, "ceiling": 0.95}, non_declaration_rate=1.0))


def test_a_ladder_that_breaks_the_order_is_refused_naming_the_rule():
    with pytest.raises(ValueError, match="1.0 ≤ very_good ≤ good"):
        penalty().check(state(very_good=1.3, good=1.2))
    with pytest.raises(ValueError, match="1.0 ≤ very_good"):
        penalty().check(state(very_good=0.9))


def test_only_the_compliant_levels_can_be_priced():
    with pytest.raises(ValueError, match="excellent"):
        penalty().check(state(excellent=1.0))
    with pytest.raises(ValueError, match="non-declaration rate"):
        penalty().check(state(fair=1.5))


# The rung.
def test_a_compliant_product_is_read_at_its_multiple_times_its_levels_factor():
    scored = {"ipi": 0.0, "dqr": 2.8, "band": "good", "compliant": True, "declared_multiple": 0.8, "filled_multiple": 0.0}
    assert math.isclose(penalty().adjusted_multiple(state(), scored), 0.8 * 1.2)
    assert penalty().adjusted_ipi(state(), scored) == round(200 * 0.96 / 1.96, 2)


def test_an_excellent_declaration_keeps_its_common_score():
    scored = by_name([product("a"), product("b", impacts={"climate_change": 1.0, "water_use": 3.0})])["b"]
    assert penalty().adjusted_ipi(state(), scored) == scored["ipi"]


@pytest.mark.parametrize("bad", [product("fair", dqr=3.4), product("poor", dqr=4.8),
                                 product("gap", impacts={"climate_change": 1.0}), product("silent", impacts={})])
def test_every_product_that_is_not_compliant_pays_the_non_declaration_rate(bad):
    scored = by_name([product("a"), product("b", impacts={"climate_change": 2.0, "water_use": 2.0}), bad])
    fr = state()
    assert neutral().rate(fr, fr["design_thresholds"], scored[bad["name"]]) == 0.45


def test_declaring_as_the_worst_in_class_always_costs_less_than_not_declaring():
    worst = product("worst", dqr=3.0, impacts={"climate_change": 500.0, "water_use": 500.0})
    scored = by_name([product("a"), worst, product("silent", impacts={})])
    fr = state()
    assert neutral().rate(fr, fr["design_thresholds"], scored["worst"]) == 0.35
    assert neutral().rate(fr, fr["design_thresholds"], scored["worst"]) < neutral().rate(fr, fr["design_thresholds"], scored["silent"])


def test_the_bin_table_has_a_row_for_products_not_declared():
    scored = by_name([product("a"), product("b", dqr=2.5), product("silent", impacts={})])
    cohort = [dict(s, base_price_ht=10.0, sales=100) for s in scored.values()]
    table = neutral().bins(cohort, state(), k=1.0)
    last = table["bins"][-1]
    assert last["not_declared"] and last["products"] == 1 and last["rate"] == 0.45
    assert math.isclose(table["fmo"] + table["not_declared_fmo"], sum(r["receipts"] for r in table["bins"]), abs_tol=0.01)
    assert table["not_declared_cmo"] == 200.0 and table["surplus_percent"] > 0


def test_neutrality_is_solved_on_the_compliant_declarations_only():
    scored = by_name([product("a", dqr=1.2), product("b", dqr=2.5, impacts={"climate_change": 1.0, "water_use": 2.0}),
                      product("c", dqr=4.5)])
    cohort = [dict(s, base_price_ht=10.0, sales=100) for s in scored.values()]
    solved = neutral().neutral_thresholds(cohort, state())
    paid = [neutral().rate(state(), solved["thresholds"], p) for p in cohort]
    assert paid[2] == 0.45 and math.isclose(solved["fmo"], sum(10.0 * 100 * r for r in paid[:2]), rel_tol=1e-9)
    assert solved["cmo"] == 2 * 10.0 * 100 * 0.2


def test_the_old_constants_are_gone_from_the_code():
    assert not hasattr(importlib.import_module("src.ipi_calculator").IPICalculator, "DQR_COEFFICIENTS")
    assert not hasattr(scoring(), "FILL_FACTOR") and not hasattr(scoring(), "penalised_impact")


@pytest.mark.parametrize("name", ["ch", "fr", "fictive_5bins", "fictive_7bins", "fictive_open_top"])
def test_in_every_state_file_the_worst_declarer_pays_less_than_a_non_declarer(name):
    import json
    import pathlib
    st = json.loads((pathlib.Path(__file__).resolve().parents[1] / "data" / f"state_{name}.json").read_text("utf-8"))
    penalty().check(st)
    bounds = list(st.get("design_thresholds", [])) or [200.0]
    assert neutral().rate(st, bounds, 200.0) < st["non_declaration_rate"]
