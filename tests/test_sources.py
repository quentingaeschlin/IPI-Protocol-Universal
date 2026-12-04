"""#32, #42: the dossier prints where every data file comes from, and the Protocol's parameters, as lists."""
import json
import pathlib

import pytest

from tools import parameters, provenance

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _blocks(name):
    from tools import results
    text = results.files()[f"_generated/{name}.qmd"]
    assert "|" not in text, "printed as a list, never a table (#42)"
    return [block for block in text.split("\n- ") if block.strip()]


def test_one_block_per_data_file_with_its_title_file_date_mockup_checksum_and_sources():
    blocks = _blocks("sources")
    assert len(blocks) == len(provenance.data_files(ROOT))
    for path in provenance.data_files(ROOT):
        record = json.loads(path.read_text(encoding="utf-8"))["provenance"]
        block = next(b for b in blocks if f"`{path.name}`" in b)
        title, facts, sources = block.lstrip("- ").split("\\\n")
        assert title.strip() == f"**{record['title']}**"
        assert facts.strip() == (f"`{path.name}` · last changed {record['date']} · "
                                 f"mock-up: {'yes' if record['mockup'] else 'no'} · checksum `{record['checksum'][:12]}`")
        assert sources.strip() == "Sources: " + "; ".join(record["sources"]).rstrip(".") + "."
        assert not sources.strip().endswith("..")


def test_one_block_per_parameter_with_its_meaning_value_and_implementation():
    blocks = _blocks("parameters")
    table = parameters.table(ROOT)
    assert len(blocks) == len(table)
    for name, entry in table.items():
        block = next(b for b in blocks if f"`{name}` = " in b)
        meaning, value, code = block.lstrip("- ").split("\\\n")
        assert meaning.strip() == f"**{entry['meaning']}**"
        assert code.strip() == ("Implemented by " + ", ".join(f"`{ref}`" for ref in entry["implemented_by"]) + "."
                                if entry["implemented_by"] else "**Not implemented.**")


@pytest.mark.parametrize("value, unit, printed", [
    (200.0, "score", "200"), (1.0, "factor", "1.0"), (1.5, "factor", "1.5"), (0.2, "share", "20 %"),
    (0.15, "share", "15 %"), (1.0, "rate", "100 %"), (90, "percentile", "90th percentile"),
    (12, "months", "12 months"), (20, "products", "20 products"), (30, "days", "30 days"),
])
def test_a_value_prints_in_its_own_unit(value, unit, printed):
    from tools import results
    assert results.in_unit(value, unit) == printed


def test_the_sources_document_includes_both_lists_and_is_in_the_dossier():
    text = (ROOT / "annex" / "j-sources.qmd").read_text(encoding="utf-8")
    assert "{{< include /_generated/sources.qmd >}}" in text and "{{< include /_generated/parameters.qmd >}}" in text
    assert "{{< include /annex/j-sources.qmd >}}" in (ROOT / "dossier.qmd").read_text(encoding="utf-8")


def test_the_captured_date_is_gone():
    from tools import results
    assert "captured" not in results.compute()[0]
