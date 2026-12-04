"""The state benchmark (#16, #23): solve each state's IPI bins for revenue neutrality on each cohort, and write them.

`python3 tools/benchmark.py` writes `thresholds` into every data/state_*.json; `--check` exits 1 when a committed
threshold list differs from what the solver finds today.
"""
import glob
import json
import os
import pathlib
import sys
from datetime import date

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from main import all_products  # noqa: E402
from src import neutral  # noqa: E402
from src.scoring import score_cohorts  # noqa: E402
from tools import provenance  # noqa: E402


def cohorts(root):
    """CPA code -> the scored products of that category, each with its score, its DQR split (#87), price and sales."""
    root = pathlib.Path(root)
    categories = json.loads((root / "data" / "pefcr_categories.json").read_text(encoding="utf-8"))["categories"]
    products = all_products(str(root / "data"))
    scores = {s["name"]: s for s in score_cohorts(products, categories)}
    grouped = {}
    for product in products:
        grouped.setdefault(product["cpa_code"], []).append(dict(product, **scores[product["name"]]))
    return grouped


def solved(root):
    """State file path -> {cpa_code: thresholds} as the solver finds them today."""
    result = {}
    for path in sorted(glob.glob(os.path.join(str(root), "data", "state_*.json"))):
        state = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        result[path] = {code: neutral.neutral_thresholds(cohort, state)["thresholds"]
                        for code, cohort in sorted(cohorts(root).items())}
    return result


def check(root):
    """The state files whose committed thresholds differ from the solver's."""
    differing = []
    for path, thresholds in solved(root).items():
        state = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        if state.get("thresholds") != thresholds:
            differing.append(os.path.relpath(path, str(root)))
    return differing


def main(argv=None):
    """Write the solved thresholds, or with --check report the files that differ."""
    argv = sys.argv[1:] if argv is None else argv
    root = pathlib.Path(__file__).resolve().parents[1]
    if argv == ["--check"]:
        differing = check(root)
        for path in differing:
            print(f"{path}: thresholds differ from the solver's")
        return 1 if differing else 0
    for path, thresholds in solved(root).items():
        state = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        if state.get("thresholds") == thresholds:
            continue
        state["thresholds"] = thresholds
        pathlib.Path(path).write_text(provenance.canonical(provenance.stamp(state, date.today().isoformat())),
                                      encoding="utf-8")
        print(f"wrote {os.path.relpath(path, str(root))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
