"""The IPI's constants, and the scoring behaviour the old calculator promised, now through src.scoring."""
import pytest

from src.ipi_calculator import IPICalculator
from src.scoring import bounded_score, weighted_impact


def all_ones():
    return {cat: 1.0 for cat in IPICalculator.WEIGHTING_FACTORS}


def test_the_sixteen_jrc_weights_sum_to_one_hundred_within_rounding():
    assert len(IPICalculator.WEIGHTING_FACTORS) == 16
    assert sum(IPICalculator.WEIGHTING_FACTORS.values()) == pytest.approx(100.0, abs=0.2)


def test_a_product_at_its_category_mean_scores_100():
    impact = weighted_impact(all_ones(), 1.0)
    assert bounded_score(impact, impact) == 100.0


def test_durability_lowers_the_impact_in_proportion():
    assert weighted_impact(all_ones(), 2.0) == pytest.approx(weighted_impact(all_ones(), 1.0) / 2)


def test_a_functional_unit_of_zero_is_refused():
    with pytest.raises(ValueError, match="above 0"):
        weighted_impact({"climate_change": 10.0}, 0)
