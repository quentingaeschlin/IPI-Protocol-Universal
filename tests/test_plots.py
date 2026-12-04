"""#25: products on each state's ladder, and where the receipts move; the charts' data, not their pixels."""
import importlib
import json
import math
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def plots():
    return importlib.import_module("tools.plots")


def neutral():
    return importlib.import_module("src.neutral")


@pytest.fixture(scope="module")
def data():
    return plots().figure_data(ROOT)


def test_every_cohort_has_both_charts_for_all_five_states(data):
    assert sorted(data) == ["C14.14.30", "C27.20.23", "C32.12.11"]
    for panels in data.values():
        assert [p["state"] for p in panels["ladder"]] == [p["state"] for p in panels["receipts"]]
        assert len(panels["ladder"]) == 5


def test_every_dot_sits_at_its_products_multiple_and_the_rate_it_pays(data):
    states = {json.loads(p.read_text())["state_name"]: json.loads(p.read_text()) for p in (ROOT / "data").glob("state_*.json")}
    for code, panels in data.items():
        for panel in panels["ladder"]:
            state = states[panel["state"]]
            for dot in panel["dots"]:
                assert dot["rate"] == neutral().rate(state, state["thresholds"][code], dot["ipi"])
                assert 200 * dot["r"] / (1 + dot["r"]) == pytest.approx(dot["ipi"], abs=0.01)
                assert dot["turnover"] > 0


def test_the_bars_of_each_panel_sum_to_fmo_minus_cmo(data):
    states = {json.loads(p.read_text())["state_name"]: json.loads(p.read_text()) for p in (ROOT / "data").glob("state_*.json")}
    results = importlib.import_module("tools.results")
    for code, panels in data.items():
        for panel in panels["receipts"]:
            state = states[panel["state"]]
            cohort = results.cohort_for(code)
            table = neutral().bins(cohort, state, cpa_code=code)
            assert math.fsum(b["delta"] for b in panel["bars"]) == pytest.approx(table["fmo"] - table["cmo"], abs=0.05)
            assert [b["rate"] for b in panel["bars"]] == state["rates"]


def test_the_committed_figures_are_what_the_module_draws_and_say_what_they_show():
    module = plots()
    drawn = module.files(ROOT)
    assert len(drawn) == 6
    for path, svg in drawn.items():
        assert (ROOT / path).read_text(encoding="utf-8") == svg
        assert "<title>" in svg and "<desc>" in svg


def test_the_documents_embed_the_charts_with_a_caption_and_a_text_alternative():
    for doc, names in (("annex/e-textile.qmd", ["ladder_C14_14_30", "receipts_C14_14_30"]),
                       ("annex/f-battery.qmd", ["ladder_C27_20_23", "receipts_C27_20_23"]),
                       ("annex/g-mining.qmd", ["ladder_C32_12_11", "receipts_C32_12_11"]),
                       ("annex/d-vat.qmd", ["receipts_C14_14_30", "receipts_C27_20_23", "receipts_C32_12_11"])):
        text = (ROOT / doc).read_text(encoding="utf-8")
        for name in names:
            line = next(row for row in text.splitlines() if f"/figures/{name}.svg" in row)
            assert line.startswith("![") and "fig-alt=" in line, (doc, name)
