"""#16: IPI bins mapped to VAT values, CMO receipts against FMO receipts, and the factor k that makes them equal."""
import importlib

import pytest

STATE = {"state_name": "Test", "nominal_rate": 0.20, "rates": [0.10, 0.20, 0.30],
         "design_thresholds": [80.0, 120.0, 200.0]}


def neutral():
    """The module under test, imported inside each test so main fails test by test."""
    return importlib.import_module("src.neutral")


def product(name, ipi, price=10.0, sales=100):
    return {"name": name, "ipi": ipi, "base_price_ht": price, "sales": sales}


TWO = [product("a", 50.0), product("b", 150.0, price=20.0, sales=10)]
SOLVED = [product("a", 51.23), product("b", 150.0, price=20.0, sales=10)]


def test_cmo_receipts_are_nominal_times_price_times_sales():
    assert neutral().bins(TWO, STATE)["cmo"] == 240.0


def test_each_bin_reports_its_range_count_price_sales_and_receipts():
    assert neutral().bins(TWO, STATE)["bins"] == [
        {"ipi_from": 0.0, "ipi_to": 80.0, "rate": 0.10, "rate_max": 0.10, "products": 1, "mean_price": 10.0, "sales": 100,
         "receipts": 100.0},
        {"ipi_from": 80.0, "ipi_to": 120.0, "rate": 0.20, "rate_max": 0.20, "products": 0, "mean_price": 0.0, "sales": 0,
         "receipts": 0.0},
        {"ipi_from": 120.0, "ipi_to": 200.0, "rate": 0.30, "rate_max": 0.30, "products": 1, "mean_price": 20.0, "sales": 10,
         "receipts": 60.0}]


def test_the_table_sums_to_fmo_and_names_the_gap():
    result = neutral().bins(TWO, STATE)
    assert (result["fmo"], result["gap_percent"]) == (160.0, -33.3)


def test_a_refused_product_is_left_out_and_named():
    result = neutral().bins(TWO + [{"name": "bad", "ipi": None, "base_price_ht": 1.0, "sales": 1}], STATE)
    assert (result["cmo"], result["excluded"]) == (240.0, ["bad"])


def test_a_product_without_sales_is_refused_by_name():
    with pytest.raises(ValueError, match="x"):
        neutral().bins([{"name": "x", "ipi": 50.0, "base_price_ht": 1.0}], STATE)


def test_thresholds_use_the_state_thresholds_for_the_cohort_when_given():
    state = dict(STATE, thresholds={"C00": [50.0, 100.0, 200.0]})
    assert neutral().bins([product("a", 90.0)], state, cpa_code="C00")["bins"][1]["products"] == 1


def test_sliding_the_shape_down_raises_receipts():
    assert neutral().fmo_receipts([product("a", 90.0)], STATE, k=0.5) > neutral().fmo_receipts(
        [product("a", 90.0)], STATE, k=1.0)


def test_the_solver_lands_on_the_step_nearest_neutrality():
    assert neutral().neutral_thresholds(SOLVED, STATE) == {
        "k": 0.641, "thresholds": [51.2, 76.9, 200.0], "fmo": 260.0, "cmo": 240.0, "gap_percent": 8.3}


def test_a_target_above_one_asks_for_more_income():
    assert neutral().neutral_thresholds(SOLVED, STATE, target=1.3)["fmo"] == 360.0


def test_the_last_threshold_stays_at_200():
    assert neutral().neutral_thresholds([product("a", 51.23)], STATE)["thresholds"][-1] == 200.0


def test_a_demand_shift_moves_units_from_the_malus_bins_to_the_bonus_bins():
    shifted = neutral().demand_shift(TWO, STATE, share=0.5)
    assert [(p["name"], p["sales"]) for p in shifted] == [("a", 105.0), ("b", 5.0)]


def test_a_demand_shift_lowers_the_receipts_at_fixed_thresholds():
    result = neutral().bins(neutral().demand_shift(TWO, STATE, share=0.5), STATE)
    assert (result["cmo"], result["fmo"], result["gap_percent"]) == (230.0, 135.0, -41.3)


def test_a_demand_shift_leaves_the_nominal_bin_alone():
    cohort = TWO + [product("c", 100.0, sales=7)]
    shifted = neutral().demand_shift(cohort, STATE, share=0.5)
    assert shifted[2]["sales"] == 7


def test_no_shift_changes_nothing():
    assert neutral().demand_shift(TWO, STATE, share=0.0) == TWO


OPEN = dict(STATE, open_top={"step_per_doubling": 0.10, "ceiling": 1.0})
THRESHOLDS = [80.0, 120.0, 200.0]


def _ipi(r):
    return 200 * r / (1 + r)


def test_the_open_top_tier_charges_more_as_the_impact_doubles():
    module = neutral()
    at_3, at_20 = module.rate(OPEN, THRESHOLDS, _ipi(3)), module.rate(OPEN, THRESHOLDS, _ipi(20))
    # The top bin starts at IPI 120, r = 1.5: r = 3 is one doubling above it, r = 12 three, r = 24 four.
    assert at_3 == pytest.approx(0.40) and module.rate(OPEN, THRESHOLDS, _ipi(12)) == pytest.approx(0.60)
    assert module.rate(OPEN, THRESHOLDS, _ipi(12)) < at_20 < module.rate(OPEN, THRESHOLDS, _ipi(24)) == pytest.approx(0.70)


def test_the_open_top_tier_stops_at_its_ceiling():
    module = neutral()
    assert (module.rate(OPEN, THRESHOLDS, _ipi(10_000)), module.rate(OPEN, THRESHOLDS, 200.0)) == (1.0, 1.0)


def test_below_the_top_bin_and_at_its_bound_the_ladder_is_unchanged():
    module = neutral()
    for ipi in (10.0, 80.0, 100.0, 120.0):
        assert module.rate(OPEN, THRESHOLDS, ipi) == module.rate(STATE, THRESHOLDS, ipi)
    assert module.rate(OPEN, THRESHOLDS, 120.0) == 0.20 and module.rate(STATE, THRESHOLDS, _ipi(20)) == 0.30


def test_fmo_receipts_and_the_bin_table_use_the_open_top_rate():
    module = neutral()
    cohort = [product("a", 50.0), product("worst", _ipi(3), price=20.0, sales=10)]
    assert module.fmo_receipts(cohort, OPEN, thresholds=THRESHOLDS) == pytest.approx(10 * 100 * 0.10 + 20 * 10 * 0.40)
    top = module.bins(cohort, dict(OPEN, thresholds={"X": THRESHOLDS}), cpa_code="X")["bins"][-1]
    assert (top["rate"], top["rate_max"], top["receipts"]) == (0.30, pytest.approx(0.40), pytest.approx(80.0))
