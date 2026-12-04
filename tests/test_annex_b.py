"""#37 slice B: Annex B, the score, is one file in the glossary's words, with no repository leftovers."""
import pathlib
import re

from test_whitepaper import AVOID

ROOT = pathlib.Path(__file__).resolve().parents[1]
ANNEX = ROOT / "annex" / "b-score.qmd"
OLD = ["methodology/CORE_ALGORYTHM", "methodology/DEFAULT_PENALTY", "methodology/ACTOR_SPECIFIC"]
LEFTOVERS = ["Protocol Version", "Standard Reference", "[ ]", "Reproductibility", "src/"]


def text(path=ANNEX):
    """The file's text, or an empty string while it does not exist."""
    return path.read_text() if path.exists() else ""


def test_the_annex_opens_with_its_cited_label():
    assert text().splitlines()[:1] == ["# The score, from data to 0–200 {#sec-core}"]


def test_the_three_old_files_are_gone():
    assert [p for p in OLD for ext in (".qmd", ".md") if (ROOT / (p + ext)).exists()] == []


def test_the_dossier_includes_the_annex_once_and_the_old_files_never():
    assert [text(ROOT / "dossier.qmd").count(n) for n in ["/annex/b-score.qmd", *OLD]] == [1, 0, 0, 0]


def test_no_word_the_glossary_avoids():
    assert (ANNEX.exists(), [w for w in AVOID if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", text(), flags=re.I)]) == (True, [])


def test_no_repository_leftover():
    assert (ANNEX.exists(), [m for m in LEFTOVERS if m in text()]) == (True, [])


def test_no_shell_command():
    assert (ANNEX.exists(), re.findall(r"python3? (?:tools/|main\.py)\S*", text())) == (True, [])


def test_the_bins_example_moved_to_the_vat_annex():
    assert ["{#sec-core-bins-example}" in text(ROOT / p) for p in ["annex/d-vat.qmd", "annex/b-score.qmd"]] == [True, False]
