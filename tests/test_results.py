"""#27: the dossier quotes figures the code computes, never typed ones."""
import importlib
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
VAR = re.compile(r"\{\{< var (\S+) >\}\}")
INCLUDE = re.compile(r"\{\{< include /(\S+) >\}\}")


def results():
    return importlib.import_module("tools.results")


def _sources():
    return [p for p in ROOT.rglob("*.qmd") if "_extensions" not in p.parts and ".quarto" not in p.parts]


def test_the_committed_figures_and_tables_are_what_the_code_computes():
    module = results()
    assert {path: (ROOT / path).read_text(encoding="utf-8") for path in module.files()} == module.files()


def test_every_claim_the_texts_make_holds():
    assert results().failed_claims() == []


def test_a_failed_claim_fails_the_check_that_runs_before_every_render(monkeypatch):
    module = results()
    real = module.compute

    def flipped():
        variables, tables, claims = real()
        return variables, tables, claims + [("a claim that no longer holds", False)]

    monkeypatch.setattr(module, "compute", flipped)
    assert module.main(["--check"]) == 1
    assert "    - python3 tools/results.py --check" in (ROOT / "_quarto.yml").read_text(encoding="utf-8")


def test_every_figure_a_text_quotes_exists_and_every_include_is_there():
    known = set(results().compute()[0])
    used, included = set(), set()
    for path in _sources():
        text = path.read_text(encoding="utf-8")
        used |= set(VAR.findall(text))
        included |= set(INCLUDE.findall(text))
    assert used - known == set()
    assert [p for p in included if not (ROOT / p).exists()] == []


def test_every_dossier_document_is_rendered_and_in_the_print_dossier():
    config = (ROOT / "_quarto.yml").read_text(encoding="utf-8")
    dossier = (ROOT / "dossier.qmd").read_text(encoding="utf-8")
    documents = sorted(str(p.relative_to(ROOT)) for p in _sources()
                       if p.name != "dossier.qmd" and "_generated" not in p.parts)
    assert all(f"    - {d}" in config and f"{{{{< include /{d} >}}}}" in dossier for d in documents)
    assert all((ROOT / d).with_suffix(".md").exists() for d in documents)


def test_the_generated_documents_say_so_on_their_first_line():
    for path in _sources():
        if path.name != "dossier.qmd" and "_generated" not in path.parts:
            first = path.with_suffix(".md").read_text(encoding="utf-8").splitlines()[0]
            assert first == f"<!-- Generated from {path.name} by `quarto render`: edit the .qmd, not this file. -->"


def test_the_hand_written_texts_quote_the_computed_figures():
    v = results().compute()[0]
    readme, faq = (ROOT / "README.md").read_text(encoding="utf-8"), (ROOT / "FAQ.md").read_text(encoding="utf-8")
    for text in (readme, faq):
        assert f"same pre-VAT price, {v['tee_median']}" in text and f"within {v['max_gap']}" in text
        assert f"at {v['tee_cmo_good']} each and under the IPI at {v['tee_fr_good']} and {v['tee_fr_bad']}" in text
        assert f"{v['tee_fr_saving']} cheaper" in text and "annex/d-vat.md#the-break-even-premium" in text
    assert f"{v['tee_fr_rate_good']} and {v['tee_fr_rate_bad']} in the same French shop" in readme
    assert f"for {v['states_count']} benchmarked states" in readme
    assert f"trimmed of its dirtiest {v['trim_share']}" in readme and f"plus {v['synthetic_count']} synthetic products" in readme
    assert f"less than {v['tee_inversion']} times" in faq and f"{v['stone_fr_good']} against {v['stone_fr_bad']}" in faq
    assert f"up to a pre-VAT cost {v['tee_fr_break_even']} above" in readme
    assert f"by {v['demand_10_abs_range']} across the {v['pairs']} benchmarked pairs" in faq
    assert f"data of good quality costs {v['fr_penalty_good_pct']} on the impact" in faq
    assert f"the non-declaration rate, {v['fr_ndr']} in France, above the {v['fr_top_rate']} the worst declarer pays" in faq


def test_postrender_keeps_the_house_markdown_style():
    module = importlib.import_module("tools.postrender")
    out = module.normalise("\n\n# T\n\n1.  one\n\n|a|b|\n|:---|:---|\n| 1   | 2 |\n", "T.qmd")
    assert out == ("<!-- Generated from T.qmd by `quarto render`: edit the .qmd, not this file. -->\n\n"
                   "# T\n\n1. one\n\n| a | b |\n| :--- | :--- |\n| 1 | 2 |\n")


def test_postrender_writes_a_figure_as_markdown_with_its_caption():
    module = importlib.import_module("tools.postrender")
    out = module.normalise('# T\n\n<img src="../figures/a.svg" data-fig-alt="Two &#39;bars&#39;" alt="The caption" />\n', "T.qmd")
    assert out.endswith("# T\n\n![Two 'bars'](../figures/a.svg)\n\n*The caption*\n")


def test_postrender_drops_the_marking_of_illustrative_and_cited_passages():
    module = importlib.import_module("tools.postrender")
    out = module.normalise('A <span class="illustrative">50% cotton</span> shirt, <span class="cited">27 Member States</span>.\n',
                           "T.qmd")
    assert out.endswith("A 50% cotton shirt, 27 Member States.\n")


def test_no_table_row_quotes_a_figure_through_var():
    # Quarto drops a `var` inside a table cell in the PDF (#25): tables come from _generated/ instead.
    rows = [(p.name, line) for p in _sources() for line in p.read_text(encoding="utf-8").splitlines()
            if line.startswith("|") and "{{< var" in line]
    assert rows == []


def test_the_open_top_passage_counts_compliant_products_only():
    variables = results().compute()[0]

    def percent(key):
        return float(variables[key].rstrip(" %"))

    assert percent("a_top_rate") < percent("c_top_rate_max") <= percent("open_top_ceiling")
    assert (variables["worst_tshirts"], variables["worst_diamonds"]) == ("177.39", "176.77")
