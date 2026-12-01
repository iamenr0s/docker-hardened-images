#!/usr/bin/env python3
"""Extract the Mermaid blocks of docs/ARCHITECTURE.md into docs/architecture/NN-slug.mmd.

ARCHITECTURE.md is the single source: edit the diagrams there, then run this and render.sh.
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = HERE.parent / "ARCHITECTURE.md"


def main():
    text = DOC.read_text()
    found = re.findall(
        r"^## (\d+)\. ([^\n]+)\n(?:(?!^## ).)*?```mermaid\n(.*?)```", text, re.M | re.S
    )
    for old in HERE.glob("*.mmd"):
        old.unlink()
    for num, title, body in found:
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        (HERE / f"{int(num):02d}-{slug}.mmd").write_text(body)
    print(f"{len(found)} diagrams -> {HERE}")


if __name__ == "__main__":
    main()
