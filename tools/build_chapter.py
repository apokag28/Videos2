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


# ---------------------------------------------------------------- music bed and captions

OPEN_LUFS, UNDER_DB, XF_MUSIC = -25.0, 12.0, 3.0  # music in holds; how far under the voice it sits; crossfade (s)


def _decode(path, start, dur):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", path,
                          "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.float32).reshape(-1, 2).copy()


def _lufs(x):
    """Integrated loudness (BS.1770, gated) measured by ffmpeg's ebur128 filter."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-",
                        "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr.decode())
    return float(m[-1]) if m else -70.0


def _impact(peak_db=-10.0):
    """One low impact for a chapter card: a falling sine with a soft noise thump, about 2 s."""
    n = int(2.2 * RATE)
    t = np.arange(n) / RATE
    f = 30 + 32 * np.exp(-t * 3.0)
    tone = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 2.2)
    noise = np.convolve(np.random.default_rng(3).normal(0, 1, n), np.ones(60) / 60, "same") * np.exp(-t * 14)
    y = tone + 0.25 * noise
    y *= np.minimum(1, t / 0.008)
    y = y / np.max(np.abs(y)) * 10 ** (peak_db / 20)
    return np.stack([y, y], 1).astype(np.float32)


def _hit(peak_db=-16.0):
    """A short, tight hit for a hard cut: a 90 Hz thump and a click of filtered noise, about 0.4 s."""
    n = int(0.45 * RATE)
    t = np.arange(n) / RATE
    f = 70 + 60 * np.exp(-t * 30)
    tone = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 11)
    noise = np.convolve(np.random.default_rng(5).normal(0, 1, n), np.ones(6) / 6, "same") * np.exp(-t * 60)
    y = tone + 0.35 * noise
    y *= np.minimum(1, t / 0.002)
    y = y / np.max(np.abs(y)) * 10 ** (peak_db / 20)
    return np.stack([y, y], 1).astype(np.float32)


def _riser(dur=1.4, peak_db=-20.0):
    """Filtered noise that rises in pitch and level and stops dead: the breath before a hit."""
    n = int(dur * RATE)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(9)
    x = rng.normal(0, 1, n)
    out = np.zeros(n)
    k0, k1 = 80, 4  # moving-average width: wide (dark) to narrow (bright)
    for a in range(0, n, 2400):  # 50 ms blocks, each smoothed less than the one before
        w = int(k0 + (k1 - k0) * a / n)
        b = min(n, a + 2400)
        out[a:b] = np.convolve(x[max(0, a - w):b], np.ones(w) / w, "same")[-(b - a):]
    y = out * (t / dur) ** 2.2
    y = y / np.max(np.abs(y)) * 10 ** (peak_db / 20)
    return np.stack([y, y * .96], 1).astype(np.float32)


def mix_bed(film, spec, cue, vo, length, chdir, out_wav):
    """Music for the chapter as one stereo WAV: each cue plays from its "in" point until the next cue (equal-power
    crossfades), every track is matched to OPEN_LUFS, and under each narration block the bed is measured and
    lowered to UNDER_DB below that block's voice (SPEC: about 12 dB)."""
    n = int(length * RATE)
    bed = np.zeros((n, 2), np.float32)
    cues = sorted(({**c, "_t": max(0.0, cue(c["at"]))} for c in spec.get("music", [])), key=lambda c: c["_t"])
    for i, c in enumerate(cues):
        t0 = c["_t"]
        t1 = min(length, cues[i + 1]["_t"] + XF_MUSIC) if i + 1 < len(cues) else length
        path = film.asset(c["src"])
        if not path:
            print(f"  music {c['src']} missing: skipped")
            continue
        x = _decode(path, c.get("in", 0.0), t1 - t0)
        x *= 10 ** ((OPEN_LUFS + c.get("gain", 0.0) - _lufs(x)) / 20)
        m = len(x)
        ramp_in = int((c.get("fade_in", XF_MUSIC if i else 2.0)) * RATE)
        ramp_out = int((XF_MUSIC if i + 1 < len(cues) else c.get("fade_out", 4.0)) * RATE)
        g = np.ones(m, np.float32)
        if ramp_in:
            g[:min(ramp_in, m)] = np.sin(np.linspace(0, np.pi / 2, min(ramp_in, m)))
        if ramp_out:
            k = min(ramp_out, m)
            g[m - k:] *= np.cos(np.linspace(0, np.pi / 2, k))
        a = int(t0 * RATE)
        bed[a:a + m] += (x * g[:, None])[:n - a]
    # Duck under the narration: a control curve at 100 Hz, 0.8 s down and 2 s back up, then sample-accurate.
    cr = 100
    m = int(length * cr) + 1
    duck = np.zeros(m)  # dB to take off, per control step
    for v in vo.values():
        if not v.get("words"):
            continue
        a = int(max(0.0, v["start"] + v["words"][0]["s"] - 0.6) * cr)
        b = int(min(length, v["start"] + v["words"][-1]["e"] + 1.0) * cr)
        voice = _lufs(np.repeat(_decode(os.path.join(chdir, v["src"]), 0, v["dur"])[:, :1], 2, 1))
        music = _lufs(bed[a * RATE // cr:b * RATE // cr])
        duck[a:b] = float(np.clip(music - (voice - UNDER_DB), 6.0, 30.0)) if music > -60 else 0.0
    env = duck.copy()
    for i in range(1, m):  # release: rises are instant here, falls take ~2 s
        env[i] = max(duck[i], env[i - 1] - 12 / (2.0 * cr))
    for i in range(m - 2, -1, -1):  # attack, run backwards: start dipping 0.8 s before the voice
        env[i] = max(env[i], env[i + 1] - 12 / (0.8 * cr))
    gain = 10 ** (-np.interp(np.arange(n) / RATE, np.arange(m) / cr, env) / 20)
    bed *= gain[:, None].astype(np.float32)
    for sfx in spec.get("sfx", []):  # effects sit on top of the duck
        kind = sfx.get("type")
        if kind == "impact":
            y = _impact(sfx.get("peak_db", -10.0))
        elif kind == "hit":
            y = _hit(sfx.get("peak_db", -16.0))
        elif kind == "riser":  # ends on its "at": the hit it leads into
            y = _riser(sfx.get("dur", 1.4), sfx.get("peak_db", -20.0))
        else:
            continue
        a = int(max(0.0, cue(sfx["at"]) - (len(y) / RATE if kind == "riser" else 0)) * RATE)
        bed[a:a + len(y)] += y[:n - a]
    peak = np.max(np.abs(bed)) if n else 0
    if peak > 0.89:
        bed *= 0.89 / peak
    with wave.open(out_wav, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((np.clip(bed, -1, 1) * 32767).astype(np.int16).tobytes())
    return [(c["src"], round(c["_t"], 2)) for c in cues]


def _srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


ABBREV = {"v.", "vs.", "u.s.", "mr.", "mrs.", "ms.", "dr.", "st.", "no.", "jr.", "sr.", "inc.", "co.", "ct.", "app."}
WEAK_END = {"a", "an", "the", "of", "to", "in", "on", "at", "by", "for", "with", "and", "or", "but", "his", "her",
            "their", "its", "was", "were", "is", "be", "that", "from", "as"}
BREAK_BEFORE = {"and", "but", "or", "because", "that", "which", "who", "when", "while", "where", "after", "before",
                "to", "in", "of", "with", "from", "for", "as", "if", "than", "although", "since", "until"}


def _break_cost(words, j, gaps=None):
    """How bad it is to break between words[j-1] and words[j] (lower is better). A pause the narrator took
    there (gaps[j], seconds) marks a phrase boundary."""
    prev = words[j - 1]
    pause = min(2.0, 12 * max(0.0, gaps[j] - 0.04)) if gaps else 0.0
    if re.search(r"[,;:\u2014\u2013]$", prev):
        return 0.0
    if re.sub(r"\W", "", prev.lower()) in WEAK_END:
        return 9.0
    if words[j].lower() in BREAK_BEFORE:
        return 1.5 - pause / 2
    cap = lambda w: w[:1].isupper() or w[:1].isdigit()  # noqa: E731
    if cap(prev) and cap(words[j]):
        return 8.0 - pause  # inside a name or title ("Idaho Supreme | Court")
    if cap(prev) and j >= 2 and cap(words[j - 2]):
        return 7.0 - pause  # a name and the word it qualifies ("Supreme Court | opinion")
    return 4.0 - pause


def read_floor(nwords):
    """Seconds a caption of nwords needs on screen to be read: 0.5 s plus 0.3 s a word (HyperFrames' check warns
    under three quarters of this)."""
    return 0.5 + 0.3 * nwords


def _short_cost(nwords, avail):
    """Penalty for a piece that would be on screen for avail seconds, under its reading floor."""
    if avail is None:
        return 0.0
    return 25.0 if avail < 0.75 * read_floor(nwords) + 0.03 else 0.0


def _chunks(words, maxlen, target, gaps=None, starts=None, last_end=None):
    """Split words into pieces of at most maxlen characters, as even as possible, at good break points (DP).
    With starts (each word's start time) and last_end (when the last piece may leave the screen), pieces too short
    in time to be read are avoided."""
    n = len(words)
    best = [(0.0, None)] + [(float("inf"), None)] * n
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            ln = len(" ".join(words[i:j]))
            if ln > maxlen and j - i > 1:
                break
            # on screen from the first word to the next piece, less the 0.05 s gap and the 0.1 s fade
            avail = None if starts is None else ((starts[j] if j < n else last_end) - starts[i] - 0.15)
            cost = best[i][0] + ((ln - target) / 12) ** 2 + (_break_cost(words, j, gaps) * 2 if j < n else 0) \
                + _short_cost(j - i, avail)
            if cost < best[j][0]:
                best[j] = (cost, i)
    out, j = [], n
    while j:
        i = best[j][1]
        out.append((i, j))
        j = i
    return out[::-1]


def _two_lines(text, max_chars, gaps=None):
    words = text.split()
    if len(text) <= max_chars or len(words) < 2:
        return [text]

    def cost(j):
        a, b = len(" ".join(words[:j])), len(" ".join(words[j:]))
        return abs(a - b) / 4 + _break_cost(words, j, gaps) + (40 if max(a, b) > max_chars else 0)
    j = min(range(1, len(words)), key=cost)
    return [" ".join(words[:j]), " ".join(words[j:])]


def captions(vo, offset=0.0, max_chars=42, max_dur=6.5):
    """Caption cues from the narration: the script's own words (so names are spelled as in SOURCES.md), timed by
    the take's word timings. One sentence per cue where it fits in two lines of max_chars; longer sentences are
    split into even pieces at clause breaks. Cues stay on screen from their reading floor (at least 1.2 s) to 6.5 s and never overlap."""
    cues = []
    for v in vo.values():
        script = v["text"].split()
        if v.get("words"):
            heard = [norm_words(w["w"])[0] if norm_words(w["w"]) else "" for w in v["words"]]
            snorm = [norm_words(w)[0] if norm_words(w) else "" for w in script]
            sm = difflib.SequenceMatcher(a=snorm, b=heard, autojunk=False)
            times = [None] * len(script)
            for a0, b0, k in sm.get_matching_blocks():
                for j in range(k):
                    w = v["words"][b0 + j]
                    times[a0 + j] = (w["s"], w["e"])
        else:
            times = [(i * 0.42, i * 0.42 + 0.38) for i in range(len(script))]
        known = [i for i, t in enumerate(times) if t]
        for i in range(len(script)):  # words the take changed: interpolate between their neighbours
            if times[i] is None:
                lo = max([k for k in known if k < i], default=None)
                hi = min([k for k in known if k > i], default=None)
                s0 = times[lo][1] if lo is not None else (times[hi][0] if hi is not None else 0)
                s1 = times[hi][0] if hi is not None else s0 + 0.3
                times[i] = (s0, max(s0 + 0.05, s1))
        sentences, cur = [], []
        for i, w in enumerate(script):
            cur.append(i)
            if re.search(r"[.?!][\"'\u201d\u2019)]?$", w) and w.lower() not in ABBREV and not re.match(r"^([A-Z]\.)+$", w):
                sentences.append(cur)
                cur = []
        if cur:
            sentences.append(cur)
        for si, sent in enumerate(sentences):
            ws = [script[i] for i in sent]
            # the sentence's last piece may stay up until just before the next sentence (or 3 s at a block's end)
            leave = times[sentences[si + 1][0]][0] - 0.05 if si + 1 < len(sentences) else times[sent[-1]][1] + 3.0
            text = " ".join(ws)
            dur = times[sent[-1]][1] - times[sent[0]][0]
            k = max(-(-len(text) // (2 * max_chars)), int(dur // max_dur) + 1)
            gaps = [0.0] + [times[sent[q]][0] - times[sent[q - 1]][1] for q in range(1, len(sent))]
            starts = [times[q][0] for q in sent]
            pieces = _chunks(ws, 2 * max_chars, len(text) / k, gaps, starts, max(times[sent[-1]][1] + 0.3, leave)) \
                if k > 1 else [(0, len(ws))]
            for i, j in pieces:
                cues.append([v["start"] + times[sent[i]][0] + offset, v["start"] + times[sent[j - 1]][1] + offset,
                             " ".join(ws[i:j]), gaps[i:j]])
    cues.sort(key=lambda c: c[0])
    for k in range(len(cues)):
        floor = max(1.2, read_floor(len(cues[k][2].split())))
        cues[k][1] = min(max(cues[k][1] + 0.3, cues[k][0] + floor), cues[k][0] + max_dur + 0.5)
        if k + 1 < len(cues):
            cues[k][1] = min(cues[k][1], cues[k + 1][0] - 0.05)
    return [(a, b, _two_lines(t, max_chars, g)) for a, b, t, g in cues]


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for k, (a, b, lines) in enumerate(cues, 1):
            f.write(f"{k}\n{_srt_time(a)} --> {_srt_time(b)}\n" + "\n".join(lines) + "\n\n")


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
    prev_end = None
    for bid in spec["blocks"]:
        b = film.blocks[bid]
        start = b["slot"][0] - t0 + LEAD
        if prev_end is not None and start < prev_end + MIN_GAP:  # the last block ran over its slot: wait for it
            report.append(f"{bid}: starts {prev_end + MIN_GAP - start:.2f} s late, after the block before it")
            start = prev_end + MIN_GAP
        slot_left = b["slot"][1] - t0 - start
        mp3, wj = film.take(bid)
        if not mp3:
            vo[bid] = {"start": start, "words": None, "text": b["text"]}
            report.append(f"{bid}: no take yet; cues estimated at 0.42 s a word")
            continue
        os.makedirs(os.path.join(chdir, "assets", "vo"), exist_ok=True)
        rel = f"assets/vo/{bid}.wav"
        budget = slot_left - 0.8
        target = slot_left - TAIL
        words, dur = pace(mp3, wj, budget, target, os.path.join(chdir, rel))
        vo[bid] = {"start": start, "words": words, "text": b["text"], "src": rel, "dur": dur, "take": os.path.basename(mp3)}
        prev_end = start + dur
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
    caps = captions(vo)
    write_srt(caps, os.path.join(chdir, "captions.srt"))
    capj = [{"start": round(a, 3), "end": round(b, 3), "lines": ln} for a, b, ln in caps]
    json.dump(capj, open(os.path.join(chdir, "captions.json"), "w"), indent=1, ensure_ascii=False)
    report.append(f"captions: {len(caps)} cues -> captions.srt")
    burn = getattr(T, "BURN_CAPTIONS", False) and hasattr(T, "subs")
    if burn:
        open(os.path.join(chdir, "compositions", "subs.html"), "w", encoding="utf-8").write(T.subs("subs", length, {"cues": capj}, ctx))
        report.append("captions burned in (templates.BURN_CAPTIONS)")

    host_html = "\n".join(
        f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
        f'data-start="{st}" data-duration="{du}" data-track-index="{lane}" data-track-kind="graphics" '
        f'data-width="1920" data-height="1080" style="z-index:{z}"></div>'
        for sid, st, du, lane, z in hosts)
    host_html += (f'\n      <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" '
                  f'data-duration="{length}" data-track-index="3" data-track-kind="graphics" data-width="1920" '
                  f'data-height="1080" style="z-index:500"></div>')
    if burn:
        host_html += (f'\n      <div id="subs" data-composition-id="subs" data-composition-src="compositions/subs.html" data-start="0" '
                      f'data-duration="{length}" data-track-index="6" data-track-kind="graphics" data-width="1920" '
                      f'data-height="1080" style="z-index:600"></div>')
    bed_info = None
    if spec.get("music") or spec.get("sfx"):
        os.makedirs(os.path.join(chdir, "assets", "music"), exist_ok=True)
        bed_info = mix_bed(film, spec, cue, vo, length, chdir, os.path.join(chdir, "assets", "music", "bed.wav"))
        report.append("music: " + ", ".join(f"{m} at {t:.1f} s" for m, t in bed_info))
    audio_html = "\n".join(
        f'      <audio id="vo-{bid.replace(".", "-")}" class="clip" src="{v["src"]}" data-start="{round(v["start"], 3)}" '
        f'data-duration="{round(v["dur"], 3)}" data-track-index="4" data-volume="1"></audio>'
        for bid, v in vo.items() if v.get("src"))
    if bed_info is not None:
        audio_html += (f'\n      <audio id="music-bed" class="clip" src="assets/music/bed.wav" data-start="0" '
                       f'data-duration="{length}" data-track-index="5" data-volume="1"></audio>')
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
