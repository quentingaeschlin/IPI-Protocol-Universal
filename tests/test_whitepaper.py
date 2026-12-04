"""#36: the whitepaper is one document, in the glossary's words, with no file, command or false precision."""
import pathlib
import re
import pytest

import yaml

from tools import crossref

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAPER = ROOT / "whitepaper.qmd"
AVOID = ["VAT value", "VAT level", "VAT bin", "base 100", "gap fill", "default penalty", "worst-in-class penalty",
         "CMO", "FMO", "phase one", "phase 1", "Smart VAT", "tier", "peer group", "anchor", "Save the World",
         "kills", "this repository", "the repository"]
TERMS = ["cohort mean", "product category", "impact category", "cohort", "trimmed mean", "representative product",
         "synthetic cohort", "functional unit", "data quality rating", "penalty ladder", "non-declaration rate", "IPI bin", "threshold", "ladder", "rung",
         "nominal rate", "revenue neutrality"]
# Parameters of the Protocol, quoted exactly as set; every other figure in the paper is rounded (#35).
EXACT = {"silent_ipi", "compliant_dqr"}


def _text():
    return PAPER.read_text(encoding="utf-8")


def _prose():
    return re.sub(r"\{\{<.*?>\}\}|\{#sec-[^}]*\}|@sec-[\w-]+|\]\([^)]*\)", " ", _text())


def test_the_whitepaper_replaces_the_old_one_in_the_dossier():
    assert not (ROOT / "WHITEPAPER.qmd").exists()
    dossier = (ROOT / "dossier.qmd").read_text(encoding="utf-8")
    assert dossier.index("{{< include /whitepaper.qmd >}}") < dossier.index("::: {.annexes}")


def test_it_has_the_eleven_sections_of_the_outline():
    sections = [line for line in crossref._lines(_text()) if line.startswith("## ")]
    assert len(sections) == 11, sections


def test_it_is_about_the_length_agreed():
    words = len(re.findall(r"[A-Za-z][\w'-]*", _prose()))
    assert 5500 <= words <= 8500, words  # a target of about 8,000, not a hard cap


def test_no_word_the_glossary_avoids():
    found = [w for w in AVOID if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", _prose(), flags=re.I)]
    assert found == []


def test_category_is_always_a_product_or_an_impact_category():
    bare = [m.group(0) for m in re.finditer(r"(?<!product )(?<!impact )\bcategor(?:y|ies)\b(?! Rules)", _prose(), flags=re.I)]
    assert bare == []


def test_every_glossary_term_is_used():
    missing = [t for t in TERMS if not re.search(rf"\b{re.escape(t)}", _prose(), flags=re.I)]
    assert missing == []


def test_no_file_command_or_field_name():
    text = _prose()
    assert "`" not in text
    assert not re.findall(r"\b[\w/-]+\.(?:py|json|qmd|md|yml|svg)\b|\bpython3?\b", text)


def test_no_figure_quoted_with_false_precision():
    values = yaml.safe_load((ROOT / "_variables.yml").read_text(encoding="utf-8"))
    used = set(re.findall(r"\{\{< var (\w+) >\}\}", _text()))
    precise = sorted(k for k in used - EXACT if re.fullmatch(r"-?\d+\.\d+", str(values[k])))
    assert precise == []


def test_every_figure_it_quotes_exists():
    values = yaml.safe_load((ROOT / "_variables.yml").read_text(encoding="utf-8"))
    assert sorted(set(re.findall(r"\{\{< var (\w+) >\}\}", _text())) - set(values)) == []


ANNEX_PROSE = [ROOT / "GLOSSARY.qmd", *sorted((ROOT / "annex").glob("*.qmd")), *sorted((ROOT / "_generated").glob("*.qmd"))]
# The vocabulary terms the glossary retires; the annexes keep their own abbreviations (CMO, FMO) and style.
ANNEX_AVOID = ["VAT value", "VAT level", "VAT bin", "base 100", "gap fill", "default penalty", "worst-in-class penalty",
               "Smart VAT"]


def _annex_prose(path):
    text = re.sub(r"```.*?```", " ", path.read_text(encoding="utf-8"), flags=re.S)
    if path.name == "GLOSSARY.qmd":
        text = re.sub(r"\*Not used:?\*[^\n]*|^Worst-in-class is not a term[^\n]*|^\*Smart VAT\*[^\n]*", " ", text, flags=re.M)
    return re.sub(r"\{\{<.*?>\}\}|\{#sec-[^}]*\}|@sec-[\w-]+|\]\([^)]*\)", " ", text)


@pytest.mark.parametrize("path", ANNEX_PROSE, ids=lambda p: p.name)
def test_the_glossary_and_annexes_avoid_its_words_and_carry_no_tracker_notes(path):
    prose = _annex_prose(path)
    words = [w for w in ANNEX_AVOID if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", prose, flags=re.I)]
    notes = re.findall(r"\(#\d+\)|\bthe Owner\b|\bworst_in_class\w*", prose)
    assert (words, notes) == ([], [])
