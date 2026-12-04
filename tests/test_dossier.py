"""#32: one command takes the repository from an edited JSON file to a current PDF and current .md files."""
import datetime
import json
import pathlib

import pytest
import yaml

from tools import build_info, dossier

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _steps(log, failing=None):
    def step(name):
        def run():
            log.append(name)
            return 1 if name == failing else 0
        return name, run
    return [step(name) for name in dossier.STEP_NAMES]


def test_the_steps_run_in_this_order():
    assert dossier.STEP_NAMES == ["cohorts", "thresholds", "provenance", "parameters", "figures", "render"]
    assert [name for name, _ in dossier.steps()] == dossier.STEP_NAMES


def test_every_step_runs_when_none_fails(capsys):
    log = []
    assert dossier.run(_steps(log), changed=lambda: ["data/state_fr.json", "_variables.yml"]) == 0
    assert log == dossier.STEP_NAMES
    out = capsys.readouterr().out
    assert "changed: data/state_fr.json" in out and "changed: _variables.yml" in out


def test_the_first_failing_step_stops_the_run_and_is_named(capsys):
    log = []
    assert dossier.run(_steps(log, failing="figures"), changed=lambda: []) == 1
    assert log == ["cohorts", "thresholds", "provenance", "parameters", "figures"]
    assert "step 'figures' failed" in capsys.readouterr().out


def test_an_unchanged_tree_says_so(capsys):
    assert dossier.run(_steps([]), changed=lambda: []) == 0
    assert "nothing changed" in capsys.readouterr().out


def test_the_build_line_names_the_commit():
    assert build_info.describe("3f2a9c1", modified=False) == "3f2a9c1"
    assert build_info.describe("3f2a9c1", modified=True) == "3f2a9c1, modified"
    assert build_info.describe(None, modified=False) == "not a git checkout"


def test_a_release_build_names_its_release():
    assert build_info.describe("3f2a9c1", modified=False, tag="3.0.0") == "release 3.0.0"
    assert build_info.describe("3f2a9c1", modified=True, tag="3.0.0") == "3f2a9c1, modified"


def test_every_data_file_carries_the_code_version():
    from src import __version__
    found = {p.name: json.loads(p.read_text(encoding="utf-8")).get("protocol_version")
             for p in sorted((ROOT / "data").glob("*.json"))}
    assert {name: v for name, v in found.items() if v is not None and v != __version__} == {}
    assert __version__ in found.values()


def test_the_build_file_is_metadata_and_never_committed(tmp_path):
    build_info.write(tmp_path, "3f2a9c1, modified", "3 December 2026")
    assert yaml.safe_load((tmp_path / "_build.yml").read_text(encoding="utf-8")) == {
        "build": "3f2a9c1, modified", "built": "3 December 2026"}
    assert "/_build.yml" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_the_cover_is_dated_by_its_commit():
    assert build_info.dated("2026-12-03", modified=False, today=datetime.date(2026, 12, 9)) == "3 December 2026"


def test_a_build_from_uncommitted_changes_is_dated_today():
    today = datetime.date(2026, 12, 9)
    assert [build_info.dated("2026-12-03", True, today), build_info.dated(None, False, today)] == ["9 December 2026"] * 2


def test_the_cover_shows_the_version_and_the_build_and_no_captured_date():
    front = yaml.safe_load((ROOT / "dossier.qmd").read_text(encoding="utf-8").split("---")[1])
    assert front["metadata-files"] == ["_build.yml"]
    assert front["house"]["meta"] == [{"label": "Author", "value": "Quentin Gaeschlin"},
                                      {"label": "Version", "value": "{{< var version >}}"},
                                      {"label": "Date", "value": "{{< meta built >}}"},
                                      {"label": "Licence", "value": "CC BY 4.0"},
                                      {"label": "Built from", "value": "{{< meta build >}}"}]


def test_every_render_writes_the_build_file_before_it_checks_the_figures():
    config = yaml.safe_load((ROOT / "_quarto.yml").read_text(encoding="utf-8"))
    assert config["project"]["pre-render"] == ["python3 tools/build_info.py", "python3 tools/results.py --check",
                                                  "python3 tools/crossref.py --check"]


def test_ci_runs_the_one_command_in_place_of_a_plain_render():
    path = ROOT / ".socle" / "checks.yaml"
    if not path.exists():
        pytest.skip("the check list is left out of a published snapshot")
    checks = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert checks.get("off", checks.get(False)) == ["quarto"]  # YAML 1.1 reads a bare `off` as False, as socle-checks does
    assert [a["run"] for a in checks["add"]] == ["python3 tools/dossier.py", "git diff --exit-code --stat"]


def test_the_readme_names_the_one_command():
    assert "`python3 tools/dossier.py`" in (ROOT / "README.md").read_text(encoding="utf-8")


def test_the_newest_local_sandbox_image_is_chosen():
    listing = "sandbox-quarto-repo:v9\nsandbox-python-repo:v20\nsandbox-quarto-repo:v14\nsandbox-quarto-repo:<none>\n"
    assert dossier.sandbox_image(listing) == "sandbox-quarto-repo:v14"
    assert dossier.sandbox_image("sandbox-python-repo:v20\n") is None


def test_the_docker_command_runs_the_one_command_as_the_caller_without_network():
    assert dossier.docker_command("sandbox-quarto-repo:v14", pathlib.Path("/home/user/IPI"), 1000, 1000) == [
        "docker", "run", "--rm", "--network", "none", "--user", "1000:1000",
        "-e", "HOME=/tmp",
        "-v", "/home/user/IPI:/work", "-w", "/work", "--entrypoint", "python3",
        "sandbox-quarto-repo:v14", "tools/dossier.py"]


def test_without_quarto_the_one_command_runs_in_the_sandbox(monkeypatch, capsys):
    ran = []
    monkeypatch.setattr(dossier.shutil, "which", lambda name: None if name == "quarto" else f"/usr/bin/{name}")
    monkeypatch.setattr(dossier, "docker_images", lambda: "sandbox-quarto-repo:v14\n")
    monkeypatch.setattr(dossier, "in_docker", lambda command: ran.append(command) or 0)
    monkeypatch.setattr(dossier, "run", lambda planned, **_: ran.append("local") or 0)
    assert dossier.main() == 0
    assert ran and ran[0][-2:] == ["sandbox-quarto-repo:v14", "tools/dossier.py"] and "local" not in ran
    assert "quarto is not installed here: running in sandbox-quarto-repo:v14" in capsys.readouterr().out


def test_with_quarto_the_one_command_runs_here(monkeypatch):
    ran = []
    monkeypatch.setattr(dossier.shutil, "which", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr(dossier, "run", lambda planned, **_: ran.append("local") or 0)
    assert dossier.main() == 0 and ran == ["local"]


def test_without_quarto_or_the_sandbox_it_stops_before_any_step(monkeypatch, capsys):
    monkeypatch.setattr(dossier.shutil, "which", lambda name: None)
    monkeypatch.setattr(dossier, "run", lambda planned, **_: pytest.fail("no step may run"))
    assert dossier.main() == 1
    out = capsys.readouterr().out
    assert "needs Quarto, or Docker with a sandbox-quarto-repo image" in out


def test_the_build_line_names_the_commit_alone():
    assert "sandbox" not in build_info.describe("3f2a9c1", modified=True)


def test_the_quarto_version_is_declared():
    config = yaml.safe_load((ROOT / "_quarto.yml").read_text(encoding="utf-8"))
    assert config["quarto-required"] == ">=1.10.18"
