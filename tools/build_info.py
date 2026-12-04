"""The release or commit a render is built from (#32) and its date, written to the untracked _build.yml the dossier's cover reads."""
import datetime
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def describe(commit, modified, tag=None):
    """The release a clean build of a tagged commit comes from, else the commit, marked when modified."""
    if tag and not modified:
        return f"release {tag}"
    return "not a git checkout" if not commit else f"{commit}, modified" if modified else commit


def written(day):
    """A date written out for the cover, such as 3 December 2026."""
    return f"{day.day} {day.strftime('%B')} {day.year}"


def dated(commit_day, modified, today):
    """The day the text is from: its commit's day, or today when built from uncommitted changes or no checkout."""
    return written(today if modified or not commit_day else datetime.date.fromisoformat(commit_day))


def _git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def write(root, line, day):
    (pathlib.Path(root) / "_build.yml").write_text(f'build: "{line}"\nbuilt: "{day}"\n', encoding="utf-8")


def main():
    modified = bool(_git("status", "--porcelain"))
    tag = _git("describe", "--exact-match", "--tags", "HEAD")
    write(ROOT, describe(_git("rev-parse", "--short", "HEAD"), modified=modified, tag=tag),
          dated(_git("log", "-1", "--format=%cs"), modified, datetime.date.today()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
