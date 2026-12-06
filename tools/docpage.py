#!/usr/bin/env python3
"""Render a court-opinion page to PNG and find where phrases sit on it, for MG02 document shots.

  tools/docpage.py <pdf> <page> [--find "phrase" ...] [--png out.png] [--dpi 200]

Prints JSON: the page size and, for each phrase, one rectangle per printed line it covers, as
fractions of the page ([x, y, w, h], origin top left). The doc template lights these rectangles
and masks the rest of the page. Matching ignores case, punctuation and curly quotes, and takes the
first occurrence; add more words to the phrase to pick a later one. A phrase that is not on the
page is an error, so a crop can never point at the wrong text.
"""

import argparse
import html
import json
import re
import subprocess
import sys


def norm(w):
    w = w.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"[^a-z0-9']", "", w.lower())


def words_on_page(pdf, page):
    xml = subprocess.run(["pdftotext", "-bbox-layout", "-f", str(page), "-l", str(page), pdf, "-"],
                         capture_output=True, text=True, check=True).stdout
    pw, ph = map(float, re.search(r'<page width="([\d.]+)" height="([\d.]+)"', xml).groups())
    words = []
    for li, line in enumerate(re.findall(r"<line [^>]*>(.*?)</line>", xml, re.S)):
        for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', line):
            x0, y0, x1, y1 = map(float, m.groups()[:4])
            text = html.unescape(m.group(5))
            if norm(text):
                words.append({"t": norm(text), "raw": text, "line": li, "box": (x0, y0, x1, y1)})
    return pw, ph, words


def find(words, phrase, pw, ph):
    target = [norm(w) for w in phrase.split() if norm(w)]
    seq = [w["t"] for w in words]
    for i in range(len(seq) - len(target) + 1):
        if seq[i:i + len(target)] == target:
            hit = words[i:i + len(target)]
            rects = []
            for li in sorted({w["line"] for w in hit}):
                bs = [w["box"] for w in hit if w["line"] == li]
                x0, y0 = min(b[0] for b in bs), min(b[1] for b in bs)
                x1, y1 = max(b[2] for b in bs), max(b[3] for b in bs)
                rects.append([round(x0 / pw, 4), round(y0 / ph, 4), round((x1 - x0) / pw, 4), round((y1 - y0) / ph, 4)])
            return rects
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pdf")
    p.add_argument("page", type=int)
    p.add_argument("--find", action="append", default=[])
    p.add_argument("--png")
    p.add_argument("--dpi", type=int, default=200)
    a = p.parse_args()
    pw, ph, words = words_on_page(a.pdf, a.page)
    out = {"pdf": a.pdf, "page": a.page, "aspect": round(pw / ph, 4), "phrases": {}}
    for phrase in a.find:
        rects = find(words, phrase, pw, ph)
        if rects is None:
            sys.exit(f"not on page {a.page}: {phrase!r}")
        out["phrases"][phrase] = rects
    if a.png:
        stem = a.png[:-4] if a.png.endswith(".png") else a.png
        subprocess.run(["pdftoppm", "-r", str(a.dpi), "-png", "-singlefile", "-f", str(a.page), "-l", str(a.page), a.pdf, stem], check=True)
        out["png"] = stem + ".png"
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
