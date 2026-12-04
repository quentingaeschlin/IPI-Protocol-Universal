"""After `quarto render` (#27): each generated .md names its source, and keeps the house Markdown style.

Quarto lists what it wrote in QUARTO_PROJECT_OUTPUT_FILES. For every .md among them: the leading blank lines
pandoc writes go, an ordered list item takes one space after its number (markdownlint MD030), table rows lose
pandoc's padding, a figure becomes Markdown with its caption in italics, a passage marked illustrative or
cited (#33) loses its marking, a box of key points becomes a block quote (#36), a reference to a labelled heading becomes a link to it (#34), and a first line
says the file is generated from its .qmd.
"""
import html
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from tools import crossref  # noqa: E402

ORDERED = re.compile(r"^(\s*\d+\.)  +", re.MULTILINE)
CELL = re.compile(r"(?<!\\)\|")
MARKED = re.compile(r'<span class="(?:illustrative|cited)">(.*?)</span>')
KEYBOX = re.compile(r'^<div class="keybox" title="([^"]*)">\n\n(.*?)\n\n</div>$', re.MULTILINE | re.DOTALL)
FIGURE = re.compile(r'^<img src="([^"]+)" data-fig-alt="([^"]*)" alt="([^"]*)" />$', re.MULTILINE)


def _figure(match):
    """A figure as Markdown, not HTML (markdownlint MD033): its text alternative as the image's alt, its caption
    in italics below."""
    src, alt, caption = (html.unescape(g) for g in match.groups())
    return f"![{alt}]({src})\n\n*{caption}*"



def _keybox(match):
    """A box of key points as a block quote headed by its title: Markdown, not HTML (markdownlint MD033)."""
    title, body = match.groups()
    return "\n".join(f"> {line}".rstrip() for line in [f"**{title}**", ""] + body.split("\n"))


def _row(line):
    """A table row as `| a | b |`: pandoc pads cells and writes compact delimiters, markdownlint wants neither."""
    cells = [c.strip() for c in CELL.split(line.strip())[1:-1]]
    return "| " + " | ".join(cells) + " |"


def normalise(text, name, index=None, source=None):
    """The house Markdown of one generated .md; `index` and `source` (the .qmd, relative to the root) resolve its
    references."""
    if index is not None:
        text = crossref.resolve(text, source, index)
    body = ORDERED.sub(r"\1 ", text.lstrip("\n")).rstrip("\n") + "\n"
    body = "\n".join(_row(line) if line.startswith("|") else line for line in body.split("\n"))
    body = FIGURE.sub(_figure, body)
    body = KEYBOX.sub(_keybox, body)
    body = MARKED.sub(r"\1", body)
    return f"<!-- Generated from {name} by `quarto render`: edit the .qmd, not this file. -->\n\n{body}"


def main():
    index, _ = crossref.labels()
    for name in os.environ.get("QUARTO_PROJECT_OUTPUT_FILES", "").splitlines():
        path = pathlib.Path(name)
        if path.suffix == ".md" and path.exists():
            source = path.resolve().relative_to(crossref.ROOT).with_suffix(".qmd")
            text = normalise(path.read_text(encoding="utf-8"), source.name, index=index, source=source)
            path.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
