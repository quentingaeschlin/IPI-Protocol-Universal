"""#104: the glossary ends with one list of the symbols, and a symbol keeps one name across the documents."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
SYMBOLS = ["I", "E_i", "N_i", "W_i", "FU", r"\bar{I}_{cat}", "r", "S_{ipi}", "m", "f", r"\sigma", r"\mu", "Z", r"\Phi",
           "p", r"\bar{p}", "s_p", r"\beta", "x_{(i)}", "n", "t", "s", "k", "S_i", "P_i", "r_{good}", "r_{bad}", "p^*"]


def _sources():
    return [p for p in ROOT.rglob("*.qmd") if not {"_extensions", ".quarto", "_generated"} & set(p.parts)]


def _notation():
    glossary = (ROOT / "GLOSSARY.qmd").read_text(encoding="utf-8")
    return glossary.split("## Notation {#sec-glossary-notation}")[1]


def test_the_glossary_ends_with_the_notation():
    glossary = (ROOT / "GLOSSARY.qmd").read_text(encoding="utf-8")
    assert glossary.count("\n## ") == 4 and "\n## " not in _notation()


def test_every_symbol_has_a_row_with_its_unit():
    rows = {cells[0]: cells for cells in ([c.strip() for c in line.strip("|").split("|")]
                                          for line in _notation().splitlines() if line.startswith("| $"))}
    assert [s for s in SYMBOLS if f"${s}$" not in rows] == []
    assert [s for s, cells in rows.items() if len(cells) != 4 or not all(cells)] == []


def test_a_symbol_keeps_one_name_across_the_documents():
    text = "\n".join(p.read_text(encoding="utf-8") for p in _sources())
    assert re.findall(r"r_\{(?:high|low)\}|[^\w{]S / \(|\(\{\{< var scale_top >\}\} - S\)", text) == []
