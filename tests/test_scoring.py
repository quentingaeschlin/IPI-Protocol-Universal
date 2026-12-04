"""#1: a product is scored against the mean of its CPA category on a 0-200 curve; no data-quality factor inside (#87)."""
import importlib

import pytest

RP1_PER_USE = {
    "climate_change": 1.96E-01,
    "ozone_depletion": 2.86E-09,
    "human_toxicity_cancer": 2.80E-10,
    "human_toxicity_non_cancer": 3.09E-09,
    "particulate_matter": 3.13E-08,
    "ionising_radiation": 1.41E-02,
    "photochemical_ozone_formation": 7.18E-04,
    "acidification": 1.40E-03,
    "eutrophication_terrestrial": 4.14E-03,
    "eutrophication_freshwater": 4.64E-05,
    "eutrophication_marine": 6.68E-04,
    "ecotoxicity_freshwater": 2.27E+00,
    "land_use": 6.64E+00,
    "water_use": 7.11E-01,
    "resource_use_minerals_metals": 1.55E-06,
    "resource_use_fossils": 2.57E+00
}

ALL_ONES = {cat: 1.0 for cat in [
    "climate_change", "ozone_depletion", "ionising_radiation", "photochemical_ozone_formation",
    "particulate_matter", "human_toxicity_cancer", "human_toxicity_non_cancer", "acidification",
    "eutrophication_freshwater", "eutrophication_marine", "eutrophication_terrestrial",
    "ecotoxicity_freshwater", "land_use", "water_use", "resource_use_minerals_metals", "resource_use_fossils"]}

CATEGORIES = {
    "C14.14": {"pefcr": "Apparel and Footwear", "pefcr_status": "draft", "unit_type": "number_of_wears"},
    "C08.99": {"pefcr": None, "pefcr_status": "none", "unit_type": "carats"},
}


def scoring():
    """The module under test, imported inside each test so main fails test by test."""
    return importlib.import_module("src.scoring")


def ipi_calculator():
    """The IPI calculator module."""
    return importlib.import_module("src.ipi_calculator")


def product(**changes):
    base = {"name": "Tee", "cpa_code": "C14.14", "functional_unit": 80.0, "unit_type": "number_of_wears",
            "dqr": 1.3, "impacts": {"climate_change": 2.0, "water_use": 1.0}}
    base.update(changes)
    return base


def test_normalisation_factors_exist_and_are_positive():
    module = ipi_calculator()
    assert hasattr(module.IPICalculator, "NORMALISATION_FACTORS")
    factors = module.IPICalculator.NORMALISATION_FACTORS

    expected_categories = [
        "climate_change", "ozone_depletion", "ionising_radiation", "photochemical_ozone_formation",
        "particulate_matter", "human_toxicity_cancer", "human_toxicity_non_cancer", "acidification",
        "eutrophication_freshwater", "eutrophication_marine", "eutrophication_terrestrial",
        "ecotoxicity_freshwater", "land_use", "water_use", "resource_use_minerals_metals", "resource_use_fossils"
    ]

    for cat in expected_categories:
        assert cat in factors
        assert factors[cat] > 0


def test_the_weighted_impact_normalises_before_weighting():
    module = scoring()
    calculator_module = ipi_calculator()

    normalisation_factors = calculator_module.IPICalculator.NORMALISATION_FACTORS
    impacts = {cat: factor for cat, factor in normalisation_factors.items()}

    result = module.weighted_impact(impacts, 1.0)
    assert result == pytest.approx(1.0, rel=1e-6)


def test_eu_representative_tshirt_from_table_47():
    module = scoring()
    impacts = RP1_PER_USE

    result = module.weighted_impact(impacts, 1.0)
    assert result == pytest.approx(2.8e-5, rel=5e-3)


def test_climate_change_counts_more_than_land_use_in_tshirt():
    module = scoring()
    calculator_module = ipi_calculator()
    normalisation_factors = calculator_module.IPICalculator.NORMALISATION_FACTORS
    weighting_factors = calculator_module.IPICalculator.WEIGHTING_FACTORS

    assert module.weighted_impact(RP1_PER_USE, 1.0) > 0
    climate_change_contribution = RP1_PER_USE["climate_change"] / normalisation_factors["climate_change"] * weighting_factors["climate_change"] / 100
    land_use_contribution = RP1_PER_USE["land_use"] / normalisation_factors["land_use"] * weighting_factors["land_use"] / 100
    assert climate_change_contribution > land_use_contribution

def test_the_weighted_impact_per_functional_unit_uses_the_jrc_weights():
    module = scoring()

    calculator_module = ipi_calculator()
    normalisation_factors = calculator_module.IPICalculator.NORMALISATION_FACTORS
    weighting_factors = calculator_module.IPICalculator.WEIGHTING_FACTORS

    impacts_climate = {"climate_change": 10.0}
    result_climate = module.weighted_impact(impacts_climate, 2.0)
    expected_climate = 10.0 / normalisation_factors["climate_change"] * weighting_factors["climate_change"] / 100 / 2.0
    assert result_climate == pytest.approx(expected_climate, rel=1e-3)

    all_ones_result = module.weighted_impact(ALL_ONES, 1.0)
    expected_all_ones = sum(weighting_factors[c] / 100 / normalisation_factors[c] for c in ALL_ONES)
    assert all_ones_result == pytest.approx(expected_all_ones, rel=1e-3)


def test_an_impossible_impact_is_refused():
    module = scoring()

    for fu, impacts in [(0.0, ALL_ONES), (-1.0, ALL_ONES), (1.0, {"climate_change": 1.0, "smell": 1.0})]:
        with pytest.raises(ValueError):
            module.weighted_impact(impacts, fu)


def test_the_category_mean_is_the_plain_mean_of_its_members():
    module = scoring()
    assert module.category_mean([1.0, 3.0]) == pytest.approx(2.0)
    assert module.category_mean([5.0]) == pytest.approx(5.0)
    with pytest.raises(ValueError):
        module.category_mean([])


def test_a_product_at_the_mean_scores_100_and_the_curve_is_bounded():
    module = scoring()
    assert module.bounded_score(2.0, 2.0) == 100.0
    assert module.bounded_score(0.0, 2.0) == 0.0
    assert module.bounded_score(4.0, 2.0) == pytest.approx(133.33, abs=0.01)
    assert module.bounded_score(1.0, 2.0) == pytest.approx(66.67, abs=0.01)
    assert module.bounded_score(20.0, 2.0) == pytest.approx(181.82, abs=0.01)
    assert module.bounded_score(2.0e4, 2.0) == pytest.approx(199.98, abs=0.01)


def test_the_score_is_rounded_to_two_decimals_and_a_bad_mean_is_refused():
    module = scoring()
    assert module.bounded_score(1.0, 3.0) == 50.0
    assert module.bounded_score(1.0, 7.0) == 25.0
    for impact, mean in [(1.0, 0.0), (1.0, -1.0), (-1.0, 1.0)]:
        with pytest.raises(ValueError):
            module.bounded_score(impact, mean)


def test_a_product_that_fits_its_category_has_no_problem():
    assert scoring().product_problem(product(), CATEGORIES) is None
    assert scoring().product_problem(product(cpa_code="C08.99", unit_type="carats", dqr=3.5), CATEGORIES) is None


def test_a_product_that_does_not_fit_is_refused_with_the_reason():
    module = scoring()
    for changes, reason in [
        ({"cpa_code": None}, "no cpa_code"),
        ({"cpa_code": "C99.99"}, "unknown cpa_code C99.99"),
        ({"unit_type": "carats"}, "unit_type carats is not the category's number_of_wears"),
        ({"functional_unit": 0}, "functional_unit must be above 0"),
        ({"dqr": "guess"}, "dqr 'guess' is not a number from 1 to 5"),
        ({"dqr": 5.5}, "dqr 5.5 is not a number from 1 to 5"),
        ({"impacts": {"climate_change": 1.0, "smell": 2.0}}, "unknown impact category smell"),
        ({"impacts": {"climate_change": -1.0}}, "impact climate_change is below 0"),
        ({"impacts": {}}, "no impacts"),
    ]:
        assert module.product_problem(product(**changes), CATEGORIES) == reason


def test_a_missing_field_is_named_rather_than_crashing():
    bad = product()
    del bad["unit_type"]
    assert scoring().product_problem(bad, CATEGORIES) == "no unit_type"


def test_scoring_a_cohort_gives_each_member_its_score_and_the_cohort_size():
    module = scoring()
    members = [product(name="clean", impacts={"climate_change": 1.0}),
               product(name="dirty", impacts={"climate_change": 3.0}),
               product(name="odd", cpa_code="C08.99", unit_type="carats", impacts={"climate_change": 5.0})]
    scored = module.score_cohorts(members, CATEGORIES)
    by_name = {s["name"]: s for s in scored}
    assert by_name["clean"]["ipi"] == pytest.approx(66.67) and by_name["dirty"]["ipi"] == 120.0
    assert by_name["clean"]["cohort_size"] == 2 and by_name["clean"]["pefcr_status"] == "draft"
    assert by_name["odd"]["ipi"] == 100.0 and by_name["odd"]["cohort_size"] == 1
    assert by_name["odd"]["pefcr_status"] == "none"
    assert [s["name"] for s in scored] == ["clean", "dirty", "odd"]


def test_a_refused_product_is_listed_with_its_reason_and_stays_out_of_the_mean():
    module = scoring()
    members = [product(name="ok", impacts={"climate_change": 1.0}),
               product(name="bad", impacts={"climate_change": 9.0, "smell": 1.0})]
    scored = module.score_cohorts(members, CATEGORIES)
    assert scored[0] == {**scored[0], "name": "ok", "ipi": 100.0, "cohort_size": 1}
    assert scored[1] == {"name": "bad", "ipi": None, "refused": "unknown impact category smell"}


REQUIRED = {"C14.14": dict(CATEGORIES["C14.14"], required_categories=["climate_change", "water_use"])}


def _pi(impacts):
    return scoring().weighted_impact(impacts, 80.0)


def test_a_missing_required_category_is_filled_at_the_cohorts_worst_declared_value():
    module = scoring()
    members = [product(name="a", impacts={"climate_change": 1.0, "water_use": 1.0}),
               product(name="b", impacts={"climate_change": 3.0, "water_use": 3.0}),
               product(name="c", impacts={"climate_change": 2.0})]
    scored = {s["name"]: s for s in module.score_cohorts(members, REQUIRED)}
    mean = (_pi({"climate_change": 1.0, "water_use": 1.0}) + _pi({"climate_change": 3.0, "water_use": 3.0})) / 2
    assert scored["c"]["ipi"] == module.bounded_score(_pi({"climate_change": 2.0, "water_use": 3.0}), mean)
    assert scored["c"]["filled_multiple"] == pytest.approx(_pi({"water_use": 3.0}) / mean)
    assert scored["c"]["filled"] == ["water_use"] and scored["a"]["filled"] == []


def test_a_filled_product_stays_out_of_the_mean_it_is_scored_against():
    module = scoring()
    full = [product(name="a", impacts={"climate_change": 1.0, "water_use": 1.0}),
            product(name="b", impacts={"climate_change": 3.0, "water_use": 3.0})]
    alone = module.score_cohorts(full, REQUIRED)
    with_partial = module.score_cohorts(full + [product(name="c", impacts={"climate_change": 2.0})], REQUIRED)
    assert [s["ipi"] for s in with_partial[:2]] == [s["ipi"] for s in alone]
    assert with_partial[0]["cohort_size"] == 3


def test_a_product_that_declares_nothing_scores_the_cohorts_worst_values_whatever_its_dqr():
    members = [product(name="a", impacts={"climate_change": 1.0, "water_use": 1.0}),
               product(name="b", impacts={"climate_change": 3.0, "water_use": 2.0}),
               product(name="silent", impacts={}),
               product(name="silent poor", dqr=4.8, impacts={})]
    scored = {s["name"]: s for s in scoring().score_cohorts(members, REQUIRED)}
    mean = (_pi({"climate_change": 1.0, "water_use": 1.0}) + _pi({"climate_change": 3.0, "water_use": 2.0})) / 2
    expected = scoring().bounded_score(_pi({"climate_change": 3.0, "water_use": 2.0}), mean)
    assert scored["silent"]["ipi"] == scored["silent poor"]["ipi"] == expected
    assert scored["silent"]["declared_multiple"] == 0.0


def test_a_declared_zero_is_a_claim_not_a_gap():
    members = [product(name="a", impacts={"climate_change": 1.0, "water_use": 1.0}),
               product(name="zero", impacts={"climate_change": 1.0, "water_use": 0.0})]
    scored = {s["name"]: s for s in scoring().score_cohorts(members, REQUIRED)}
    mean = (_pi({"climate_change": 1.0, "water_use": 1.0}) + _pi({"climate_change": 1.0})) / 2
    assert scored["zero"]["filled"] == [] and scored["zero"]["ipi"] == scoring().bounded_score(_pi({"climate_change": 1.0}), mean)


def test_a_gap_nobody_in_the_cohort_declares_cannot_be_filled_and_is_refused():
    members = [product(name="a", impacts={"climate_change": 1.0}), product(name="b", impacts={"climate_change": 2.0})]
    scored = scoring().score_cohorts(members, REQUIRED)
    assert scored[0] == {"name": "a", "ipi": None, "refused": "no product in its cohort declares water_use, so it cannot be filled"}


def _flat(name, value):
    return product(name=name, impacts={"climate_change": value})


def test_the_100_leaves_out_the_top_fifth_of_the_cohort():
    module = scoring()
    members = [_flat(f"p{i}", float(i)) for i in range(1, 21)]
    scored = {s["name"]: s for s in module.score_cohorts(members, CATEGORIES)}
    mean = sum(_pi({"climate_change": float(i)}) for i in range(1, 17)) / 16
    assert scored["p20"]["ipi"] == module.bounded_score(_pi({"climate_change": 20.0}), mean)
    assert [n for n, s in scored.items() if s["trimmed"]] == ["p17", "p18", "p19", "p20"]
    assert scored["p20"]["cohort_size"] == 20


def test_a_cohort_below_twenty_trims_nothing():
    module = scoring()
    members = [_flat(f"p{i}", float(i)) for i in range(1, 20)]
    scored = module.score_cohorts(members, CATEGORIES)
    mean = sum(_pi({"climate_change": float(i)}) for i in range(1, 20)) / 19
    assert scored[0]["ipi"] == module.bounded_score(_pi({"climate_change": 1.0}), mean)
    assert not any(s["trimmed"] for s in scored)


def test_filled_products_count_neither_in_the_mean_nor_in_the_twenty():
    module = scoring()
    members = [product(name=f"p{i}", impacts={"climate_change": float(i), "water_use": 1.0}) for i in range(1, 20)]
    members.append(product(name="gap", impacts={"climate_change": 50.0}))
    scored = {s["name"]: s for s in module.score_cohorts(members, REQUIRED)}
    assert not any(s["trimmed"] for s in scored.values()) and scored["gap"]["filled"] == ["water_use"]
