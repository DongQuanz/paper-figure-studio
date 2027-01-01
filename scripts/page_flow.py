#!/usr/bin/env python3
"""Compare the word flow of two builds of a paper, page by page (needs Poppler's pdftotext).

Usage: python scripts/page_flow.py before.pdf after.pdf
Use after replacing a figure: only the pages holding the changed figures should be listed.
Exit code 1 when the page count differs or any page is listed.
"""
import re
import subprocess
import sys

WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')


def pages(pdf):
    out = subprocess.run(["pdftotext", "-bbox", pdf, "-"], check=True, capture_output=True, text=True).stdout
    return [[(m[4], *map(float, m[:4])) for m in WORD.findall(p)] for p in out.split("<page ")[1:]]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    before, after = pages(sys.argv[1]), pages(sys.argv[2])
    print(f"pages: {len(before)} -> {len(after)}")
    changed = len(before) != len(after)
    for n, (a, b) in enumerate(zip(before, after), 1):
        if [w[0] for w in a] != [w[0] for w in b]:
            print(f"page {n}: words differ")
            changed = True
        else:
            shift = max((abs(p - q) for x, y in zip(a, b) for p, q in zip(x[1:], y[1:])), default=0)
            if shift > 0.01:
                print(f"page {n}: same words, moved up to {shift:.2f} pt")
                changed = True
    if not changed:
        print("identical word flow")
    sys.exit(int(changed))


if __name__ == "__main__":
    main()
