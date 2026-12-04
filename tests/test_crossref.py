"""#34: a reference names a heading by label, prints its section and page in the PDF, and links to it in a .md."""
import pathlib
import re
import shutil
import subprocess

import pytest

from tools import crossref, postrender

ROOT = pathlib.Path(__file__).resolve().parents[1]
TYPED_NUMBER = re.compile(r"^#{1,6}\s+\d+(?:\.\d+)*\.?\s")


def _write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


@pytest.fixture()
def tree(tmp_path):
    _write(tmp_path, {
        "_quarto.yml": "project:\n  render:\n    - PAPER.qmd\n    - annex/ANNEX.qmd\n    - dossier.qmd\n",
        "PAPER.qmd": "# Paper {#sec-paper}\n\n## The idea {#sec-idea}\n\nSee @sec-top, and @sec-score.\n\n"
                     "## The score {#sec-score}\n\n```\n@sec-nothing in code is not a reference\n```\n",
        "annex/ANNEX.qmd": "# Ladders {#sec-ladders}\n\n## The open top tier {#sec-top}\n\nBack to @sec-idea.\n",
    })
    return tmp_path


@pytest.mark.parametrize("text, expected", [
    ("The open top tier", "the-open-top-tier"),
    ("The Mathematical Model: $S_{ipi}$", "the-mathematical-model-s_ipi"),
    ('The "Fiscal Factor" Logic', "the-fiscal-factor-logic"),
    ("IPI bins example (France, `data/state_fr.json`, solved)", "ipi-bins-example-france-datastate_frjson-solved"),
    ("Primary vs. Secondary Data", "primary-vs-secondary-data"),
])
def test_an_anchor_is_the_one_github_gives_the_heading(text, expected):
    assert crossref.slug(text) == expected


def test_every_label_is_indexed_with_its_file_and_anchor(tree):
    index, twice = crossref.labels(tree)
    assert index["sec-top"] == (pathlib.Path("annex/ANNEX.qmd"), "The open top tier", "the-open-top-tier")
    assert twice == []


def test_a_reference_in_code_is_not_a_reference(tree):
    assert crossref.references((tree / "PAPER.qmd").read_text()) == ["sec-top", "sec-score"]


def test_a_removed_label_fails_and_names_the_reference(tree):
    annex = tree / "annex/ANNEX.qmd"
    annex.write_text(annex.read_text().replace(" {#sec-top}", ""))
    assert crossref.unresolved(tree) == ["PAPER.qmd: @sec-top"]
    assert crossref.main(["crossref.py", "--check"]) == 0  # the repository's own tree still resolves


def test_a_label_carried_twice_fails(tree):
    paper = tree / "PAPER.qmd"
    paper.write_text(paper.read_text().replace("{#sec-score}", "{#sec-idea}").replace("@sec-score", "@sec-idea"))
    assert "label carried twice: sec-idea" in crossref.unresolved(tree)


def test_a_reference_to_another_file_becomes_a_relative_link(tree):
    index, _ = crossref.labels(tree)
    left = "See **?@sec-top**."
    assert crossref.resolve(left, pathlib.Path("PAPER.qmd"), index) == \
        "See [The open top tier](annex/ANNEX.md#the-open-top-tier)."
    assert crossref.resolve("Back to **?@sec-idea**.", pathlib.Path("annex/ANNEX.qmd"), index) == \
        "Back to [The idea](../PAPER.md#the-idea)."


def test_a_reference_in_the_same_file_loses_the_number_github_never_shows(tree):
    index, _ = crossref.labels(tree)
    left = 'and <a href="#sec-score" class="quarto-xref">Section 1.3</a>.'
    assert crossref.resolve(left, pathlib.Path("PAPER.qmd"), index) == "and [The score](#the-score)."


def test_resolving_an_unknown_label_names_it(tree):
    index, _ = crossref.labels(tree)
    with pytest.raises(KeyError, match="@sec-gone"):
        crossref.resolve("**?@sec-gone**", pathlib.Path("PAPER.qmd"), index)


# The repository itself.

def test_every_reference_in_the_dossier_resolves():
    assert crossref.unresolved() == []


def test_no_heading_types_its_own_number():
    typed = [f"{d.relative_to(ROOT)}: {line}" for d in crossref.documents()
             for line in crossref._lines(d.read_text(encoding="utf-8")) if TYPED_NUMBER.match(line)]
    assert typed == []


def test_every_heading_carries_a_label():
    unlabelled = [f"{d.relative_to(ROOT)}: {line}" for d in crossref.documents()
                  for line in crossref._lines(d.read_text(encoding="utf-8"))
                  if crossref.ANY_HEADING.match(line) and not crossref.HEADING.match(line)]
    assert unlabelled == []


def test_no_part_names_another_by_its_file():
    named = [f"{d.relative_to(ROOT)}: {m.group(0)}" for d in crossref.documents()
             for line in crossref._lines(d.read_text(encoding="utf-8"))
             for m in re.finditer(r"`[^`]*\.q?md[^`]*`|§\s*\d|\bsections? \d+(?:\.\d+)*(?![^(]*\b(?:Table|PEFCR))", line)]
    assert named == []


def test_no_generated_md_keeps_an_unresolved_reference():
    left = [f"{d.with_suffix('.md').relative_to(ROOT)}" for d in crossref.documents()
            if re.search(r"\?@sec-|quarto-xref", d.with_suffix(".md").read_text(encoding="utf-8"))]
    assert left == []


def test_every_link_in_a_generated_md_lands_on_a_heading():
    broken = []
    for document in crossref.documents():
        md = document.with_suffix(".md")
        for target, anchor in re.findall(r"\]\(([^)#\s]*)#([^)\s]+)\)", md.read_text(encoding="utf-8")):
            path = (md.parent / target).resolve() if target else md
            anchors = set()
            seen = {}
            for line in crossref._lines(path.read_text(encoding="utf-8")):
                heading = re.match(r"^#{1,6}\s+(.*?)\s*$", line)
                if heading:
                    a = crossref.slug(heading.group(1))
                    count = seen.get(a, 0)
                    seen[a] = count + 1
                    anchors.add(a if count == 0 else f"{a}-{count}")
            if anchor not in anchors:
                broken.append(f"{md.relative_to(ROOT)} -> {target}#{anchor}")
    assert broken == []


def test_postrender_resolves_the_references_of_each_md(tmp_path, monkeypatch):
    index, _ = crossref.labels()
    label, (target, text, anchor) = next(iter(index.items()))
    md = tmp_path / "x.md"
    md.write_text(f"See **?@{label}**.\n", encoding="utf-8")
    out = postrender.normalise(md.read_text(), "whitepaper.qmd", index=index, source=pathlib.Path("whitepaper.qmd"))
    assert f"[{text}](" in out and "?@" not in out


@pytest.mark.skipif(not (ROOT / "IPI-dossier.pdf").exists() or not shutil.which("pdftotext"),
                    reason="needs the rendered PDF and pdftotext")
def test_the_pdf_names_no_file_and_letters_its_annexes():
    text = subprocess.run(["pdftotext", "-layout", str(ROOT / "IPI-dossier.pdf"), "-"],
                          capture_output=True, text=True, check=True).stdout
    assert not re.findall(r"\b[\w/.-]+\.q?md\b", text)
    assert "??" not in text
    assert re.search(r"Annex [A-Z](?:\.\d+)*, page \d+", text)
    assert re.search(r"Section \d+(?:\.\d+)*, page \d+", text)
