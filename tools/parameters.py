"""The Protocol's own parameters (#33): one data file, data/protocol_parameters.json, that the code never contradicts.

Each parameter names the code constants that implement it, as `path:NAME`, `path:Class.NAME` or `path:NAME[key]`,
or none. `python3 tools/parameters.py` lists the parameters no code implements, and exits 1 on a contradiction.
"""
import importlib.util
import json
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
REFERENCE = re.compile(r"(?P<path>[\w/]+\.py):(?P<name>[\w.]+)(?:\[(?P<key>\w+)\])?")


def table(root):
    return json.loads((pathlib.Path(root) / "data" / "protocol_parameters.json").read_text(encoding="utf-8"))["parameters"]


def resolve(code_root, ref):
    """The value the code holds at `ref`."""
    match = REFERENCE.fullmatch(ref)
    if not match:
        raise ValueError(f"not a code reference: {ref}")
    module_name = match["path"][:-3].replace("/", ".")
    if str(code_root) not in sys.path:
        sys.path.insert(0, str(code_root))
    value = importlib.import_module(module_name)
    for part in match["name"].split("."):
        value = getattr(value, part)
    return value[match["key"]] if match["key"] else value


def contradictions(root, code_root=None):
    """One line per code constant whose value differs from its parameter."""
    found = []
    for name, entry in table(root).items():
        for ref in entry["implemented_by"] or []:
            held = resolve(code_root or root, ref)
            if not math.isclose(float(held), float(entry["value"])):
                found.append(f"{name} = {entry['value']} in data/protocol_parameters.json, but {ref} = {held}")
    return found


def not_implemented(root):
    return sorted(name for name, entry in table(root).items() if not entry["implemented_by"])


def main(argv=None, root=None, code_root=None):
    """Flag the parameters no code implements; exit 1 on a contradiction."""
    root = pathlib.Path(root or ROOT)
    for name in not_implemented(root):
        print(f"not implemented: {name}")
    found = contradictions(root, code_root)
    for line in found:
        print(f"contradiction: {line}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
