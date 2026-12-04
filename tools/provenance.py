"""Provenance of the data files (#32): where each one's figures come from, and when its content last changed.

Every `data/*.json` but the schema carries `provenance`: its title, its sources, what in it is a mock-up, the date
its content last changed and the checksum of that content. `python3 tools/provenance.py` stamps every file: a
file whose content no longer matches its checksum takes today's date and the new checksum. `--check` exits 1 when
a file lacks provenance or its checksum does not match.
"""
import copy
import hashlib
import json
import pathlib
import sys
from datetime import date

KEYS = ("title", "sources", "mockup", "date", "checksum")
NOT_DATA = {"schema_ipi.json"}


def canonical(document):
    """The one text form every data file is written in."""
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def checksum(document):
    """SHA-256 of the document without its provenance date and checksum."""
    content = copy.deepcopy(document)
    for key in ("date", "checksum"):
        content.get("provenance", {}).pop(key, None)
    return hashlib.sha256(json.dumps(content, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def stamp(document, today):
    """The document with today's date and a new checksum if its content changed, else unchanged."""
    record = document.get("provenance", {})
    digest = checksum(document)
    if record.get("checksum") == digest and record.get("date"):
        return document
    stamped = {**record, "date": today, "checksum": digest}
    return {"provenance": {key: stamped.get(key) for key in KEYS},
            **{k: v for k, v in document.items() if k != "provenance"}}


def data_files(root):
    return sorted(p for p in (pathlib.Path(root) / "data").glob("*.json") if p.name not in NOT_DATA)


def problem(document):
    """Why a document's provenance does not hold, or None."""
    record = document.get("provenance")
    if not isinstance(record, dict) or tuple(record) != KEYS:
        return f"provenance must hold exactly {', '.join(KEYS)}"
    if record["checksum"] != checksum(document):
        return "content changed since its provenance was stamped: run python3 tools/dossier.py"
    return None


def check(root):
    """The data files, relative to `root`, whose provenance is missing or does not match their content."""
    root = pathlib.Path(root)
    return [str(p.relative_to(root)) for p in data_files(root)
            if problem(json.loads(p.read_text(encoding="utf-8")))]


def main(argv=None, root=None, today=None):
    """Stamp every data file, or with --check report the ones whose provenance does not hold."""
    argv = sys.argv[1:] if argv is None else argv
    root = pathlib.Path(root or pathlib.Path(__file__).resolve().parents[1])
    if argv == ["--check"]:
        for path in data_files(root):
            reason = problem(json.loads(path.read_text(encoding="utf-8")))
            if reason:
                print(f"{path.relative_to(root)}: {reason}")
        return 1 if check(root) else 0
    today = today or date.today().isoformat()
    for path in data_files(root):
        text = path.read_text(encoding="utf-8")
        stamped = canonical(stamp(json.loads(text), today))
        if stamped != text:
            path.write_text(stamped, encoding="utf-8")
            print(f"stamped {path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
