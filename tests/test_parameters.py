"""#33: the Protocol's own parameters live in one data file, and the code never contradicts it."""
import json
import pathlib

import pytest

from tools import parameters

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIELDS = ["value", "unit", "meaning", "implemented_by"]


def _table():
    return json.loads((ROOT / "data" / "protocol_parameters.json").read_text(encoding="utf-8"))["parameters"]


def test_each_parameter_states_its_value_unit_meaning_and_implementation():
    for name, entry in _table().items():
        assert list(entry) == FIELDS, name
        assert entry["meaning"] and entry["unit"], name
        assert entry["implemented_by"] is None or (entry["implemented_by"] and all(
            isinstance(ref, str) for ref in entry["implemented_by"])), name


def test_the_code_contradicts_no_parameter():
    assert parameters.contradictions(ROOT) == []


@pytest.mark.parametrize("ref, value", [
    ("src/penalty.py:EXCELLENT", 1.0),
    ("src/scoring.py:TRIM_MIN", 20),
    ("src/neutral.py:TOP", 200.0),
])
def test_a_reference_resolves_to_the_code_constant(ref, value):
    assert parameters.resolve(ROOT, ref) == value


def test_a_contradiction_names_the_parameter_its_value_and_the_code(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "protocol_parameters.json").write_text(json.dumps({"parameters": {
        "trim_min": {"value": 25, "unit": "products", "meaning": "m", "implemented_by": ["src/scoring.py:TRIM_MIN"]},
        "validity": {"value": 12, "unit": "months", "meaning": "m", "implemented_by": None}}}), encoding="utf-8")
    assert parameters.contradictions(tmp_path, code_root=ROOT) == [
        "trim_min = 25 in data/protocol_parameters.json, but src/scoring.py:TRIM_MIN = 20"]
    assert parameters.not_implemented(tmp_path) == ["validity"]


def test_the_parameters_that_no_code_implements_are_the_proposals():
    assert parameters.not_implemented(ROOT) == [
        "certification_validity", "expiry_warning", "vat_ceiling"]


def test_the_step_flags_what_is_not_implemented_and_fails_on_a_contradiction(tmp_path, capsys):
    assert parameters.main(root=ROOT) == 0
    out = capsys.readouterr().out
    assert "not implemented: certification_validity" in out
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "protocol_parameters.json").write_text(json.dumps({"parameters": {
        "trim_min": {"value": 25, "unit": "products", "meaning": "m", "implemented_by": ["src/scoring.py:TRIM_MIN"]}}}),
        encoding="utf-8")
    assert parameters.main(root=tmp_path, code_root=ROOT) == 1
    assert "contradiction: trim_min = 25" in capsys.readouterr().out


def test_the_score_scale_has_one_top_in_the_code():
    from src import neutral, scoring
    assert scoring.SCALE_TOP == neutral.TOP == _table()["scale_top"]["value"]
