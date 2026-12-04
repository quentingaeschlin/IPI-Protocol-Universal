"""Cross-references by label (#34): `@sec-x` names a heading `{#sec-x}` anywhere in the dossier.

In the print dossier, tools/dossier-links.lua writes each one as the section and the page ("Annex B.5, page 31").
In the .md files for GitHub, Quarto cannot resolve a reference to another file, and resolves one in the same file
to a section number the .md does not show; after the render, `resolve` turns both into a link to the heading.

`python3 tools/crossref.py --check` names every reference whose label no heading carries, and every label two
headings carry; it runs before every render.
"""
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*\{#(sec-[A-Za-z0-9_-]+)[^}]*\}\s*$")
ANY_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*(?:\{[^}]*\})?\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
REFERENCE = re.compile(r"(?<![\w@])@(sec-[A-Za-z0-9_-]*[A-Za-z0-9])")
# What Quarto leaves in a .md: an unresolved reference, or a same-file one resolved to a number GitHub never shows.
LEFT_UNRESOLVED = re.compile(r"\*\*\?@(sec-[A-Za-z0-9_-]+)\*\*")
LEFT_RESOLVED = re.compile(r'<a href="#(sec-[A-Za-z0-9_-]+)" class="quarto-xref">[^<]*</a>')


def documents(root=ROOT):
    """The dossier's parts, in reading order: what _quarto.yml renders, without the dossier itself."""
    config = yaml.safe_load((root / "_quarto.yml").read_text(encoding="utf-8"))
    return [root / p for p in config["project"]["render"] if p != "dossier.qmd"]


def _lines(text):
    """Each line outside fenced code."""
    fenced = False
    for line in text.splitlines():
        if FENCE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            yield line


def slug(text):
    """The anchor GitHub gives a heading: its text, lower case, without punctuation, spaces as hyphens."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "").replace("$", "")
    return re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")


def labels(root=ROOT):
    """label -> (document, heading text, anchor), and the labels more than one heading carries."""
    found, twice = {}, []
    for document in documents(root):
        seen = {}
        for line in _lines(document.read_text(encoding="utf-8")):
            match = ANY_HEADING.match(line)
            if not match:
                continue
            text = match.group(2)
            anchor = slug(text)
            # GitHub numbers a repeated anchor: the second is -1, the third -2.
            count = seen.get(anchor, 0)
            seen[anchor] = count + 1
            labelled = HEADING.match(line)
            if labelled:
                label = labelled.group(3)
                if label in found:
                    twice.append(label)
                found[label] = (document.relative_to(root), text, anchor if count == 0 else f"{anchor}-{count}")
    return found, twice


def references(text):
    """Every label the text refers to, in order."""
    return [m.group(1) for line in _lines(text) for m in REFERENCE.finditer(line)]


def unresolved(root=ROOT):
    """'file: @sec-x' for every reference no heading answers, and 'label carried twice: sec-x'."""
    index, twice = labels(root)
    sources = documents(root) + sorted((root / "_generated").glob("*.qmd"))
    missing = [f"{path.relative_to(root)}: @{label}" for path in sources if path.exists()
               for label in references(path.read_text(encoding="utf-8")) if label not in index]
    return missing + [f"label carried twice: {label}" for label in twice]


def link(label, source, index):
    """A Markdown link from the .md of `source` to the heading `label`."""
    if label not in index:
        raise KeyError(f"{source}: @{label} names no heading")
    target, text, anchor = index[label]
    if target == source:
        return f"[{text}](#{anchor})"
    relative = pathlib.Path(*[".."] * (len(source.parts) - 1), target.with_suffix(".md"))
    return f"[{text}]({relative.as_posix()}#{anchor})"


def resolve(markdown, source, index):
    """The .md with every reference Quarto left a link to its heading. `source` is the .qmd, relative to the root."""
    markdown = LEFT_UNRESOLVED.sub(lambda m: link(m.group(1), source, index), markdown)
    return LEFT_RESOLVED.sub(lambda m: link(m.group(1), source, index), markdown)


def main(argv):
    if argv[1:] != ["--check"]:
        print("usage: crossref.py --check", file=sys.stderr)
        return 2
    problems = unresolved()
    for problem in problems:
        print(f"crossref: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
