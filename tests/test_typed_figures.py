"""#33: no dossier document types a figure the code or the data hold; outside facts and marked narrative may stay."""
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
NUMBER = re.compile(r"(?<![\w.\-/#])\d[\d,]*(?:\.\d+)?")
MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
BEFORE = re.compile(
    r"(?:\b(?:art\.|Art\.|Arts\.?|Articles?|articles?|Article [IVX]+:|items?|steps?|Regulation \(EU\)|Directive(?: \(EU\))?|Tables?|tables?|pages?|"
    r"sections?|Annex|points?|v|version|EF|SR|Class|Figure|figure|MWSTG)\s*|§\s*|" + MONTH + r"\s+)$")
REFERENCE_RUN = re.compile(r"\b(?:art\.|Art\.|Arts\.?|Articles?|articles?|§)[\s\d,\-–()a-z]*$")
YEAR = re.compile(r"(?:19|20)\d\d")


def _documents():
    return sorted(p for p in ROOT.rglob("*.qmd") if not {"_extensions", ".quarto", "_generated"} & set(p.parts)
                  and p.name != "dossier.qmd")


def _prose(text):
    text = re.sub(r"\A---\n.*?\n---\n", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    text = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    for pattern in (r"\{\{<.*?>\}\}", r"`[^`\n]*`", r"\$[^$\n]+\$", r"\]\([^)\s]*\)", r"<!--.*?-->",
                    r"\[[^\]\n]*\]\{\.(?:illustrative|cited)\}", r"^!\[.*$"):
        text = re.sub(pattern, " ", text, flags=re.M)
    return text


def typed_figures(text):
    """(line, figure) for every number typed in prose that is not an outside reference."""
    found = []
    for number, line in enumerate(_prose(text).splitlines(), 1):
        if re.match(r"\s*#", line):
            continue
        for match in NUMBER.finditer(line):
            figure, before, after = match.group(0), line[:match.start()], line[match.end():]
            if before.endswith("(") and before[-2:-1].isdigit():
                continue
            if YEAR.fullmatch(figure.rstrip(",")) or BEFORE.search(before) or REFERENCE_RUN.search(before[-60:]):
                continue
            if re.match(r"\s*" + MONTH, after) or (re.fullmatch(r"\s*", before) and re.match(r"\.\s", after)):
                continue
            found.append((number, figure))
    return found


@pytest.mark.parametrize("case, expected", [
    ("All T-shirts pay 20 % in France.", [(1, "20")]),
    ("A cohort of {{< var cohort_size >}} products.", []),
    ("The VAT Directive, Art. 96 to 98, as amended by Directive (EU) 2022/542.", []),
    ("CGI art. 278-0 bis, 278 bis, 279 and 281 quater.", []),
    ("(Arts 96 to 98 and 105a)", []),
    ("Table 47, page 178 of the PEFCR v3.1, EF 3.1, section 5.", []),
    ("Valid until 31 December 2021, from 18 February 2027.", []),
    ("1. A first step\n2. A second", []),
    ("A [50 % recycled cotton]{.illustrative} shirt.", []),
    ("Batteries above [2 kWh]{.cited}.", []),
    ("Twice the mean scores 133.", [(1, "133")]),
    ("r = S / (200 - S), Art. 77(1), GATT Article III:2, item 3, (#26), in 2024, of it", [(1, "200")]),
    ("`tools/sensitivity.py` moves 10 % of units.", [(1, "10")]),
])
def test_the_detector(case, expected):
    assert typed_figures(case) == expected


@pytest.mark.parametrize("path", _documents(), ids=lambda p: str(p.relative_to(ROOT)))
def test_no_document_types_a_figure(path):
    assert [f"{path.relative_to(ROOT)}:{line}: {figure}"
            for line, figure in typed_figures(path.read_text(encoding="utf-8"))] == []
