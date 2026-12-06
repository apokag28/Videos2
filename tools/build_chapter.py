#!/usr/bin/env python3
"""Build one chapter of a film as a HyperFrames project, from its shot list and the recorded narration.

  tools/build_chapter.py films/<slug> 01 [--check]

Reads:
  shots/NN-*.json             the chapter's shot list (see films/when-fiction-becomes-reality/shots/)
  NARRATION.md                block texts and slots ("Slot 01:29-02:04")
  audio/narration/picks.json  which take of each block to use ({"default": "a", "00.3": "d-slow"})
  audio/narration/<voice>/    takes (BB.B-x.mp3) with Whisper word timings (BB.B-x.whisper.json)
  build/templates.py          the film's shot templates: one function per "tpl" name
  build/places.json           map places with coordinates and their source

Writes chapters/NN-name/: index.html (one scene host per shot, the narration, the film-wide overlay),
compositions/<shot>.html and assets/ (generated: court pages, maps, paced narration; git-ignored).

Timing: a shot's "at" is either a film timecode ("02:36") or a narration cue ("01.3@A transcript"): the
shot starts PREROLL seconds before that word is spoken in the chosen take, plus any offset in seconds at the
end of the cue ("01.1@investigation+0.9"). Each shot runs until the next
one starts. An "at" inside a shot's parameters (a beat, e.g. a timeline event) may also be a cue: the template
gets it as seconds from the scene's start, landing on the word itself. Narration starts LEAD seconds into its
slot. The script asks for 125-135 wpm and the voice reads faster, so pace() lengthens the pauses (never the
words) toward TAIL seconds before the slot's end. Re-run after any change
of take, text or shot list: every time is recomputed.
"""

import argparse
import difflib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docpage  # noqa: E402
import usmap  # noqa: E402

LEAD, PREROLL, XFADE, RATE = 0.4, 0.4, 0.5, 48000
MIN_GAP, MAX_GAP, MAX_CLAUSE, TAIL = 0.65, 1.15, 0.45, 2.5  # pauses (s); TAIL: silence kept at the end of a slot
HF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "skills", "hyperframes", "scripts", "plugin-cli.mjs")


def tc(s):
    m, sec = s.split(":")
    return int(m) * 60 + float(sec)


def norm_words(text):
    text = text.replace("\u2019", "'").replace("-", " ")
    return [w for w in (re.sub(r"[^a-z0-9']", "", t.lower()) for t in text.split()) if w]


def narration(film):
    src = open(os.path.join(film, "NARRATION.md"), encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"^### (\d\d\.\d)[^\n]*\nSlot (\d\d:\d\d)\u2013(\d\d:\d\d)[^\n]*\n\n(.+?)(?=\n\n###|\n\n## |\Z)", src, re.M | re.S):
        out[m.group(1)] = {"slot": (tc(m.group(2)), tc(m.group(3))), "text": m.group(4).strip()}
    return out


class Film:
    def __init__(self, film):
        self.dir = film
        self.blocks = narration(film)
        self.manifest = {e["id"]: e for e in json.load(open(os.path.join(film, "assets.json")))}
        picks = os.path.join(film, "audio", "narration", "picks.json")
        self.picks = json.load(open(picks)) if os.path.exists(picks) else {"default": "a"}
        self.voice_dir = os.path.join(film, "audio", "narration", self.picks.get("voice", "ryan"))
        places = os.path.join(film, "build", "places.json")
        self.places = json.load(open(places)) if os.path.exists(places) else {}
        self.sources = open(os.path.join(film, "SOURCES.md"), encoding="utf-8").read()
        self.sources += open(os.path.join(film, "RIGHTS.md"), encoding="utf-8").read()

    def asset(self, aid):
        """Path of a downloaded asset, or None while it is missing."""
        e = self.manifest.get(aid)
        if not e:
            return None
        p = os.path.join(self.dir, e["dest"])
        return p if os.path.exists(p) else None

    def license(self, aid):
        p = self.asset(aid)
        lp = p + ".license.json" if p else None
        return json.load(open(lp)) if lp and os.path.exists(lp) else {}

    def take(self, bid):
        pick = self.picks.get(bid, self.picks.get("default", "a"))
        mp3 = os.path.join(self.voice_dir, f"{bid}-{pick}.mp3")
        wj = mp3[:-4] + ".whisper.json"
        return (mp3, wj) if os.path.exists(mp3) and os.path.exists(wj) else (None, None)


def _fill(gaps, cap, need):
    """Water-fill: raise the shortest gaps toward cap until `need` seconds are added. Returns additions."""
    if need <= 0 or not gaps:
        return [0.0] * len(gaps)
    lo, hi = min(gaps), cap
    if sum(max(0.0, cap - g) for g in gaps) <= need:
        return [max(0.0, cap - g) for g in gaps]
    for _ in range(40):
        mid = (lo + hi) / 2
        if sum(max(0.0, mid - g) for g in gaps) < need:
            lo = mid
        else:
            hi = mid
    return [max(0.0, hi - g) for g in gaps]


def pace(mp3, wj, budget, target, out_wav):
    """Decode a take and let it breathe, then write a 48 kHz mono WAV. Returns (words, duration).

    Sentence gaps shorter than MIN_GAP are always widened (within `budget`). If the read is still shorter than
    `target`, sentence gaps are raised toward MAX_GAP and then clause gaps (after , ; : and dashes) toward
    MAX_CLAUSE, shortest first, so the voice keeps its own rhythm and only the pauses grow."""
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, dtype=np.int16)
    words = [dict(w) for w in json.load(open(wj))["words"]]
    dur = len(a) / RATE
    sent, clause = [], []
    for i in range(len(words) - 1):
        w = words[i]["w"].strip()
        gap = max(0.0, words[i + 1]["s"] - words[i]["e"])
        if re.search(r"[.?!][\"'\u201d]?$", w):
            sent.append((i, gap))
        elif re.search(r"[,;:\u2014\u2013-]$", w):
            clause.append((i, gap))
    add = {}
    base = [max(0.0, MIN_GAP - g) for _, g in sent]
    extra = sum(base)
    if extra and dur + extra > budget:
        base = [b * max(0.0, (budget - dur) / extra) for b in base]
    for (i, _), b in zip(sent, base):
        add[i] = b
    need = min(target, budget) - dur - sum(base)
    if need > 0:
        more = _fill([g + add[i] for i, g in sent], MAX_GAP, need)
        for (i, _), m in zip(sent, more):
            add[i] += m
        need -= sum(more)
    if need > 0:
        more = _fill([g for _, g in clause], MAX_CLAUSE, need)
        for (i, _), m in zip(clause, more):
            add[i] = add.get(i, 0.0) + m
    cuts = sorted((i, x) for i, x in add.items() if x > 0.005)
    parts, prev = [], 0
    for i, x in cuts:
        t = (words[i]["e"] + words[i + 1]["s"]) / 2
        s = int(t * RATE)
        parts += [a[prev:s], np.zeros(int(x * RATE), dtype=np.int16)]
        prev = s
    parts.append(a[prev:])
    out = np.concatenate(parts)
    acc, k = 0.0, 0
    for i, w in enumerate(words):
        w["s"] += acc
        w["e"] += acc
        if k < len(cuts) and cuts[k][0] == i:
            acc += cuts[k][1]
            k += 1
    with wave.open(out_wav, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(out.tobytes())
    return words, len(out) / RATE


class Ctx:
    """What a template can ask for. Paths it returns are relative to the chapter (assets/...)."""

    def __init__(self, film, chdir):
        self.film, self.chdir = film, chdir
        self.notes = []

    def copy(self, src, rel):
        dst = os.path.join(self.chdir, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            shutil.copy2(src, dst)
        return rel

    def asset(self, aid):
        p = self.film.asset(aid)
        if not p:
            self.notes.append(f"missing asset {aid}: placeholder shown")
            return None
        return self.copy(p, f"assets/media/{os.path.basename(p)}")

    def license(self, aid):
        return self.film.license(aid)

    def page(self, aid, page, phrases=(), view_px=3800):
        """A court page as PNG (rendered sharp enough for view_px CSS pixels across) with phrase boxes."""
        pdf = self.film.asset(aid)
        if not pdf or not pdf.endswith(".pdf"):
            self.notes.append(f"missing document {aid}: placeholder shown")
            return None
        pw, ph, words = docpage.words_on_page(pdf, page)
        rects = {}
        for ph_ in phrases:
            r = docpage.find(words, ph_, pw, ph)
            if r is None:
                sys.exit(f"{aid} p. {page}: phrase not found: {ph_!r}")
            rects[ph_] = r
        dpi = max(150, min(450, int(view_px / (pw / 72)) + 1))
        rel = f"assets/pages/{aid}-p{page}-{dpi}.png"
        dst = os.path.join(self.chdir, rel)
        if not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-singlefile", "-f", str(page), "-l", str(page), pdf, dst[:-4]], check=True)
        return {"png": rel, "aspect": pw / ph, "rects": rects}

    def map(self, place, state):
        p = self.film.places.get(place)
        if not p:
            sys.exit(f"place {place!r} is not in build/places.json")
        m = usmap.build(self.film.dir, state)
        m["point"] = usmap.project(p["lon"], p["lat"])
        m["coords"] = f'{abs(p["lat"]):.2f}\u00b0 {"N" if p["lat"] >= 0 else "S"}, {abs(p["lon"]):.2f}\u00b0 {"W" if p["lon"] < 0 else "E"}'
        return m


def resolve_beats(p, cue, start):
    """Beats inside a shot: any "at" key in its parameters holding a narration cue ("01.1@Ten years later")
    becomes seconds from the start of the shot's scene, so a template can land a reveal on a word."""
    if isinstance(p, dict):
        return {k: (round(cue(v) + PREROLL - start, 3) if k == "at" and isinstance(v, str) and "@" in v
                    else resolve_beats(v, cue, start)) for k, v in p.items()}
    if isinstance(p, list):
        return [resolve_beats(v, cue, start) for v in p]
    return p


def load_templates(film):
    spec = importlib.util.spec_from_file_location("templates", os.path.join(film, "build", "templates.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("chapter", help="chapter number, e.g. 01")
    ap.add_argument("--check", action="store_true", help="run hyperframes check afterwards")
    args = ap.parse_args()
    film = Film(args.film.rstrip("/"))
    shot_files = [f for f in os.listdir(os.path.join(film.dir, "shots")) if f.startswith(args.chapter + "-")]
    if len(shot_files) != 1:
        sys.exit(f"need exactly one shots/{args.chapter}-*.json")
    spec = json.load(open(os.path.join(film.dir, "shots", shot_files[0]), encoding="utf-8"))
    name = spec["chapter"]
    chdir = os.path.join(film.dir, "chapters", name)
    os.makedirs(os.path.join(chdir, "compositions"), exist_ok=True)
    t0, t1 = tc(spec["start"]), tc(spec["end"])
    length = round(t1 - t0, 3)
    T = load_templates(film.dir)
    ctx = Ctx(film, chdir)
    report = []

    # Narration: pace each recorded block and place it in its slot.
    vo = {}
    for bid in spec["blocks"]:
        b = film.blocks[bid]
        start = b["slot"][0] - t0 + LEAD
        mp3, wj = film.take(bid)
        if not mp3:
            vo[bid] = {"start": start, "words": None, "text": b["text"]}
            report.append(f"{bid}: no take yet; cues estimated at 0.42 s a word")
            continue
        os.makedirs(os.path.join(chdir, "assets", "vo"), exist_ok=True)
        rel = f"assets/vo/{bid}.wav"
        budget = b["slot"][1] - b["slot"][0] - LEAD - 0.8
        target = b["slot"][1] - b["slot"][0] - LEAD - TAIL
        words, dur = pace(mp3, wj, budget, target, os.path.join(chdir, rel))
        vo[bid] = {"start": start, "words": words, "text": b["text"], "src": rel, "dur": dur, "take": os.path.basename(mp3)}
        report.append(f"{bid}: {os.path.basename(mp3)} paced to {dur:.1f} s in a {b['slot'][1] - b['slot'][0]:.0f} s slot")

    def cue(at):
        if "@" not in at:
            return tc(at) - t0
        bid, phrase = at.split("@", 1)
        off = 0.0
        m = re.search(r"([+-]\d+(?:\.\d+)?)$", phrase)
        if m:
            off, phrase = float(m.group(1)), phrase[:m.start()]
        return cue_word(bid, phrase, at) + off

    def cue_word(bid, phrase, at):
        v = vo[bid]
        script = norm_words(v["text"])
        target = norm_words(phrase)
        idx = next((i for i in range(len(script)) if script[i:i + len(target)] == target), None)
        if idx is None:
            sys.exit(f"cue {at!r}: phrase not in block {bid}")
        if not v["words"]:
            return v["start"] + idx * 0.42 - PREROLL
        heard = [norm_words(w["w"])[0] if norm_words(w["w"]) else "" for w in v["words"]]
        sm = difflib.SequenceMatcher(a=script, b=heard, autojunk=False)
        best = None
        for a0, b0, n in sm.get_matching_blocks():
            if n and a0 <= idx < a0 + n:
                best = b0 + (idx - a0)
                break
            if n and a0 > idx and best is None:
                best = b0  # first matched word after the cue
                break
        best = len(heard) - 1 if best is None else best
        return v["start"] + v["words"][best]["s"] - PREROLL

    shots = spec["shots"]
    for s in shots:
        s["_t"] = max(0.0, round(cue(s["at"]), 3))
    shots.sort(key=lambda s: s["_t"])
    for i, s in enumerate(shots):
        s["_end"] = shots[i + 1]["_t"] if i + 1 < len(shots) else length
        if s["_end"] - s["_t"] < 1.5:
            report.append(f"warning: shot {s['id']} lasts only {s['_end'] - s['_t']:.2f} s")
        for sid in s.get("src", []):
            if not re.search(rf"^\| {re.escape(sid)} ", film.sources, re.M) and not film.manifest.get(sid):
                report.append(f"warning: shot {s['id']} cites {sid}, which is not in SOURCES.md, RIGHTS.md or assets.json")

    hosts = []
    for i, s in enumerate(shots):
        hard = s.get("cut") == "hard" or i == 0
        start = s["_t"] if hard else max(0.0, s["_t"] - XFADE)
        dur = round(s["_end"] - start, 3)
        p = resolve_beats(s.get("p", {}), cue, start)
        fn = getattr(T, s["tpl"].replace("-", "_"), None)
        if fn is None:
            sys.exit(f"no template {s['tpl']!r} in build/templates.py")
        html = fn(s["id"], dur, p, ctx, xfade=0 if hard else XFADE)
        open(os.path.join(chdir, "compositions", f"{s['id']}.html"), "w", encoding="utf-8").write(html)
        hosts.append((s["id"], start, dur, 1 + i % 2, i + 1))
    fx = T.fx("fx", length, {}, ctx)
    open(os.path.join(chdir, "compositions", "fx.html"), "w", encoding="utf-8").write(fx)

    host_html = "\n".join(
        f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
        f'data-start="{st}" data-duration="{du}" data-track-index="{lane}" data-track-kind="graphics" '
        f'data-width="1920" data-height="1080" style="z-index:{z}"></div>'
        for sid, st, du, lane, z in hosts)
    host_html += (f'\n      <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" '
                  f'data-duration="{length}" data-track-index="3" data-track-kind="graphics" data-width="1920" '
                  f'data-height="1080" style="z-index:500"></div>')
    audio_html = "\n".join(
        f'      <audio id="vo-{bid.replace(".", "-")}" class="clip" src="{v["src"]}" data-start="{round(v["start"], 3)}" '
        f'data-duration="{round(v["dur"], 3)}" data-track-index="4" data-volume="1"></audio>'
        for bid, v in vo.items() if v.get("src"))
    index = f"""<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #090c0e; }}
    </style>
  </head>
  <body>
    <!-- Generated by tools/build_chapter.py from shots/{shot_files[0]}: edit the shot list and rebuild. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{length}" data-width="1920" data-height="1080" data-fps="24">
{host_html}
{audio_html}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    open(os.path.join(chdir, "index.html"), "w", encoding="utf-8").write(index)
    for f in ("hyperframes.json", "package.json", "meta.json"):
        if not os.path.exists(os.path.join(chdir, f)):
            report.append(f"note: {f} missing; run hyperframes init once for this chapter")
    timing = [{"id": s["id"], "tpl": s["tpl"], "start": s["_t"], "end": s["_end"], "at": s["at"]} for s in shots]
    json.dump({"chapter": name, "length": length, "vo": {k: {kk: vv for kk, vv in v.items() if kk != "words"} for k, v in vo.items()},
               "shots": timing}, open(os.path.join(chdir, "timing.json"), "w"), indent=1)
    print(f"{name}: {len(shots)} shots, {length:.1f} s")
    for s in shots:
        print(f"  {s['_t']:7.2f}-{s['_end']:7.2f}  {s['id']:<14} {s['tpl']:<9} {s['at']}")
    for line in report + ctx.notes:
        print("  " + line)
    if args.check:
        env = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1")
        subprocess.run(["node", os.path.abspath(HF), "check", "--json"], cwd=chdir, env=env)


if __name__ == "__main__":
    main()
