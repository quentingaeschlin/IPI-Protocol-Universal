"""#37 slice D: Annex D, from score to VAT with revenue neutrality, is one file in the glossary's words, with no leftovers."""
import pathlib
import re

from test_whitepaper import AVOID

ROOT = pathlib.Path(__file__).resolve().parents[1]
ANNEX = ROOT / "annex" / "d-vat.qmd"
HEADING = "# From score to VAT, with revenue neutrality {#sec-vat}"
OLD = ["fiscal-models/VAT_MODULATION", "fiscal-models/REVENUE_NEUTRAL"]
CITED = ["sec-vat", "sec-vat-open-top", "sec-core-bins-example", "sec-neutral", "sec-neutral-simulation",
         "sec-neutral-market-moves", "sec-neutral-social-justice", "sec-neutral-anti-fraud"]
LEFTOVERS = ["Protocol Version", "Standard Reference", "**Infrastructure:**", "**Scenario:**", "**Objective:**",
             "> **Notice.**", "> **Proposal.**", "[ ]", "Reproductibility", "src/", "\n---\n"]


def text(path=ANNEX):
    """The file's text, or an empty string while it does not exist."""
    return path.read_text() if path.exists() else ""


def test_the_annex_opens_with_its_heading():
    assert text().splitlines()[:1] == [HEADING]


def test_the_old_files_are_gone():
    assert [p for p in OLD for ext in (".qmd", ".md") if (ROOT / (p + ext)).exists()] == []


def test_the_dossier_includes_the_annex_once_and_the_old_files_never():
    dossier_text = text(ROOT / "dossier.qmd")
    counts = [dossier_text.count(n) for n in ["/annex/d-vat.qmd", *OLD]]
    assert counts == [1, 0, 0]


def test_every_cited_label_is_kept():
    assert (ANNEX.exists(), [lab for lab in CITED if "{#" + lab + "}" not in text()]) == (True, [])


def test_no_word_the_glossary_avoids():
    assert (ANNEX.exists(), [w for w in AVOID if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", text(), flags=re.I)]) == (True, [])


def test_no_leftover():
    assert (ANNEX.exists(), [m for m in LEFTOVERS if m in text()]) == (True, [])


def test_no_shell_command():
    assert (ANNEX.exists(), re.findall(r"python3? (?:tools/|main\.py)\S*", text())) == (True, [])


def test_the_directive_is_set_out_once():
    assert (ANNEX.exists(), text().count("Art. 105a")) == (True, 1)
