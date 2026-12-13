#!/usr/bin/env python3
"""Check that every class and attribute targeted by assets/css/custom.css occurs in the built site.

Hextra sometimes changes its markup in releases that aren't marked as breaking.
When that happens, our overrides silently stop applying.

Usage: check-custom-css.py <custom.css> <build dir>
"""

import pathlib
import re
import sys
from html.parser import HTMLParser

# Classes that are only added by JavaScript, so they don't occur in the static HTML.
RUNTIME_CLASSES = {"dark"}


class Collector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.classes = set()
        self.attributes = set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            self.attributes.add(name)
            if name == "class" and value:
                self.classes.update(value.split())


def selectors(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for prelude in re.findall(r"([^{}]+)\{", css):
        prelude = prelude.strip()
        if not prelude.startswith("@"):
            yield " ".join(prelude.split())


def targets(selector):
    # Arguments of :is(), :not() and :where() are either alternatives (e.g. Chroma token classes,
    # not all of which occur on every site) or negations, so they don't need to exist.
    while True:
        stripped = re.sub(r":(?:is|not|where)\([^()]*\)", "", selector)
        if stripped == selector:
            break
        selector = stripped
    classes = {c.replace("\\", "") for c in re.findall(r"\.((?:[\w-]|\\.)+)", selector)}
    attributes = set(re.findall(r"\[([\w-]+)", selector))
    return classes - RUNTIME_CLASSES, attributes


def main():
    css_path, build_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    if not css_path.exists():
        print(f"{css_path} doesn't exist, nothing to check")
        return 0

    collector = Collector()
    for page in build_dir.rglob("*.html"):
        collector.feed(page.read_text(encoding="utf-8"))

    missing = {}  # class or attribute -> selectors using it
    for selector in selectors(css_path.read_text(encoding="utf-8")):
        classes, attributes = targets(selector)
        for target in [f".{c}" for c in classes - collector.classes] + [f"[{a}]" for a in attributes - collector.attributes]:
            missing.setdefault(target, []).append(selector)
    for target, used_in in sorted(missing.items()):
        used_in = list(dict.fromkeys(used_in))
        print(f"::error file={css_path}::{target} doesn't occur in the built site, but custom.css uses it in: {' | '.join(used_in)}")
    if not missing:
        print(f"All classes and attributes targeted by {css_path} occur in the built site.")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
