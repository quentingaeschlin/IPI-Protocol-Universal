"""#32: every data file says where its figures come from and when its content last changed."""
import copy
import json
import pathlib
import re

import pytest

from tools import provenance

ROOT = pathlib.Path(__file__).resolve().parents[1]
KEYS = ["title", "sources", "mockup", "date", "checksum"]


def _document():
    return {"provenance": {"title": "A state", "sources": ["A law, art. 1"], "mockup": None},
            "rates": [0.05, 0.2]}


def test_every_data_file_but_the_schema_is_covered():
    names = sorted(p.name for p in provenance.data_files(ROOT))
    assert "schema_ipi.json" not in names
    assert len(names) == len(list((ROOT / "data").glob("*.json"))) - 1


@pytest.mark.parametrize("path", provenance.data_files(ROOT), ids=lambda p: p.name)
def test_each_data_file_carries_its_provenance(path):
    record = json.loads(path.read_text(encoding="utf-8"))["provenance"]
    assert list(record) == KEYS
    assert record["title"] and record["sources"] and all(isinstance(s, str) and s for s in record["sources"])
    assert record["mockup"] is None or (isinstance(record["mockup"], str) and record["mockup"])
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", record["date"])
    assert re.fullmatch(r"[0-9a-f]{64}", record["checksum"])


def test_the_committed_checksums_match_the_content():
    assert provenance.check(ROOT) == []


def test_mockup_and_date_live_only_in_the_provenance():
    for path in provenance.data_files(ROOT):
        document = json.loads(path.read_text(encoding="utf-8"))
        assert "mockup" not in document and "date" not in document, path.name
        assert "mockup" not in document.get("metadata", {}) and "date" not in document.get("metadata", {}), path.name


def test_a_first_stamp_writes_the_date_and_the_checksum():
    stamped = provenance.stamp(_document(), "2026-11-12")
    assert stamped["provenance"]["date"] == "2026-11-12"
    assert stamped["provenance"]["checksum"] == provenance.checksum(_document())
    assert list(stamped["provenance"]) == KEYS


def test_an_unchanged_content_keeps_its_date():
    first = provenance.stamp(_document(), "2026-11-12")
    assert provenance.stamp(copy.deepcopy(first), "2026-12-01") == first


def test_a_changed_content_takes_the_new_date_and_checksum():
    first = provenance.stamp(_document(), "2026-11-12")
    edited = copy.deepcopy(first)
    edited["rates"][1] = 0.25
    stamped = provenance.stamp(edited, "2026-12-01")
    assert stamped["provenance"]["date"] == "2026-12-01"
    assert stamped["provenance"]["checksum"] != first["provenance"]["checksum"]


def test_the_checksum_ignores_the_date_and_itself():
    first = provenance.stamp(_document(), "2026-11-12")
    later = copy.deepcopy(first)
    later["provenance"]["date"] = "2027-01-01"
    assert provenance.checksum(first) == provenance.checksum(later) == provenance.checksum(_document())


def test_the_check_names_a_file_edited_without_a_stamp(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "state_x.json").write_text(
        provenance.canonical(provenance.stamp(_document(), "2026-11-12")), encoding="utf-8")
    assert provenance.check(tmp_path) == []
    edited = json.loads((tmp_path / "data" / "state_x.json").read_text(encoding="utf-8"))
    edited["rates"][0] = 0.07
    (tmp_path / "data" / "state_x.json").write_text(provenance.canonical(edited), encoding="utf-8")
    assert provenance.check(tmp_path) == ["data/state_x.json"]


def test_the_check_names_a_file_without_provenance(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "state_x.json").write_text(provenance.canonical({"rates": [0.2]}), encoding="utf-8")
    assert provenance.check(tmp_path) == ["data/state_x.json"]


def test_main_stamps_every_file_and_a_second_run_changes_nothing(tmp_path):
    (tmp_path / "data").mkdir()
    target = tmp_path / "data" / "state_x.json"
    target.write_text(json.dumps(_document()), encoding="utf-8")
    assert provenance.main([], root=tmp_path, today="2026-11-12") == 0
    once = target.read_text(encoding="utf-8")
    assert json.loads(once)["provenance"]["date"] == "2026-11-12"
    assert provenance.main([], root=tmp_path, today="2026-12-01") == 0
    assert target.read_text(encoding="utf-8") == once
    assert provenance.main(["--check"], root=tmp_path) == 0


@pytest.mark.parametrize("path", sorted((ROOT / "data").glob("*.json")), ids=lambda p: p.name)
def test_every_data_file_is_written_in_the_canonical_form(path):
    text = path.read_text(encoding="utf-8")
    assert text == provenance.canonical(json.loads(text))


def test_the_committed_thresholds_are_what_the_solver_finds():
    from tools import benchmark
    assert benchmark.check(ROOT) == []
