"""Tests for the synthetic cohort generator."""

import json
import pathlib

from src.scoring import product_problem


ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_generator_is_deterministic():
    """The generator is deterministic: generating a category twice gives equal product lists."""
    categories = json.load((ROOT / "data/pefcr_categories.json").open())
    row = categories["categories"]["C14.14.30"]

    from tools.synthesise import cohort

    result1 = cohort(row, 0, seed=1414)
    result2 = cohort(row, 0, seed=1414)

    assert result1 == result2


def test_committed_synthetic_files_match_generator_output():
    """Each committed synthetic file equals what the generator writes for its row (--check logic)."""
    from tools.synthesise import check, synthetic_files

    diff = check(ROOT)
    assert diff == [], f"Files differ from generated output: {diff}"

    generated = synthetic_files(ROOT)

    categories = json.load((ROOT / "data/pefcr_categories.json").open())

    expected = {f"data/case_study_{code.lower().replace('.', '-')}_synthetic.json"
                for code, row in categories["categories"].items() if "synthetic_centre" in row}
    assert set(generated.keys()) == expected


def test_synthetic_files_have_correct_structure():
    """Each synthetic file has exactly 100 products, every one passes scoring.product_problem, and all impacts/prices are above 0."""
    from tools.synthesise import synthetic_files

    generated = synthetic_files(ROOT)

    for path, data in generated.items():
        products = data["products"]

        assert len(products) == 100, f"Expected 100 products, got {len(products)}"

        categories = json.load((ROOT / "data/pefcr_categories.json").open())

        for product in products:
            assert product_problem(product, categories["categories"]) is None

        for product in products:
            assert product["base_price_ht"] > 0
            for impact_value in product["impacts"].values():
                assert impact_value > 0


def test_synthetic_files_have_reasonable_dispersion():
    """The median over the 100 products of each impact per functional unit lies within 25% of the centre's per_unit:
    the centre is the typical product, and the long tail lifts the mean above it (#26)."""
    from tools.synthesise import synthetic_files

    generated = synthetic_files(ROOT)

    for path, data in generated.items():
        products = data["products"]

        categories = json.load((ROOT / "data/pefcr_categories.json").open())

        cpa_code = data["metadata"]["cpa_code"]
        row = categories["categories"][cpa_code]

        per_unit = row["synthetic_centre"]["per_unit"]

        for key in per_unit.keys():
            values = sorted(product["impacts"][key] / product["functional_unit"] for product in products)
            median = (values[len(values) // 2 - 1] + values[len(values) // 2]) / 2
            mean = sum(values) / len(values)
            expected = per_unit[key]

            assert abs(median - expected) <= 0.25 * expected, f"Impact {key}: median {median}, expected {expected}"
            assert mean > median, f"Impact {key}: no right tail (mean {mean}, median {median})"


def test_synthetic_files_have_correct_mockup_text():
    """provenance.mockup of each synthetic file contains the word 'generated', and textile case's mockup contains 'illustrative'."""
    from tools.synthesise import synthetic_files

    generated = synthetic_files(ROOT)

    for path, data in generated.items():
        assert "generated" in data["provenance"]["mockup"]

    textile = json.load((ROOT / "data/case_study_textile.json").open())
    assert "illustrative" in textile["provenance"]["mockup"]


def test_every_centre_prices_its_products_above_its_floor():
    """Every product's price is above the centre's floor price."""
    from tools.synthesise import synthetic_files

    assert all(p["base_price_ht"] >= json.load((ROOT / "data/pefcr_categories.json").open())["categories"][d["metadata"]["cpa_code"]]["synthetic_centre"]["price"]["floor"] for d in synthetic_files(ROOT).values() for p in d["products"])


def test_every_synthetic_product_has_sales_at_or_above_its_centre_floor_and_the_other_draws_stand():
    from tools.synthesise import synthetic_files

    files = synthetic_files(ROOT)
    categories = json.load((ROOT / "data/pefcr_categories.json").open())["categories"]
    assert all(p["sales"] >= categories[d["metadata"]["cpa_code"]]["synthetic_centre"]["sales"]["floor"]
               for d in files.values() for p in d["products"])
    first = files["data/case_study_c14-14-30_synthetic.json"]["products"][0]
    assert (first["name"], first["base_price_ht"], first["functional_unit"], first["impacts"]) == (
        "T-shirts S001", 24.39, 54, {"climate_change": 5.6, "ozone_depletion": 8.04e-08, "human_toxicity_cancer": 7.59e-09, "human_toxicity_non_cancer": 7.48e-08, "particulate_matter": 8.58e-07, "ionising_radiation": 0.26, "photochemical_ozone_formation": 0.0189, "acidification": 0.0397, "eutrophication_terrestrial": 0.0919, "eutrophication_freshwater": 0.00151, "eutrophication_marine": 0.0172, "ecotoxicity_freshwater": 55.3, "land_use": 218.0, "water_use": 19.5, "resource_use_minerals_metals": 4.01e-05, "resource_use_fossils": 79.3})
