#!/usr/bin/env python3
"""Write a film's SCRIPT.md from its shot lists and NARRATION.md, so the script people read and the shots the
build uses never drift apart.

  python3 tools/shots_to_script.py films/<slug>

Each part gets its narration (block by block, with slots) and a shot table: when the shot starts (the cue
word, and the time from the last build if there is one), what we see, what is written on screen, and the
source IDs. Edit the shot lists, not SCRIPT.md: this file is regenerated.
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_chapter import narration, tc  # noqa: E402

TAG = {"doc": "ARCHIVE", "docpair": "ARCHIVE", "docstack": "ARCHIVE", "doctext": "ARCHIVE", "photo": "ARCHIVE",
       "footage": "ARCHIVE", "map": "MAP", "timeline": "DIAGRAM", "type": "TITLE", "card": "TITLE",
       "illus": "ILLUS", "flow": "DIAGRAM", "compare": "DIAGRAM", "frames": "DIAGRAM", "folders": "DIAGRAM",
       "fragments": "TEXT", "matrix": "DIAGRAM", "person": "ARCHIVE", "poster": "ARCHIVE", "hook": "TITLE"}


def mmss(t):
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def light_text(x):
    return x["t"] if isinstance(x, dict) else x


def picture(s):
    p, t = s.get("p", {}), s["tpl"]
    if t == "card":
        return f"Chapter card, {p.get('motif', '')} motif"
    if t == "doc":
        how = {"isolate": "everything else masked", "highlight": "the rest dimmed", "reading": "read across the page",
               "sweep": "lit left to right"}.get(p.get("mode", "highlight"), "")
        lit = "; ".join(f"“{light_text(x)}”" for x in p.get("light", []))
        return f"{p['src']} p. {p.get('page', 1)}" + (f", lit: {lit} ({how})" if lit else f" ({how})")
    if t == "docpair":
        return "Two pages side by side: " + " and ".join(f"{x['src']} p. {x.get('page', 1)}" for x in p["pages"])
    if t == "docstack":
        return "Pages stacked: " + ", ".join(f"{a} p. {b}" for a, b in p["pages"])
    if t == "doctext":
        return "Court text typeset on paper: “" + p.get("passage", "") + "”"
    if t == "photo":
        return f"{p['src']}, {p.get('fit', 'full')}, slow push"
    if t == "footage":
        return f"{p['src']} in a {p.get('frame', 'full')} frame"
    if t == "map":
        return f"Map: the lower 48 zoom to {p['state']}, pin on {p['place']}"
    if t == "timeline":
        return "Timeline: " + " → ".join(f"{e['date']} {e['text']}" for e in p["events"])
    if t == "type":
        return f"Type, {p.get('layout', 'title')} layout"
    if t == "illus":
        return f"Illustration: {p.get('kind', '')}"
    if t == "flow":
        return "Chain: " + " → ".join(p["nodes"])
    if t == "compare":
        if p.get("items"):
            return "Panels: " + " · ".join(p["items"])
        return f"Comparison ({p.get('link', '')}): {p.get('left', '')} | {p.get('right', '')}"
    if t == "frames":
        return f"Film frames, {p.get('lit', 0)} of {p.get('count', 0)} lit"
    if t == "folders":
        return "Case folders: " + ", ".join(p["cases"])
    if t == "matrix":
        return "Table: " + "; ".join(f"{a}: {b}" for a, b in p["rows"])
    if t == "person":
        look = {"N": "natural colour", "A": "the film's grade", "C": "cinematic grade"}.get(p.get("look", "A"), "")
        prints = ", ".join(x["src"] for x in p.get("prints", []))
        return f"Photograph{'s' if len(p.get('prints', [])) > 1 else ''} {prints} uncut, as prints ({look}" + \
            (", memorial" if p.get("memorial") else "") + f", {p.get('layout', 'right')} layout)"
    if t == "poster":
        return f"Key art {p['src']} ({p.get('fit', 'poster')}, cinematic grade)"
    if t == "hook":
        if p["kind"] == "quote":
            return "Cold open: quotation as text, word by word"
        if p["kind"] == "montage":
            return "Cold open: hard-cut montage of key art " + ", ".join(x["src"] for x in p["items"])
        return "Cold open: closing card"
    return t


def on_screen(s):
    p = s.get("p", {})
    out = []
    if s["tpl"] == "card":
        out = [p.get("chapter", ""), p.get("title", ""), p.get("sub", ""), p.get("place", "")]
    for ln in p.get("lines", []):
        out.append(ln["t"])
    for k in ("text", "word", "middle"):
        v = p.get(k)
        out += v if isinstance(v, list) else ([v] if v else [])
    if s["tpl"] == "hook" and p.get("kind") == "quote":
        out += [p.get("kick", ""), "“" + p["quote"] + "”"] + list(p.get("attr", []))
    if s["tpl"] == "hook" and p.get("kind") == "montage":
        out += [f"{x['place']} {x['year']}".upper() for x in p["items"]]
    for x in p.get("prints", []):
        n = x.get("person")
        if n:
            d = n.get("detail")
            out.append(n["name"].upper() + (" · " + (" · ".join(d) if isinstance(d, list) else d) if d else ""))
    for c in p.get("callouts", []):
        out.append(c["t"])
    for k in ("label", "tag"):
        if p.get(k):
            out.append(p[k])
    for x in p.get("pages", []):
        if isinstance(x, dict) and x.get("tag"):
            out.append(x["tag"])
    return " / ".join(o for o in out if o)


def main():
    film = sys.argv[1].rstrip("/")
    blocks = narration(film)
    meta = {}
    title = open(os.path.join(film, "BRIEF.md"), encoding="utf-8").readline().lstrip("# ").split(":")[0].strip()
    out = [f"# {title}: script", "",
           "Generated by `tools/shots_to_script.py` from `shots/*.json` and `NARRATION.md`. Edit those, then re-run.",
           "Times are film times. A cue like `01.3@A transcript` means the shot starts as that phrase is spoken;",
           "the time beside it comes from the chapter's last build (`chapters/NN-name/timing.json`).", "",
           "Picture tags: `ARCHIVE` real record · `MAP` · `DIAGRAM` · `TITLE` · `TEXT` · `ILLUS` illustration "
           "(labelled on screen while visible). Source IDs refer to `SOURCES.md` and `RIGHTS.md`.", ""]
    total_words = 0
    for f in sorted(os.listdir(os.path.join(film, "shots"))):
        spec = json.load(open(os.path.join(film, "shots", f), encoding="utf-8"))
        t0 = tc(spec["start"])
        timing = os.path.join(film, "chapters", spec["chapter"], "timing.json")
        built = {}
        if os.path.exists(timing):
            built = {x["id"]: x["start"] for x in json.load(open(timing))["shots"]}
        out += ["---", "", f"## {spec['title']} ({spec['start']}–{spec['end']})", ""]
        if spec.get("pending"):
            out += [f"> {spec['pending']}", ""]
        out += ["### Narration", ""]
        for bid in spec["blocks"]:
            b = blocks[bid]
            total_words += len(b["text"].split())
            out += [f"**{bid}** · {mmss(b['slot'][0])}–{mmss(b['slot'][1])}  ", b["text"], ""]
        out += ["### Shots", "", "| Shot | Starts | Picture | On screen | Sources |", "|---|---|---|---|---|"]
        for s in spec["shots"]:
            when = s["at"] if "@" in s["at"] else f"{s['at']}"
            if s["id"] in built:
                when += f" ({mmss(t0 + built[s['id']])})"
            flag = " **pending**" if s.get("pending") else ""
            cell = lambda v: str(v).replace("|", "\\|")  # noqa: E731
            out.append(f"| {s['id']} | {cell(when)} | `{TAG.get(s['tpl'], 'TEXT')}` {cell(picture(s))}{flag} | "
                       f"{cell(on_screen(s))} | {', '.join(s.get('src', []))} |")
        out.append("")
    out.insert(6, f"Narration: {total_words} words in {len(blocks)} blocks.")
    out.insert(7, "")
    open(os.path.join(film, "SCRIPT.md"), "w", encoding="utf-8").write("\n".join(out))
    print(f"wrote {film}/SCRIPT.md")


if __name__ == "__main__":
    main()
