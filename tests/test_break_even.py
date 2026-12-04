"""#83: the break-even identity, the rung-by-rung table, and the case products priced at their cohort's median."""
import json
import pathlib
import statistics

import main
from src import neutral

ROOT = pathlib.Path(__file__).resolve().parents[1]
FRANCE = json.loads((ROOT / "data" / "state_fr.json").read_text(encoding="utf-8"))
CASES = ("case_study_textile.json", "case_study_batteries.json", "case_study_botswana.json")


def _products():
    return main.all_products(str(ROOT / "data"))


def _median(code):
    return round(statistics.median(p["base_price_ht"] for p in _products()
                                   if p["cpa_code"] == code and p["_file"].endswith("_synthetic.json")), 2)


def test_the_cleaner_product_may_cost_this_much_more_and_still_be_cheaper_at_the_till():
    assert round(neutral.break_even(0.055, 0.35), 4) == 0.2796


def test_at_equal_rates_there_is_no_premium():
    assert neutral.break_even(0.2, 0.2) == 0.0


def test_the_table_pairs_each_rung_with_each_higher_one():
    table = neutral.break_even_table(FRANCE)
    assert [len(table), table[0][0], table[5][0], round(table[0][5], 4)] == [6, None, None, round(1.35 / 1.021 - 1, 4)]


def test_every_case_product_is_priced_at_its_cohort_s_median():
    cases = [p for p in _products() if p["_file"] in CASES]
    assert [p["base_price_ht"] == _median(p["cpa_code"]) for p in cases] == [True] * 6


def test_no_case_file_types_a_price():
    files = [json.loads((ROOT / "data" / name).read_text(encoding="utf-8")) for name in CASES]
    assert {p["base_price_ht"] for f in files for p in f["products"]} == {main.COHORT_MEDIAN}


def test_the_comparison_prints_the_median_price(capsys):
    main.compare_tax_models(str(ROOT / "data" / "case_study_textile.json"), [str(ROOT / "data" / "state_fr.json")])
    assert f"€{_median('C14.14.30'):>9.2f}" in capsys.readouterr().out
