#!/usr/bin/env python3
"""Report the PDF page on which a phrase occurs.

Every quotation this task takes from a paper is cited to a page, and the page has to
be the page of the PDF that was actually retrieved -- arXiv versions repaginate. This
reads the PDF once with pdftotext and counts form feeds, so the number it prints is
the page index a reader opening that same file will see.

Usage:  pdf_find.py <pdf> <phrase> [<phrase> ...]
"""
import subprocess
import sys
from pathlib import Path


def pages(pdf: Path) -> list[str]:
    out = subprocess.run(["pdftotext", "-layout", str(pdf), "-"],
                         capture_output=True, text=True).stdout
    return out.split("\f")


if __name__ == "__main__":
    pdf = Path(sys.argv[1])
    pg = pages(pdf)
    for phrase in sys.argv[2:]:
        hits = [i + 1 for i, p in enumerate(pg) if phrase in " ".join(p.split())]
        print(f"{phrase!r}: pages {hits}")
