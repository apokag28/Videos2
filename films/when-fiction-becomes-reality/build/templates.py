"""Shot templates for When Fiction Becomes Reality, in the film's look: A · Evidence Room (SPEC.md).

Each function returns a HyperFrames scene file (everything inside <template>) for one shot:
    fn(sid, dur, p, ctx, xfade) -> str
sid is the shot id (also the scene's composition id), dur its length in seconds, p its parameters from
the shot list, ctx the build context (tools/build_chapter.py: Ctx) and xfade the dissolve-in length.

The look: dark rooms and warm practical light; paper you could touch; condensed titles (Oswald), mono labels
(IBM Plex Mono), Inter for subtitles and body text; amber for what the narration points at. Labels sit
top left (kind · title · detail) because burned-in subtitles own the bottom of the frame.
Values follow SPEC.md; change both together. Style frames: look/styleframes/A*.jpg.
"""

import glob
import html
import json
import os

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

OBS, CHAR, PAPER, RED, AMBER = "#08090a", "#161718", "#ece6da", "#b0463a", "#e2a948"
P2, P3 = "rgba(236,230,218,.64)", "rgba(236,230,218,.2)"
INK = "#0b0a09"
ROMAN = {"01": "I", "02": "II", "03": "III", "04": "IV", "05": "V"}
BURN_CAPTIONS = True  # the person chose burned-in subtitles on the 16:9 master (an .srt is written as well)
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")

BASE_CSS = f"""
@font-face {{ font-family: 'Oswald'; font-weight: 300 700; src: url('assets/fonts/Oswald-300-700.woff2') format('woff2'); }}
@font-face {{ font-family: 'IBM Plex Mono'; font-weight: 400; src: url('assets/fonts/IBMPlexMono-400.woff2') format('woff2'); }}
@font-face {{ font-family: 'IBM Plex Mono'; font-weight: 500; src: url('assets/fonts/IBMPlexMono-500.woff2') format('woff2'); }}
@font-face {{ font-family: 'Inter'; font-weight: 400 700; src: url('assets/fonts/Inter-400-700.woff2') format('woff2'); }}
#root {{ position: absolute; inset: 0; overflow: hidden; }}
.w {{ position: absolute; inset: 0; background: radial-gradient(ellipse 70% 70% at 40% 45%, #1a1714 0%, #0e0e0e 55%, {OBS} 100%); overflow: hidden; }}
.abs {{ position: absolute; }}
.lbl {{ position: absolute; left: 96px; top: 64px; white-space: nowrap; text-shadow: 0 1px 4px rgba(0,0,0,.55); }}
.lbl .k {{ font: 500 28px 'IBM Plex Mono', monospace; letter-spacing: .26em; color: {AMBER}; text-transform: uppercase; }}
.lbl .t {{ font: 500 42px/1.1 'Oswald', sans-serif; letter-spacing: .06em; color: {PAPER}; text-transform: uppercase; margin-top: 10px; }}
.lbl .d {{ font: 400 28px 'IBM Plex Mono', monospace; letter-spacing: .12em; color: {P2}; text-transform: uppercase; margin-top: 10px; }}
.lbl.big .t {{ font-size: 84px; font-weight: 600; letter-spacing: .02em; line-height: 1; margin-top: 14px; }}
.top {{ position: absolute; left: 0; right: 0; top: 0; height: 340px; background: linear-gradient(180deg, rgba(0,0,0,.62), rgba(0,0,0,0)); }}
.top.photo {{ height: 420px; background: linear-gradient(180deg, rgba(8,9,10,.86) 0, rgba(8,9,10,.6) 210px, rgba(8,9,10,0) 100%); }}
.top.deep {{ height: 430px; background: linear-gradient(180deg, rgba(8,9,10,.94) 0, rgba(8,9,10,.78) 190px, rgba(8,9,10,0) 100%); }}
.band {{ position: absolute; left: 0; right: 0; bottom: 0; height: 300px; background: linear-gradient(180deg, rgba(0,0,0,0), rgba(0,0,0,.6) 75%); }}
.cred {{ position: absolute; right: 96px; bottom: 26px; font: 400 18px 'IBM Plex Mono', monospace; letter-spacing: .12em;
        color: rgba(236,230,218,.5); text-align: right; white-space: nowrap; text-transform: uppercase; }}
.mono {{ font-family: 'IBM Plex Mono', monospace; text-transform: uppercase; letter-spacing: .1em; }}
.cond {{ font-family: 'Oswald', sans-serif; text-transform: uppercase; }}
.sans {{ font-family: 'Inter', sans-serif; }}
"""


def esc(s):
    return html.escape(str(s), quote=True)


def scene(sid, dur, css, body, js, xfade=0.5, bg=True, band=True):
    fade = (f"tl.fromTo('#{sid}-w', {{opacity: 0}}, {{opacity: 1, duration: {xfade}, ease: 'none'}}, 0);"
            if xfade else "")
    wcls = "w" if bg else "w nobg"
    return f"""<template>
  <style>
{BASE_CSS}
.nobg {{ background: none; }}
{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div id="{sid}-w" class="{wcls}" data-layout-allow-overflow>
{body}
      {'<div class="band"></div>' if band else ''}
    </div>
  </div>
  <script>
    (() => {{
      const tl = gsap.timeline({{ paused: true }});
      const D = {round(dur, 3)};
      {fade}
{js}
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""


def fade_in(sel, at, d=0.9, rise=24):
    return (f"tl.fromTo('{sel}', {{opacity: 0, y: {rise}}}, {{opacity: 1, y: 0, duration: {d}, ease: 'power3.out'}}, {round(at, 3)});")


def split_label(text, kick=None):
    """'KIND · TITLE · DETAIL' (or 'KIND — TITLE') -> (kind, title, detail)."""
    parts = [s.strip() for s in str(text or "").split(" · ") if s.strip()]
    if not parts and kick is None:
        return "", "", ""
    if kick is not None:
        return kick, parts[0] if parts else "", " · ".join(parts[1:])
    if len(parts) == 1 and " — " in parts[0]:
        a, b = parts[0].split(" — ", 1)
        return a, b, ""
    if len(parts) == 1:
        return "", parts[0], ""
    return parts[0], parts[1] if len(parts) > 1 else "", " · ".join(parts[2:])


def label(sid, text, kick=None, big=False):
    k, t, d = split_label(text, kick)
    if not (k or t or d):
        return ""
    return (f'<div id="{sid}-lbl" class="lbl{" big" if big else ""}">'
            + (f'<div class="k">{esc(k)}</div>' if k else "")
            + (f'<div class="t">{esc(t)}</div>' if t else "")
            + (f'<div class="d">{esc(d)}</div>' if d else "") + "</div>")


def label_js(sid, at=.4):
    return (f"tl.fromTo('#{sid}-lbl > div', {{opacity: 0, x: -16}}, {{opacity: 1, x: 0, duration: .7, ease: 'power3.out', "
            f"stagger: .15}}, {at});")


def placeholder(sid, dur, what, lbl, xfade):
    body = f"""
      <div id="{sid}-ph" class="abs mono" style="left:192px;top:470px;width:1536px;text-align:center;font-size:28px;color:{P2}">
        PENDING ASSET<br><span style="font-size:28px;color:{P2}">{esc(what)}</span></div>
      {label(sid, lbl)}"""
    js = (fade_in(f"#{sid}-ph", 0.2, 0.6, 0) + f"\n      tl.fromTo('#{sid}-ph', {{scale: 1}}, {{scale: 1.04, duration: D, ease: 'sine.inOut'}}, 0);"
          + ("\n      " + label_js(sid) if lbl else ""))
    return scene(sid, dur, "", body, js, xfade)


def light_beam(sid, x=38, angle=112, alpha=.07):
    return (f'<div id="{sid}-beam" class="abs" style="inset:-200px;background:linear-gradient({angle}deg, transparent {x}%, '
            f'rgba(255,226,180,{alpha}) {x + 9}%, transparent {x + 20}%)"></div>')


# ---------------------------------------------------------------- media treatment (baked, never CSS filters)

def graded(ctx, rel, look="A", crop=None):
    """The look's grade for a photograph, written once next to the copy. crop, if given, is [x0, y0, x1, y1]
    in fractions of the original, applied first.
      A  places, documents, defendants, investigation: lower saturation, a touch more contrast, cool shadows
         and warm highlights, about 18% darker so labels and subtitles hold.
      C  fiction (posters, key art, game art): the darker cinematic grade: deeper, teal shadows, warm
         highlights, about 26% darker.
      N  victims' photographs: natural, untouched colour (crop only)."""
    src = os.path.join(ctx.chdir, rel)
    tag = "-c" + "_".join(f"{int(round(v * 1000))}" for v in crop) if crop else ""
    out_rel = f"assets/media/graded/{os.path.splitext(os.path.basename(rel))[0]}-{look}{tag}.jpg"
    out = os.path.join(ctx.chdir, out_rel)
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
        return out_rel
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im = Image.open(src).convert("RGB")
    if crop:
        W0, H0 = im.size
        im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
    im.thumbnail((3000, 3000))
    if look == "N":
        im.save(out, quality=95)
        return out_rel
    if look == "C":
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(.74)).enhance(1.2)
    else:
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(.55)).enhance(1.16)
    a = np.asarray(im).astype(np.float32)
    lum = a.mean(axis=2, keepdims=True) / 255
    if look == "C":
        a[..., 0:1] += 16 * np.clip(lum - .5, 0, 1)      # warm highlights
        a[..., 1:2] += 5 * np.clip(lum - .5, 0, 1)
        a[..., 1:2] += 7 * np.clip(.42 - lum, 0, 1)      # teal shadows
        a[..., 2:3] += 18 * np.clip(.42 - lum, 0, 1)
        a[..., 2:3] -= 10 * np.clip(lum - .5, 0, 1)
        a *= .74
    else:
        a[..., 0:1] += 10 * np.clip(lum - .55, 0, 1)    # warm highlights
        a[..., 2:3] += 14 * np.clip(.4 - lum, 0, 1)      # cool shadows
        a[..., 2:3] -= 8 * np.clip(lum - .55, 0, 1)
        a *= .82
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out, quality=92)
    return out_rel


def backdrop(ctx, rel, look="A", crop=None):
    """The same photograph enlarged to fill the frame and deeply blurred: the room behind a print. Natural
    colour for victims' photographs (only dimmed), the look's grade otherwise."""
    src = os.path.join(ctx.chdir, rel)
    tag = "-c" + "_".join(f"{int(round(v * 1000))}" for v in crop) if crop else ""
    out_rel = f"assets/media/graded/{os.path.splitext(os.path.basename(rel))[0]}-bd{look}{tag}.jpg"
    out = os.path.join(ctx.chdir, out_rel)
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
        return out_rel
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im = Image.open(src).convert("RGB")
    if crop:
        W0, H0 = im.size
        im = im.crop((int(crop[0] * W0), int(crop[1] * H0), int(crop[2] * W0), int(crop[3] * H0)))
    w, h = im.size
    k = max(640 / w, 360 / h)
    im = im.resize((max(640, round(w * k)), max(360, round(h * k))), Image.LANCZOS)
    x0, y0 = (im.size[0] - 640) // 2, (im.size[1] - 360) // 2
    im = im.crop((x0, y0, x0 + 640, y0 + 360)).filter(ImageFilter.GaussianBlur(16))
    sat, bright = {"N": (.95, .58), "C": (.7, .36), "A": (.45, .42)}[look if look in ("N", "C") else "A"]
    im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(sat)).enhance(bright)
    im.save(out, quality=88)
    return out_rel


def smeared(ctx, info, rects):
    """A court page where only `rects` (page fractions) can be read. Every other line is smeared sideways
    to a grey bar: the page still reads as text, and no word survives (SPEC: isolate mode; standards:
    unneeded violent detail never legible, from the first frame)."""
    src = os.path.join(ctx.chdir, info["png"])
    key = sum(int(v * 1e4) * (i + 1) for i, r in enumerate(rects) for v in r) % 10 ** 8
    out_rel = info["png"][:-4] + f"-iso{key}.png"
    out = os.path.join(ctx.chdir, out_rel)
    if os.path.exists(out):
        return out_rel
    pg = Image.open(src).convert("RGB")
    W, H = pg.size
    bars = pg.resize((max(8, W // 64), max(8, H // 2)), Image.BOX).resize((W, H), Image.BICUBIC)
    for x, y, w, h in rects:
        box = (int((x - .003) * W), int((y - .0025) * H), int((x + w + .003) * W), int((y + h + .0015) * H))
        bars.paste(pg.crop(box), box[:2])
    bars.save(out, optimize=True)
    return out_rel


# ---------------------------------------------------------------- film-wide overlays

def fx(sid, dur, p, ctx, xfade=0):
    for f in glob.glob(os.path.join(FONT_DIR, "*.woff2")):
        ctx.copy(f, f"assets/fonts/{os.path.basename(f)}")
    rel = "assets/fx/grain.png"
    path = os.path.join(ctx.chdir, rel)
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        rng = np.random.default_rng(7)
        n = np.clip(128 + rng.normal(0, 52, (256, 256)), 0, 255).astype("uint8")
        Image.fromarray(n, "L").save(path)
    steps = max(1, int(dur * 12))
    css = f"""
#{sid}-v {{ position: absolute; inset: 0; background: radial-gradient(ellipse 78% 72% at 50% 48%, rgba(0,0,0,0) 50%, rgba(0,0,0,.5) 100%); }}
#{sid}-g {{ position: absolute; inset: 0; background-image: url({rel}); background-size: 256px 256px; opacity: .10; mix-blend-mode: overlay; }}
"""
    body = f'      <div id="{sid}-v"></div>\n      <div id="{sid}-g"></div>'
    js = (f"tl.fromTo('#{sid}-g', {{backgroundPosition: '0px 0px'}}, {{backgroundPosition: '{-steps * 97}px {-steps * 61}px', "
          f"duration: D, ease: 'steps({steps})'}}, 0);")
    return scene(sid, dur, css, body, js, 0, bg=False, band=False)


def subs(sid, dur, p, ctx, xfade=0):
    """Burned-in subtitles from the chapter's captions (the script's words, timed to the take)."""
    cues = p.get("cues", [])
    css = f""".{sid}-c {{ position: absolute; left: 140px; right: 140px; bottom: 60px; text-align: center; opacity: 0;
  font: 600 44px/1.42 'Inter', sans-serif; color: #fff; }}
.{sid}-l {{ background: rgba(8,9,10,.72); padding: .1em .42em; border-radius: 4px; -webkit-box-decoration-break: clone;
  box-decoration-break: clone; text-shadow: 0 1px 2px rgba(0,0,0,.6); }}"""
    body = "\n".join(f'      <div id="{sid}-c{k}" class="{sid}-c">' + "<br>".join(f'<span class="{sid}-l">{esc(x)}</span>' for x in c["lines"]) + "</div>"
                     for k, c in enumerate(cues))
    js = []
    for k, c in enumerate(cues):
        a, b = c["start"], c["end"]
        js.append(f"tl.fromTo('#{sid}-c{k}', {{opacity: 0}}, {{opacity: 1, duration: .1, ease: 'none'}}, {a:.3f});")
        js.append(f"tl.fromTo('#{sid}-c{k}', {{opacity: 1}}, {{opacity: 0, duration: .1, ease: 'none', immediateRender: false}}, {max(a + .2, b - .1):.3f});")
    return scene(sid, dur, css, body, "\n".join("      " + j for j in js), 0, bg=False, band=False)


# ---------------------------------------------------------------- chapter card

def card(sid, dur, p, ctx, xfade=0.5):
    title = p["title"].upper()
    size = int(min(300, 1560 / (0.52 * max(4, len(title)))))
    css = f"""
#{sid}-w {{ background: radial-gradient(ellipse 60% 70% at 28% 44%, #2b2621 0%, #141516 52%, {OBS} 100%); }}
#{sid}-num {{ position: absolute; right: 60px; top: 40px; font: 700 1000px/.82 'Oswald', sans-serif; color: transparent;
  -webkit-text-stroke: 2px rgba(236,230,218,.08); opacity: 0; }}
#{sid}-txt {{ position: absolute; left: 150px; top: 0; height: 1080px; display: flex; flex-direction: column; justify-content: center;
  transform-origin: 0 50%; }}
#{sid}-chap {{ display: flex; align-items: center; gap: 26px; font: 500 28px 'IBM Plex Mono', monospace; letter-spacing: .3em; color: {AMBER}; }}
#{sid}-rule {{ width: 90px; height: 3px; background: {RED}; transform-origin: 0 50%; }}
#{sid}-title {{ font: 700 {size}px/.92 'Oswald', sans-serif; letter-spacing: .005em; color: #efe8dc; margin-top: 22px;
  white-space: nowrap; clip-path: inset(0 100% 0 0); }}
#{sid}-sub {{ font: 500 58px 'Oswald', sans-serif; letter-spacing: .14em; color: {PAPER}; text-transform: uppercase; margin-top: 18px; }}
#{sid}-place {{ font: 400 28px 'IBM Plex Mono', monospace; letter-spacing: .2em; color: #948c80; margin-top: 44px; }}"""
    body = f"""
      {light_beam(sid)}
      <div id="{sid}-num">{esc(p['num'])}</div>
      <div id="{sid}-txt">
        <div id="{sid}-chap"><div id="{sid}-rule"></div>{esc(p['chapter'])}</div>
        <div id="{sid}-title">{esc(title)}</div>
        <div id="{sid}-sub">{esc(p['sub'])}</div>
        <div id="{sid}-place">{esc(p['place'].replace(' / ', ' · '))}</div>
      </div>"""
    js = f"""
      tl.fromTo('#{sid}-beam', {{x: -260, opacity: 0}}, {{x: 140, opacity: 1, duration: D, ease: 'sine.inOut'}}, 0);
      tl.fromTo('#{sid}-num', {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 2.2, ease: 'sine.out'}}, .8);
      tl.fromTo('#{sid}-rule', {{scaleX: 0}}, {{scaleX: 1, duration: .8, ease: 'power3.out'}}, 1.6);
      tl.fromTo('#{sid}-chap', {{opacity: 0}}, {{opacity: 1, duration: .8, ease: 'sine.out'}}, 1.6);
      tl.fromTo('#{sid}-title', {{clipPath: 'inset(0 100% 0 0)'}}, {{clipPath: 'inset(0 0% 0 0)', duration: 1.3, ease: 'power3.inOut'}}, 2.3);
      {fade_in(f'#{sid}-sub', 3.4, .9, 16)}
      {fade_in(f'#{sid}-place', 3.8, .9, 16)}
      tl.fromTo('#{sid}-txt', {{scale: 1}}, {{scale: 1.035, duration: D, ease: 'sine.inOut'}}, 0);
      tl.to('#{sid}-w', {{opacity: 0, duration: 1.2, ease: 'power2.in'}}, Math.max(6.5, D - 1.3));"""
    return scene(sid, dur, css, body, js, xfade=1.2 if xfade else 0, band=False)


# ---------------------------------------------------------------- court pages

FOCUS_Y = 520     # where a lit passage sits on screen: between the label and the subtitles
MAX_LIT_H = 500   # tallest lit area held in one framing (px); lights further apart get a pan between them
PAN = 1.4         # seconds for the camera to travel between two lit passages
TILT = "perspective(2600px) rotateX(7deg) rotateZ(-1.6deg)"  # the page lies on a desk, not flat to the lens


def _union(rects):
    return (min(r[0] for r in rects), min(r[1] for r in rects),
            max(r[0] + r[2] for r in rects), max(r[1] + r[3] for r in rects))


def _framing(rects, aspect):
    """Page width (px) and focal point (page fractions) that frame these rects."""
    x0, y0, x1, y1 = _union(rects)
    pw = 1920 / min(0.92, max(0.5, (x1 - x0) * 1.45))
    pw = max(1400, min(2700, pw))
    if (y1 - y0) * pw / aspect > MAX_LIT_H:
        pw = max(1400, MAX_LIT_H * aspect / (y1 - y0))
    return pw, (x0 + x1) / 2, (y0 + y1) / 2


def doc(sid, dur, p, ctx, xfade=0.5):
    """A court page on a desk under a lamp. Lights are phrases on the page ("light": ["...", {"t": "...", "at": <cue>}]),
    marked with a highlighter as the narration reaches them.
    isolate: only the lights can be read, from the first frame (pages with violent detail: see smeared());
    highlight: the rest of the page sits in shadow; reading: a light shadow; sweep: the lamp moves across the page."""
    mode, page, tag = p.get("mode", "highlight"), p.get("page", 1), p.get("tag", "")
    lights = [x if isinstance(x, dict) else {"t": x} for x in p.get("light", [])]
    probe = ctx.page(p["src"], page, [x["t"] for x in lights], view_px=1600)
    if not probe:
        return placeholder(sid, dur, f"{p['src']} p. {page}: court opinion not yet obtained", tag, xfade)
    aspect, R = probe["aspect"], probe["rects"]
    allr = [r for x in lights for r in R[x["t"]]]
    if mode in ("sweep", "reading") or not allr:
        groups = [(1500, .5, .3 if mode == "reading" else .42, list(range(len(lights))))]
    else:
        pw, cx, cy = _framing(allr, aspect)
        x0, y0, x1, y1 = _union(allr)
        if (y1 - y0) * pw / aspect <= MAX_LIT_H:
            groups = [(pw, cx, cy, list(range(len(lights))))]
        else:
            groups = [(*_framing(R[x["t"]], aspect), [k]) for k, x in enumerate(lights)]
    pw0 = max(g[0] for g in groups)
    ph0 = pw0 / aspect
    info = ctx.page(p["src"], page, [x["t"] for x in lights], view_px=pw0)
    png = smeared(ctx, info, allr) if mode == "isolate" else info["png"]
    starts = []
    for gi, g in enumerate(groups):
        given = [lights[k]["at"] for k in g[3] if isinstance(lights[k].get("at"), (int, float))]
        starts.append(0.0 if gi == 0 else max(starts[-1] + PAN + 1, min(given) if given else dur * gi / len(groups)))

    def pose(g, push):
        k = g[0] / pw0 * push
        return f"x: {960 - k * g[1] * pw0:.1f}, y: {FOCUS_Y - k * g[2] * ph0:.1f}, scale: {k:.4f}"

    pad_x, pad_y = 0.006, 0.0045
    holes = "".join(f"M{r[0] - pad_x:.4f} {r[1] - pad_y:.4f}h{r[2] + 2 * pad_x:.4f}v{r[3] + 2 * pad_y:.4f}h{-(r[2] + 2 * pad_x):.4f}Z" for r in allr)
    marks, mark_js = [], []
    for k, x in enumerate(lights):
        gi = next(i for i, g in enumerate(groups) if k in g[3])
        t0 = x["at"] if isinstance(x.get("at"), (int, float)) else starts[gi] + (PAN if gi else 0) + .6
        for j, r in enumerate(R[x["t"]]):
            mid = f"{sid}-m{k}-{j}"
            marks.append(f'<div id="{mid}" class="abs {sid}-hl" style="left:{(r[0] - .002) * pw0:.1f}px;top:{(r[1] - .003) * ph0:.1f}px;'
                         f'width:{(r[2] + .004) * pw0:.1f}px;height:{(r[3] + .006) * ph0:.1f}px"></div>')
            mark_js.append(f"tl.fromTo('#{mid}', {{scaleX: 0}}, {{scaleX: 1, duration: {min(.9, .25 + r[2] * 1.2):.2f}, ease: 'power2.inOut'}}, {t0 + .35 * j:.2f});")
    css = f"""
#{sid}-w {{ background: radial-gradient(ellipse 60% 55% at 50% 50%, #2a2520 0%, #141312 55%, {OBS} 100%); }}
#{sid}-stage {{ position: absolute; inset: 0; transform: {TILT}; transform-origin: 960px {FOCUS_Y}px; }}
#{sid}-cam {{ position: absolute; left: 0; top: 0; width: {pw0:.1f}px; height: {ph0:.1f}px; overflow: hidden;
  transform-origin: 0 0; box-shadow: 0 50px 110px rgba(0,0,0,.75), 0 4px 12px rgba(0,0,0,.5); }}
#{sid}-tint {{ position: absolute; inset: 0; background: #f1e8d6; mix-blend-mode: multiply; }}
.{sid}-hl {{ background: rgba(240,184,40,.58); mix-blend-mode: multiply; border-radius: 4px; transform-origin: 0 50%; }}
#{sid}-sweep {{ position: absolute; top: 0; left: {-pw0:.1f}px; width: {2 * pw0:.1f}px; height: 100%;
  background: linear-gradient(90deg, rgba(11,10,9,0) 0%, rgba(11,10,9,0) 44%, rgba(11,10,9,.9) 56%, rgba(11,10,9,.9) 100%); }}
#{sid}-lamp {{ position: absolute; inset: 0; background: radial-gradient(ellipse 52% 36% at 50% {FOCUS_Y / 10.8:.1f}%,
  rgba(255,214,160,.06) 0%, rgba(10,8,6,.22) 48%, rgba(6,6,6,.84) 100%); }}"""
    sweep = f'<div id="{sid}-sweep"></div>' if mode == "sweep" else ""
    mask = (f'<svg id="{sid}-mask" class="abs" style="left:0;top:0" width="{pw0:.1f}" height="{ph0:.1f}" viewBox="0 0 1 1" '
            f'preserveAspectRatio="none"><path fill="{INK}" fill-rule="evenodd" d="M0 0H1V1H0Z{holes}"/></svg>') if mode != "isolate" else ""
    body = f"""
      <div id="{sid}-stage" data-layout-allow-overflow>
        <div id="{sid}-cam" data-layout-allow-overflow>
          <img id="{sid}-pg" src="{png}" class="abs" style="left:0;top:0;width:100%;height:100%" alt="">
          <div id="{sid}-tint"></div>
          {mask}
          {''.join(marks)}{sweep}
        </div>
      </div>
      <div id="{sid}-lamp"></div>
      <div class="top deep"></div>
      {label(sid, tag)}"""
    js = [label_js(sid, .4)]
    for gi, g in enumerate(groups):
        end = starts[gi + 1] if gi + 1 < len(groups) else dur
        if gi == 0:
            js.append(f"tl.fromTo('#{sid}-cam', {{{pose(g, .95)}}}, {{{pose(g, 1)}, duration: {end:.2f}, ease: 'sine.inOut'}}, 0);")
        else:
            prev = groups[gi - 1]
            js.append(f"tl.fromTo('#{sid}-cam', {{{pose(prev, 1)}}}, {{{pose(g, .95)}, duration: {PAN}, ease: 'sine.inOut', immediateRender: false}}, {starts[gi]:.2f});")
            js.append(f"tl.fromTo('#{sid}-cam', {{{pose(g, .95)}}}, {{{pose(g, 1)}, duration: {max(.5, end - starts[gi] - PAN):.2f}, ease: 'sine.inOut', immediateRender: false}}, {starts[gi] + PAN:.2f});")
    op = {"isolate": 0, "highlight": .5, "reading": .22, "sweep": 0}[mode]
    if op:
        js.append(f"tl.fromTo('#{sid}-mask', {{opacity: 0}}, {{opacity: {op}, duration: .8, ease: 'power2.inOut'}}, .6);")
    elif mode != "isolate":
        js.append(f"tl.set('#{sid}-mask', {{opacity: 0}}, 0);")
    js += mark_js
    if mode == "sweep":
        js.append(f"tl.fromTo('#{sid}-sweep', {{x: 0}}, {{x: {pw0 * 1.1:.1f}, duration: Math.max(1.5, D - .5), ease: 'sine.inOut'}}, 0);")
    return scene(sid, dur, css, body, "\n".join("      " + j for j in js), xfade)


def _desk_page(sid, k, info, x, y, w, h, rot, extra=""):
    return (f'<div id="{sid}-p{k}" class="abs" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;'
            f'transform:rotate({rot}deg);box-shadow:0 40px 90px rgba(0,0,0,.75),0 3px 10px rgba(0,0,0,.5)">'
            f'<img src="{info["png"]}" class="abs" style="left:0;top:0;width:100%;height:100%" alt="">'
            f'<div class="abs" style="inset:0;background:#f1e8d6;mix-blend-mode:multiply"></div>{extra}</div>')


def docpair(sid, dur, p, ctx, xfade=0.5):
    pages, js = [], []
    for k, pg in enumerate(p["pages"]):
        info = ctx.page(pg["src"], pg.get("page", 1), [], view_px=760)
        if not info:
            return placeholder(sid, dur, f"{pg['src']} not yet obtained", "", xfade)
        h = 690
        w = h * info["aspect"]
        x = 960 + (k - .5) * (w + 120) - w / 2
        pages.append(_desk_page(sid, k, info, x, 205, w, h, -1.8 + 3.2 * k))
        pages.append(f'<div id="{sid}-t{k}" class="abs" style="left:{x:.1f}px;top:128px;width:{w:.1f}px;text-align:center;'
                     f'font:500 28px \'IBM Plex Mono\',monospace;letter-spacing:.2em;color:{AMBER}">{esc(pg.get("tag", ""))}</div>')
        js.append(f"tl.fromTo('#{sid}-p{k}', {{opacity: 0, y: 40}}, {{opacity: 1, y: 0, duration: 1.2, ease: 'power3.out'}}, {.3 + k * .6});")
        js.append(fade_in(f"#{sid}-t{k}", .9 + k * .6, .6, 0))
    css = f"""#{sid}-lamp {{ position: absolute; inset: 0; background: radial-gradient(ellipse 60% 50% at 50% 50%, rgba(255,214,160,.04), rgba(6,6,6,.55) 100%); }}"""
    js.append(f"tl.fromTo('#{sid}-desk', {{scale: 1}}, {{scale: 1.035, duration: D, ease: 'sine.inOut'}}, 0);")
    body = f'<div id="{sid}-desk" class="abs" style="inset:0">{"".join(pages)}</div><div id="{sid}-lamp"></div>'
    return scene(sid, dur, css, body, "\n".join("      " + j for j in js), xfade)


def docstack(sid, dur, p, ctx, xfade=0.5):
    items = []
    for k, (src, page) in enumerate(p["pages"]):
        info = ctx.page(src, page, [], view_px=700)
        if not info:
            items.append(f'<div id="{sid}-p{k}" class="abs mono" style="left:{560 + k * 260}px;top:300px;width:420px;height:540px;border:1px solid {P3};color:{P2};font-size:28px;padding:24px">{esc(src)} pending</div>')
            continue
        h = 700
        w = h * info["aspect"]
        items.append(_desk_page(sid, k, info, 420 + k * 300, 170 + k * 30, w, h, -3 + k * 2.5))
    js = "\n".join(f"      tl.fromTo('#{sid}-p{k}', {{opacity: 0, x: {-60 - k * 20}}}, {{opacity: {.6 + .15 * k}, x: 0, duration: 2.2, ease: 'sine.out'}}, {.4 + k * .7});" for k in range(len(items)))
    js += f"\n      tl.fromTo('#{sid}-desk', {{scale: 1.04}}, {{scale: 1, duration: D, ease: 'sine.inOut'}}, 0);"
    css = f"""#{sid}-lamp {{ position: absolute; inset: 0; background: radial-gradient(ellipse 55% 50% at 50% 50%, rgba(255,214,160,.04), rgba(6,6,6,.6) 100%); }}"""
    lbl = ""
    if p.get("tag"):
        lbl = f'<div class="top deep"></div>{label(sid, p["tag"])}'
        js += "\n      " + label_js(sid, .6)
    return scene(sid, dur, css, f'<div id="{sid}-desk" class="abs" style="inset:0">{"".join(items)}</div><div id="{sid}-lamp"></div>{lbl}', js, xfade)


def doctext(sid, dur, p, ctx, xfade=0.5):
    """Court-authored text typeset on paper, for opinions we hold as text (D07, D08 from the Caselaw Access Project)."""
    passage = p.get("passage", "")
    css = f"""#{sid}-sheet {{ position: absolute; left: 380px; top: 250px; width: 1160px; height: 640px; background: #efe8da;
  transform: {TILT}; box-shadow: 0 50px 110px rgba(0,0,0,.75); padding: 70px 100px; }}
#{sid}-body {{ font: 400 40px/1.5 'Liberation Serif', 'DejaVu Serif', serif; color: #1d1b19; }}
#{sid}-date {{ font: 500 28px 'IBM Plex Mono', monospace; color: #6a6258; letter-spacing: .1em; margin-bottom: 34px; }}
#{sid}-lamp {{ position: absolute; inset: 0; background: radial-gradient(ellipse 55% 45% at 50% 55%, rgba(255,214,160,.05), rgba(6,6,6,.6) 100%); }}"""
    body = f"""<div id="{sid}-push" class="abs" style="inset:0"><div id="{sid}-sheet"><div id="{sid}-date">{esc(p.get('date', ''))}</div><div id="{sid}-body">{esc(passage)}</div></div></div>
      <div id="{sid}-lamp"></div><div class="top deep"></div>{label(sid, p.get('tag', ''))}"""
    js = (f"tl.fromTo('#{sid}-sheet', {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 1.4, ease: 'power3.out'}}, .2);\n"
          f"      tl.fromTo('#{sid}-push', {{scale: 1}}, {{scale: 1.04, duration: D, ease: 'sine.inOut', transformOrigin: '50% 52%'}}, 0);\n"
          f"      {label_js(sid, .6)}")
    return scene(sid, dur, css, body, js, xfade)


# ---------------------------------------------------------------- type

ROLE = {
    "maintitle": f"font: 700 170px/.95 'Oswald', sans-serif; text-transform: uppercase; color: {PAPER};",
    "title": f"font: 600 104px/1.02 'Oswald', sans-serif; text-transform: uppercase; color: {PAPER};",
    "subtitle": f"font: 500 42px 'Oswald', sans-serif; letter-spacing: .14em; text-transform: uppercase; color: {P2};",
    "heading": f"font: 600 64px 'Oswald', sans-serif; letter-spacing: .06em; text-transform: uppercase; color: {PAPER};",
    "date": f"font: 500 30px 'IBM Plex Mono', monospace; letter-spacing: .26em; text-transform: uppercase; color: {AMBER};",
    "body": f"font: 400 36px/1.42 'Inter', sans-serif; color: {P2};",
    "name": f"font: 400 96px/1.1 'Oswald', sans-serif; letter-spacing: .1em; text-transform: uppercase; color: {PAPER};",
    "number": f"font: 700 280px/1 'Oswald', sans-serif; color: {PAPER};",
    "quote": f"font: 500 52px/1.32 'Inter', sans-serif; color: {PAPER};",
    "footer": f"font: 400 28px 'IBM Plex Mono', monospace; letter-spacing: .08em; color: {P2};",
    "small": f"font: 400 28px/1.5 'Inter', sans-serif; color: {P2};",
    "logo": f"font: 700 44px 'Oswald', sans-serif; letter-spacing: .42em; color: {PAPER};",
}


def type(sid, dur, p, ctx, xfade=0.5):  # noqa: A001 (template name from the shot list)
    lines, layout = p.get("lines", []), p.get("layout", "title")
    align = "left" if layout in ("left", "screen") else "center"
    if layout in ("left", "screen"):
        box = "left:150px;top:0;width:1620px;height:1080px;justify-content:center;align-items:flex-start"
    else:
        box = "left:192px;top:0;width:1536px;height:1080px;justify-content:center;align-items:center"
    css = f"""#{sid}-col {{ position: absolute; {box.replace(';', '; ')}; display: flex; flex-direction: column; gap: 24px; text-align: {align}; transform-origin: {'0 50%' if align == 'left' else '50% 50%'}; }}
#{sid}-col > div {{ text-wrap: balance; }}"""
    if layout == "memorial-pair":
        css = f"#{sid}-col {{ position: absolute; left: 192px; top: 0; width: 1536px; height: 1080px; display: flex; justify-content: space-around; align-items: center; }}"
    if layout == "layers":
        css = f"#{sid}-col {{ position: absolute; inset: 0; }}"
    if layout in ("memorial", "memorial-pair"):
        css += f"\n#{sid}-w {{ background: radial-gradient(ellipse 50% 45% at 50% 50%, #1f1c19 0%, #0d0d0d 60%, {OBS} 100%); }}"
        css += f"\n#{sid}-rule {{ width: 120px; height: 2px; background: {AMBER}; opacity: .8; margin: 0 auto; transform-origin: 50% 50%; }}"
    items, has_rule = [], False
    for i, ln in enumerate(lines):
        role = ln.get("role", "body")
        style = ROLE.get(role, ROLE["body"])
        if layout == "screen" and role == "heading":
            style = "font: 700 220px/.9 'Oswald', sans-serif; text-transform: uppercase; color: #efe8dc;"
        pos = ""
        if layout == "layers":
            pos = f"position:absolute;left:{300 + i * 380}px;top:{300 + i * 170}px;opacity:0;"
        if layout in ("memorial", "memorial-pair") and i == 1 and role != "name":
            items.append(f'<div id="{sid}-rule"></div>')
            has_rule = True
        items.append(f'<div id="{sid}-l{i}" style="{pos}{style}">{esc(ln["t"])}</div>')
    extra = light_beam(sid) if layout in ("screen", "title", "quote", "number") else ""
    body = f"{extra}<div id=\"{sid}-col\">{''.join(items)}</div>"
    js = []
    if extra:
        js.append(f"tl.fromTo('#{sid}-beam', {{x: -200, opacity: 0}}, {{x: 120, opacity: 1, duration: D, ease: 'sine.inOut'}}, 0);")
    slow = layout in ("memorial", "memorial-pair", "credits")
    for i, ln in enumerate(lines):
        at = (.6 if slow else .3) + i * (.9 if slow else .3)
        if layout == "layers":
            js.append(f"tl.fromTo('#{sid}-l{i}', {{opacity: 0, x: -40}}, {{opacity: {1 - i * .2}, x: 0, duration: 1.2, ease: 'power3.out'}}, {.4 + i * 1.1});")
        else:
            js.append(fade_in(f"#{sid}-l{i}", at, 1.8 if slow else .9, 0 if slow else 24))
    if has_rule:
        js.append(f"tl.fromTo('#{sid}-rule', {{scaleX: 0}}, {{scaleX: 1, duration: 1.2, ease: 'power2.inOut'}}, 1.2);")
    fo = p.get("fadeout")
    if fo:
        targets = [f"#{sid}-l{i}" for i, ln in enumerate(lines) if not ln.get("keep")] if fo == "name" else [f"#{sid}-col"]
        js.append(f"tl.to({json.dumps(targets)}, {{opacity: 0, duration: 2.4, ease: 'sine.inOut'}}, Math.max(1, D - 2.8));")
    push = 1.03 if layout in ("title", "memorial", "quote", "number", "screen", "left") else 1.02
    js.append(f"tl.fromTo('#{sid}-col', {{scale: 1}}, {{scale: {push}, duration: D, ease: 'sine.inOut'}}, 0);")
    return scene(sid, dur, css, body, "\n".join("      " + j for j in js), xfade)


# ---------------------------------------------------------------- timeline

def timeline(sid, dur, p, ctx, xfade=0.5):
    ev = p["events"]
    n = len(ev)
    if p.get("space"):
        lo, hi = min(p["space"]), max(p["space"])
        xs = [520 + (v - lo) / (hi - lo or 1) * 880 for v in p["space"]]
    else:
        xs = [192 + 1536 * (i + .5) / n for i in range(n)]
    css = f"""#{sid}-line {{ position: absolute; left: 150px; top: 539px; width: 1620px; height: 2px; background: rgba(236,230,218,.3); transform-origin: 0 50%; }}
.{sid}-tick {{ position: absolute; top: 525px; width: 2px; height: 30px; background: {PAPER}; }}
.{sid}-date {{ position: absolute; top: 420px; width: 440px; text-align: center; font: 600 64px/1 'Oswald', sans-serif; letter-spacing: .04em; color: {PAPER}; }}
.{sid}-txt {{ position: absolute; top: 590px; width: 440px; text-align: center; font: 400 32px/1.35 'Inter', sans-serif; color: {P2}; }}
.{sid}-dot {{ position: absolute; top: 529px; width: 22px; height: 22px; border-radius: 50%; background: {AMBER}; box-shadow: 0 0 24px {AMBER}; }}
.{sid}-lit .{sid}-date {{ color: {AMBER}; }}"""
    body = [light_beam(sid, 30, 112, .05), f'<div id="{sid}-line"></div>']
    js = [f"tl.fromTo('#{sid}-line', {{scaleX: 0}}, {{scaleX: 1, duration: 1.1, ease: 'power2.inOut'}}, .3);"]
    step = min(1.3, max(.6, (dur - 3) / max(n, 1)))
    for i, (e, x) in enumerate(zip(ev, xs)):
        lit = f"{sid}-lit" if e.get("lit") else ""
        body.append(f'<div id="{sid}-g{i}" class="{lit}"><div class="{sid}-tick" style="left:{x - 1:.0f}px"></div>'
                    f'<div class="{sid}-date" style="left:{x - 220:.0f}px">{esc(e["date"])}</div>'
                    f'<div class="{sid}-txt" style="left:{x - 220:.0f}px">{esc(e["text"])}</div>'
                    + (f'<div class="{sid}-dot" style="left:{x - 11:.0f}px"></div>' if e.get("lit") else "") + "</div>")
        js.append(fade_in(f"#{sid}-g{i}", e.get("at", 1.0 + i * step), .8, 16))
    if p.get("hold_dim"):
        dim = [f"#{sid}-g{i}" for i, e in enumerate(ev) if not e.get("lit")]
        js.append(f"tl.to({json.dumps(dim)}, {{opacity: .3, duration: .9, ease: 'sine.inOut'}}, {1.0 + n * step + 1.2});")
    js.append(f"tl.fromTo('#{sid}-beam', {{x: -160}}, {{x: 160, duration: D, ease: 'sine.inOut'}}, 0);")
    js.append(f"tl.fromTo('#{sid}-tl', {{scale: 1}}, {{scale: 1.025, duration: D, ease: 'sine.inOut'}}, 0);")
    return scene(sid, dur, css, f'<div id="{sid}-tl" class="abs" style="inset:0">' + "\n      ".join(body) + "</div>",
                 "\n".join("      " + j for j in js), xfade)


# ---------------------------------------------------------------- map

def map(sid, dur, p, ctx, xfade=0.5):  # noqa: A001
    m = ctx.map(p["place"], p["state"])

    def fit(b, frac):
        x, y, w, h = b
        s = min(1920 * frac / w, 1080 * frac / h)
        return s, 960 - s * (x + w / 2), 540 - s * (y + h / 2)

    s0, x0, y0 = fit(m["us_bounds"], .94)
    s1, x1, y1 = fit(m["state_bounds"], .66)
    px, py = m["point"]
    sx, sy = x1 + s1 * px, y1 + s1 * py
    if sy > 600:  # keep the pin and its name clear of the subtitles
        y1 -= sy - 600
        sy = 600
    if sx > 1200:
        x1 -= sx - 1200
        sx = 1200
    s2 = s1 * 1.18
    x2, y2 = sx - s2 * px, sy - s2 * py

    def tr(x, y, k):  # SVG transform attribute: GSAP tweens its numbers, and vectors stay sharp at any zoom
        return f"translate({x:.2f} {y:.2f}) scale({k:.5f})"

    css = f"""#{sid}-w {{ background: #0b0d0e; }}
#{sid}-svg path {{ vector-effect: non-scaling-stroke; }}
#{sid}-co path {{ fill: #0e1011; stroke: #22272a; stroke-width: 1; }}
#{sid}-st path {{ fill: #15181a; stroke: #30363a; stroke-width: 1.2; }}
#{sid}-fo path {{ fill: #15181a; stroke: {AMBER}; stroke-width: 2.6; }}
#{sid}-rv path {{ fill: none; stroke: #2c4250; stroke-width: 1.6; }}
#{sid}-glow {{ position: absolute; inset: 0; background: radial-gradient(ellipse 34% 40% at {sx / 19.2:.1f}% {sy / 10.8:.1f}%, rgba(255,214,150,.10), transparent 70%); }}
.{sid}-ring {{ position: absolute; border-radius: 50%; border: 2px solid {AMBER}; }}
#{sid}-dot {{ position: absolute; left: {sx - 10:.0f}px; top: {sy - 10:.0f}px; width: 20px; height: 20px; border-radius: 50%; background: {AMBER}; box-shadow: 0 0 24px {AMBER}; }}
#{sid}-lead {{ position: absolute; left: {sx + 74:.0f}px; top: {sy - 1:.0f}px; width: 150px; height: 2px; background: rgba(236,230,218,.6); transform-origin: 0 50%; }}
#{sid}-city {{ position: absolute; left: {sx + 244:.0f}px; top: {sy - 54:.0f}px; white-space: nowrap; }}
#{sid}-city .n {{ font: 600 80px/1 'Oswald', sans-serif; letter-spacing: .03em; color: {PAPER}; text-transform: uppercase; }}
#{sid}-city .c {{ font: 400 28px 'IBM Plex Mono', monospace; letter-spacing: .12em; color: #a59d90; margin-top: 10px; text-transform: uppercase; }}"""
    body = f"""<svg id="{sid}-svg" class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">
        <g id="{sid}-g" transform="{tr(x0, y0, s0)}"><g id="{sid}-co">{m['countries']}</g><g id="{sid}-st">{m['states']}</g>
          <g id="{sid}-rv">{m['rivers']}</g><g id="{sid}-fo">{m['focus']}</g></g></svg>
      <div id="{sid}-glow"></div>
      <div id="{sid}-r1" class="{sid}-ring" style="left:{sx - 34:.0f}px;top:{sy - 34:.0f}px;width:68px;height:68px"></div>
      <div id="{sid}-r2" class="{sid}-ring" style="left:{sx - 64:.0f}px;top:{sy - 64:.0f}px;width:128px;height:128px"></div>
      <div id="{sid}-dot"></div><div id="{sid}-lead"></div>
      <div id="{sid}-city"><div class="n">{esc(p['place'])}</div><div class="c">{esc(p['state'])} · {esc(m['coords'])}</div></div>
      <div class="top"></div>
      {label(sid, p.get('label', ''), kick='MAP')}
      <div class="cred" data-layout-ignore>Made with Natural Earth</div>"""
    t1 = min(4.2, dur * .55)
    js = f"""
      tl.fromTo('#{sid}-g', {{attr: {{transform: '{tr(x0, y0, s0)}'}}}}, {{attr: {{transform: '{tr(x1, y1, s1)}'}}, duration: {t1 - .9:.2f}, ease: 'power2.inOut'}}, .9);
      tl.fromTo('#{sid}-g', {{attr: {{transform: '{tr(x1, y1, s1)}'}}}}, {{attr: {{transform: '{tr(x2, y2, s2)}'}}, duration: Math.max(1, D - {t1:.2f}), ease: 'sine.inOut', immediateRender: false}}, {t1:.2f});
      tl.fromTo('#{sid}-fo path', {{fill: '#15181a'}}, {{fill: '#2c2722', duration: .8, ease: 'sine.inOut'}}, .5);
      tl.fromTo('#{sid}-glow', {{opacity: 0}}, {{opacity: 1, duration: 1.2}}, {t1 - .6:.2f});
      tl.fromTo('#{sid}-dot', {{opacity: 0, scale: .2}}, {{opacity: 1, scale: 1, duration: .5, ease: 'back.out(2)'}}, {t1 - .3:.2f});
      tl.fromTo('#{sid}-r1', {{opacity: 0, scale: .3}}, {{opacity: .8, scale: 1, duration: .9, ease: 'power2.out'}}, {t1 - .1:.2f});
      tl.fromTo('#{sid}-r2', {{opacity: 0, scale: .3}}, {{opacity: .4, scale: 1, duration: 1.2, ease: 'power2.out'}}, {t1:.2f});
      tl.fromTo('#{sid}-lead', {{scaleX: 0}}, {{scaleX: 1, duration: .6, ease: 'power3.out'}}, {t1 + .2:.2f});
      {fade_in(f'#{sid}-city', t1 + .5, .8, 10)}
      {label_js(sid, .5)}"""
    return scene(sid, dur, css, body, js, xfade)


# ---------------------------------------------------------------- photographs and footage

def _credit(ctx, aid):
    lic = ctx.license(aid)
    who = (lic.get("creator") or "").strip()
    return f"PHOTO: {who} · {lic.get('license', '')} · {lic.get('source') or 'WIKIMEDIA COMMONS'}".upper() if lic else ""


def photo(sid, dur, p, ctx, xfade=0.5):
    rel = ctx.asset(p["src"])
    if not rel:
        return placeholder(sid, dur, f"{p['src']}: not downloaded yet", p.get("label"), xfade)
    rel = graded(ctx, rel, crop=p.get("crop"))
    w, h = Image.open(os.path.join(ctx.chdir, rel)).size
    fit, push = p.get("fit", "full"), p.get("push", .04)
    print_ = fit in ("framed", "vertical", "banner")
    if fit == "banner":
        W = 1700; H = W * h / w; X, Y = 110, (1080 - H) / 2 + 40
    elif fit == "framed":
        k = min(1100 / w, 640 / h); W, H = w * k, h * k; X, Y = (1920 - W) / 2 + 120, (1080 - H) / 2 + 50
    elif fit == "vertical":
        H = 720; W = H * w / h; X, Y = (1920 - W) / 2 + 200, 220
    else:
        k = max(1920 / w, 1080 / h) * 1.02; W, H = w * k, h * k; X, Y = (1920 - W) / 2, (1080 - H) / 2
    if print_:
        css = f"""#{sid}-w {{ background: radial-gradient(ellipse 60% 60% at 55% 55%, #2a2520 0%, #121110 60%, {OBS} 100%); }}
#{sid}-ph {{ position: absolute; left: {X:.1f}px; top: {Y:.1f}px; width: {W:.1f}px; height: {H:.1f}px; transform: rotate(-1.5deg);
  border: 16px solid #e9e2d4; box-shadow: 0 40px 90px rgba(0,0,0,.75), 0 3px 10px rgba(0,0,0,.5); box-sizing: content-box; }}
#{sid}-lamp {{ position: absolute; inset: 0; background: radial-gradient(ellipse 55% 50% at 55% 55%, rgba(255,214,160,.05), rgba(6,6,6,.5) 100%); }}"""
        body = f"""<img id="{sid}-ph" src="{rel}" alt=""><div id="{sid}-lamp"></div>"""
    else:
        css = f"""#{sid}-ph {{ position: absolute; left: {X:.1f}px; top: {Y:.1f}px; width: {W:.1f}px; height: {H:.1f}px; }}"""
        body = f"""<img id="{sid}-ph" src="{rel}" alt="">"""
    body += f"""
      <div class="top{'' if print_ else ' photo'}"></div>
      {label(sid, p.get('label', ''), big=not print_)}
      <div id="{sid}-cr" class="cred" data-layout-ignore>{esc(_credit(ctx, p['src']))}</div>"""
    js = (f"tl.fromTo('#{sid}-ph', {{scale: 1}}, {{scale: {1 + push}, duration: D, ease: 'sine.inOut'}}, 0);\n"
          f"      {label_js(sid, .5)}\n      {fade_in(f'#{sid}-cr', .9, .6, 0)}")
    return scene(sid, dur, css, body, js, xfade)


def footage(sid, dur, p, ctx, xfade=0.5):
    rel = ctx.asset(p["src"])
    lic = ctx.license(p["src"]) if rel else {}
    lbl = p.get("label") or ("ARCHIVE FOOTAGE · " + (lic.get("file", p["src"]).rsplit(".", 1)[0].replace("_", " ")).upper())
    if not rel:
        return placeholder(sid, dur, f"{p['src']}: not downloaded yet", lbl, xfade)
    frame = p.get("frame", "full")
    vids = []
    boxes = {"full": [(0, 0, 1920, 1080)], "tv": [(480, 200, 960, 720)],
             "tv3": [(300, 220, 640, 480), (700, 320, 640, 480), (1040, 180, 640, 480)]}[frame]
    for k, (x, y, w, h) in enumerate(boxes):
        bezel = "" if frame == "full" else "border: 22px solid #1a1a1a; border-radius: 26px; box-shadow: 0 0 0 1px rgba(236,230,218,.12), 0 40px 90px rgba(0,0,0,.75);"
        vids.append(f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;{bezel}">'
                    f'<video id="{sid}-v{k}" class="clip" data-start="0" data-duration="{round(dur, 3)}" data-media-start="{round(p.get("in", 0) + k * 2.3, 3)}" '
                    f'src="{rel}" muted playsinline style="width:100%;height:100%;object-fit:cover"></video></div>')
    body = "\n      ".join(vids) + f"""
      <div class="top"></div>
      {label(sid, lbl)}
      {f'<div class="cred" data-layout-ignore>{esc((lic["creator"] + " · " + (lic.get("license") or "")).upper())}</div>' if lic.get("creator") else ""}"""
    return scene(sid, dur, "", body, label_js(sid, .5), xfade)


# ---------------------------------------------------------------- illustrations (labelled)

def _camcorder(sid, dur):
    """A home video camera's viewfinder: REC, a running counter, audio meters. No picture, no date, no place:
    it stands for recordings referenced in court, never for what they showed."""
    dots = "".join(f'<div class="abs" style="left:{x}px;top:{y}px;width:{r}px;height:{r}px;border-radius:50%;'
                   f'background:radial-gradient(circle, rgba({c},.{a}) 0%, rgba({c},0) 70%)"></div>'
                   for x, y, r, c, a in [(240, 180, 420, "255,190,120", 22), (1180, 120, 520, "255,170,90", 16), (760, 520, 380, "120,150,190", 14),
                                         (1450, 560, 300, "255,210,150", 18), (90, 600, 360, "255,160,90", 12), (980, 260, 260, "255,230,190", 12)])
    meters = "".join(f'<div class="abs {sid}-m" style="left:{172 + i * 16}px;bottom:222px;width:10px;height:120px;background:linear-gradient(0deg,#9ccf7a 0 60%,#e2c34a 60% 85%,#d45a46 85%);transform-origin:50% 100%"></div>'
                     for i in range(2))
    br = "".join(f'<div class="abs" style="{pos};width:90px;height:90px;border-{a}:4px solid rgba(255,255,255,.85);border-{b}:4px solid rgba(255,255,255,.85)"></div>'
                 for pos, a, b in [("left:130px;top:230px", "left", "top"), ("right:130px;top:230px", "right", "top"),
                                   ("left:130px;bottom:150px", "left", "bottom"), ("right:130px;bottom:150px", "right", "bottom")])
    art = f"""<div id="{sid}-art" class="abs" style="inset:0;background:#0b0a09">{dots}</div>
      <div id="{sid}-vf" class="abs" style="inset:0">{br}
        <div class="abs" style="left:250px;top:300px;display:flex;align-items:center;gap:18px;font:600 40px 'Inter',sans-serif;color:#fff;letter-spacing:.08em">
          <div id="{sid}-rec" style="width:28px;height:28px;border-radius:50%;background:#e0402f;box-shadow:0 0 18px #e0402f"></div>REC</div>
        <div id="{sid}-tc" class="abs" style="right:250px;top:300px;font:500 40px 'IBM Plex Mono',monospace;color:#fff;letter-spacing:.06em">00:00:00</div>
        <div class="abs" style="left:172px;bottom:178px;font:500 28px 'IBM Plex Mono',monospace;color:rgba(255,255,255,.8)">AUDIO</div>{meters}
        <div class="abs" style="left:930px;top:550px;width:60px;height:60px;border:2px solid rgba(255,255,255,.5)"></div>
      </div>"""
    blinks = "\n      ".join(
        f"tl.fromTo('#{sid}-rec', {{opacity: 1}}, {{opacity: .15, duration: .05, immediateRender: false}}, {t + .6:.2f});"
        f"tl.fromTo('#{sid}-rec', {{opacity: .15}}, {{opacity: 1, duration: .05, immediateRender: false}}, {t + 1.0:.2f});"
        for t in [i * 1.2 for i in range(int(dur / 1.2))])
    js = (f"tl.fromTo('#{sid}-art', {{scale: 1.1}}, {{scale: 1, duration: D, ease: 'sine.out'}}, 0);\n"
          f"      tl.fromTo('#{sid}-vf', {{opacity: 0}}, {{opacity: 1, duration: .6}}, .4);\n"
          f"      const tc = {{s: 0}};\n"
          f"      tl.fromTo(tc, {{s: 0}}, {{s: D, duration: D, ease: 'none', onUpdate: () => {{ const s = Math.floor(tc.s); "
          f"document.querySelector('#{sid}-tc').textContent = '00:' + String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0'); }}}}, 0);\n"
          f"      tl.fromTo('.{sid}-m', {{scaleY: .2}}, {{scaleY: (i) => .5 + .4 * i, duration: .35, ease: 'sine.inOut', yoyo: true, repeat: {int(dur / .35)}}}, .4);\n"
          f"      {blinks}")
    return art, js


def _screen_box(sid, kind, p):
    """Cinema screen, TV or monitor: a lit rectangle in a dark room."""
    if kind == "cinema":
        shape = f"""<svg id="{sid}-art" class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">
        <defs><radialGradient id="{sid}-g" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#e6dccb"/><stop offset="1" stop-color="#9a8f7e"/></radialGradient></defs>
        <polygon id="{sid}-scr" points="470,190 1450,190 1420,640 500,640" fill="url(#{sid}-g)"/>
        <polygon points="470,190 1450,190 1420,640 500,640" fill="none" stroke="rgba(0,0,0,.6)" stroke-width="10"/>
        {''.join(f'<path d="M{160 - r * 40} {780 + r * 70} Q960 {720 + r * 70} {1760 + r * 40} {780 + r * 70}" stroke="#050505" stroke-width="58" fill="none" opacity=".95"/>' for r in range(5))}
        </svg>"""
    elif kind == "tv":
        shape = f"""<div id="{sid}-art" class="abs" style="left:560px;top:210px;width:800px;height:620px;border-radius:46px;background:#1a1918;box-shadow:0 0 0 1px {P3},0 40px 120px rgba(0,0,0,.8)">
          <div id="{sid}-scr" class="abs" style="left:60px;top:60px;width:560px;height:440px;border-radius:60px/40px;background:radial-gradient(ellipse at 45% 40%,#b7ad9c,#3f3a34 75%)"></div>
          <div class="abs" style="left:660px;top:90px;width:90px;height:90px;border-radius:50%;border:2px solid {P3}"></div>
          <div class="abs" style="left:660px;top:220px;width:90px;height:90px;border-radius:50%;border:2px solid {P3}"></div></div>"""
    else:  # monitor
        game, game_js = "", ""
        if p.get("game"):  # a game world on the screen (the iso city), switched off like a CRT at p.switch.at
            city, game_js = _city(f"{sid}-g", {"instant": True})
            game = (f'<div id="{sid}-gw" class="abs" style="inset:0;overflow:hidden;background:radial-gradient(ellipse at 50% 40%,#4a4034,#151311 85%)">'
                    f'<div id="{sid}-gcam" class="abs" style="left:-408px;top:-270px;width:1920px;height:1080px;transform:scale(.8);transform-origin:50% 50%">{city}</div>'
                    f'<div class="abs" style="inset:0;background:repeating-linear-gradient(0deg,rgba(0,0,0,.22) 0 2px,rgba(0,0,0,0) 2px 5px)"></div></div>'
                    f'<div id="{sid}-line" class="abs" style="left:0;top:280px;width:100%;height:4px;background:#f4ecdc;opacity:0;'
                    f'box-shadow:0 0 24px 6px rgba(244,236,220,.55)"></div>'
                    f'<div id="{sid}-refl" class="abs" style="inset:0;opacity:0;background:linear-gradient(118deg,rgba(255,232,196,0) 22%,'
                    f'rgba(255,232,196,.13) 34%,rgba(255,232,196,.04) 50%,rgba(255,232,196,0) 60%)"></div>')
        scr_bg = "#0d0c0b" if p.get("game") else "radial-gradient(ellipse at 50% 45%,#5a5249,#141210 80%)"
        spill = (f'<div id="{sid}-spill" class="abs" style="inset:0;background:radial-gradient(ellipse 42% 48% at 50% 42%,'
                 f'rgba(226,169,72,.16),rgba(226,169,72,0) 72%)"></div>') if p.get("game") else ""
        shape = f"""{spill}<div id="{sid}-room" class="abs" style="inset:0;opacity:0;background:radial-gradient(ellipse 75% 85% at 14% 6%,rgba(255,214,160,.34),rgba(255,214,160,0) 62%),
          radial-gradient(ellipse 60% 55% at 50% 40%,rgba(255,226,180,.12),rgba(255,226,180,0) 70%)"></div>
        <div id="{sid}-art" class="abs" style="left:390px;top:200px;width:1140px;height:660px">
          <div id="{sid}-scr" class="abs" style="left:0;top:0;width:1140px;height:600px;border:18px solid #141312;border-radius:14px;overflow:hidden;background:{scr_bg};box-shadow:0 0 0 1px {P3}">{game}</div>
          <div class="abs" style="left:520px;top:600px;width:100px;height:70px;background:#141312"></div>
          <div class="abs" style="left:400px;top:665px;width:340px;height:18px;border-radius:9px;background:#141312"></div></div>"""
    txt = p.get("text")
    words = ""
    if txt:
        words = f'<div id="{sid}-words" class="abs" style="left:0;top:380px;width:1920px;text-align:center">' + "".join(
            f'<div style="{ROLE["heading"] if i == 0 else ROLE["date"]};margin-top:{0 if i == 0 else 14}px">{esc(t)}</div>' for i, t in enumerate(txt)) + "</div>"
    js = [f"tl.fromTo('#{sid}-art', {{scale: 1}}, {{scale: 1.05, duration: D, ease: 'sine.inOut', transformOrigin: '50% 45%'}}, 0);"]
    if kind == "monitor" and p.get("game"):
        js.append(game_js)
        T = float((p.get("switch") or {}).get("at", 2.0))
        js += [f"tl.fromTo('#{sid}-gcam', {{x: 70, y: 18}}, {{x: -50, y: -12, duration: {T:.3f}, ease: 'none'}}, 0);",
               f"tl.fromTo('.{sid}-g-win', {{opacity: .25}}, {{opacity: .95, duration: .2, stagger: {{each: .01, from: 'random'}}}}, .15);",
               f"tl.to('#{sid}-spill', {{opacity: 0, duration: .25}}, {T + .1:.3f});",
               f"tl.to('#{sid}-gw', {{scaleY: .006, duration: .16, ease: 'power3.in'}}, {T:.3f});",
               f"tl.fromTo('#{sid}-line', {{opacity: 0, scaleX: 1}}, {{opacity: 1, duration: .04}}, {T + .12:.3f});",
               f"tl.to('#{sid}-gw', {{opacity: 0, duration: .04}}, {T + .16:.3f});",
               f"tl.to('#{sid}-line', {{scaleX: 0, duration: .3, ease: 'power2.in'}}, {T + .18:.3f});",
               f"tl.to('#{sid}-line', {{opacity: 0, duration: .08}}, {T + .46:.3f});",
               f"tl.to('#{sid}-room', {{opacity: 1, duration: 2.4, ease: 'sine.inOut'}}, {T + .7:.3f});",
               f"tl.to('#{sid}-refl', {{opacity: 1, duration: 2.4, ease: 'sine.inOut'}}, {T + .9:.3f});",
               f"tl.to('#{sid}-scr', {{borderColor: '#2b2620', duration: 2.4, ease: 'sine.inOut'}}, {T + .9:.3f});"]
    if p.get("off"):
        js.append(f"tl.to('#{sid}-scr', {{opacity: .05, duration: 3, ease: 'power2.in'}}, Math.max(1, D - 6));")
    if txt:
        js.append(fade_in(f"#{sid}-words", .8))
    return shape + words, "\n      ".join(js)


def _city(sid, p):
    blocks = []
    for gx in range(-5, 6):
        for gy in range(-5, 6):
            hgt = 30 + (abs(gx * 7 + gy * 13) % 9) * 22
            x, y = 960 + (gx - gy) * 70, 640 + (gx + gy) * 40
            top = f"{x},{y - hgt} {x + 60},{y - 34 - hgt} {x},{y - 68 - hgt} {x - 60},{y - 34 - hgt}"
            left = f"{x - 60},{y - 34 - hgt} {x},{y - hgt} {x},{y} {x - 60},{y - 34}"
            right = f"{x},{y - hgt} {x + 60},{y - 34 - hgt} {x + 60},{y - 34} {x},{y}"
            win = f'<rect class="{sid}-win" x="{x + 18}" y="{y - hgt + 6}" width="10" height="{max(8, hgt - 30)}" fill="{AMBER}" opacity=".55"/>'
            blocks.append((gx + gy, f'<g class="{sid}-b"><polygon points="{left}" fill="#141312"/><polygon points="{right}" fill="#1c1a18"/>'
                                    f'<polygon points="{top}" fill="#2a2724" stroke="{P3}" stroke-width="1"/>{win}</g>'))
    blocks.sort(key=lambda b: b[0])
    svg = f'<svg id="{sid}-art" class="abs" style="left:0;top:0" width="1920" height="1080">{"".join(b for _, b in blocks)}</svg>'
    build = (f"tl.fromTo('.{sid}-b', {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: .3, stagger: {{each: .003, from: 'center'}}}}, 0);"
             if p.get("instant") else
             f"tl.fromTo('.{sid}-b', {{opacity: 0, y: 30}}, {{opacity: {'.35' if p.get('soft') else '1'}, y: 0, duration: .8, stagger: {{each: .015, from: 'center'}}}}, .2);")
    js = [build,
          f"tl.fromTo('#{sid}-art', {{scale: 1}}, {{scale: 1.04, duration: D, ease: 'sine.inOut', transformOrigin: '50% 55%'}}, 0);"]
    if p.get("lightsout"):
        js.append(f"tl.to('.{sid}-win', {{opacity: 0, duration: .2, stagger: {{each: .06, from: 'random'}}}}, 1);")
        js.append(f"tl.to('.{sid}-b', {{opacity: 0, duration: 1.5}}, Math.max(2, D - 1.8));")
    return svg, "\n      ".join(js)


def _controller(sid):
    """A generic game controller (no maker's design or symbols), line-drawn, its buttons lighting in turn."""
    line = "rgba(236,230,218,.55)"
    body = ("M700 420 Q760 360 860 370 L1060 370 Q1160 360 1220 420 Q1300 520 1320 650 Q1335 760 1250 770 "
            "Q1190 775 1140 690 L1100 640 L820 640 L780 690 Q730 775 670 770 Q585 760 600 650 Q620 520 700 420 Z")
    btns = "".join(f'<circle class="{sid}-btn" cx="{1160 + dx}" cy="{485 + dy}" r="17" fill="#1d1b19" stroke="{line}" stroke-width="2"/>'
                   for dx, dy in ((0, -42), (42, 0), (0, 42), (-42, 0)))
    svg = f"""<svg id="{sid}-art" class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">
        <defs><linearGradient id="{sid}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#24221f"/><stop offset="1" stop-color="#121110"/></linearGradient>
        <radialGradient id="{sid}-sh" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#000" stop-opacity=".7"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient></defs>
        <ellipse cx="960" cy="800" rx="420" ry="46" fill="url(#{sid}-sh)"/>
        <path d="{body}" fill="url(#{sid}-g)" stroke="{line}" stroke-width="2.5"/>
        <path d="M742 462 h36 v-36 h36 v36 h36 v36 h-36 v36 h-36 v-36 h-36 Z" transform="translate(-20 20)" fill="#1d1b19" stroke="{line}" stroke-width="2"/>
        {btns}
        <rect x="905" y="462" width="40" height="16" rx="8" fill="none" stroke="{line}" stroke-width="2"/>
        <rect x="975" y="462" width="40" height="16" rx="8" fill="none" stroke="{line}" stroke-width="2"/>
        <circle cx="860" cy="575" r="40" fill="#151413" stroke="{line}" stroke-width="2"/><circle cx="860" cy="575" r="23" fill="#201e1c" stroke="{line}" stroke-width="1.5"/>
        <circle cx="1060" cy="575" r="40" fill="#151413" stroke="{line}" stroke-width="2"/><circle cx="1060" cy="575" r="23" fill="#201e1c" stroke="{line}" stroke-width="1.5"/>
        </svg>"""
    js = [f"tl.fromTo('#{sid}-art', {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 1.4, ease: 'power3.out'}}, .2);",
          f"tl.fromTo('#{sid}-art', {{scale: 1}}, {{scale: 1.05, duration: D, ease: 'sine.inOut', transformOrigin: '50% 55%'}}, 0);",
          f"tl.to('.{sid}-btn', {{fill: '{AMBER}', duration: .25, stagger: .7}}, 1.6);",
          f"tl.to('.{sid}-btn', {{fill: '#1d1b19', duration: .6, stagger: .7}}, 2.1);"]
    return svg, "\n      ".join(js)


def _book_to_screen(sid):
    """An open book whose light rises into a cinema screen: a story becoming picture. No title, no claim."""
    line = "rgba(236,230,218,.5)"
    rows = "".join(f'<line class="{sid}-row" x1="{x0}" y1="{y}" x2="{x1}" y2="{y + 8}" stroke="#6d665b" stroke-width="5" stroke-linecap="round"/>'
                   for k in range(7) for x0, x1, y in ((468 + k * 3, 640, 676 + k * 24), (690, 862 - k * 3, 684 + k * 24)))
    svg = f"""<svg id="{sid}-art" class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">
        <defs><linearGradient id="{sid}-beam-g" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#e6dccb" stop-opacity=".22"/><stop offset="1" stop-color="#e6dccb" stop-opacity="0"/></linearGradient>
        <radialGradient id="{sid}-scr-g" cx=".5" cy=".5" r=".65"><stop offset="0" stop-color="#e6dccb"/><stop offset="1" stop-color="#8e8473"/></radialGradient></defs>
        <polygon id="{sid}-beam" points="560,660 790,660 1660,560 1100,250" fill="url(#{sid}-beam-g)"/>
        <rect id="{sid}-scr" x="1100" y="250" width="560" height="310" fill="url(#{sid}-scr-g)" stroke="rgba(0,0,0,.6)" stroke-width="8"/>
        <path d="M440 650 Q560 625 665 660 L665 860 Q560 828 440 850 Z" fill="#d9cfbd" stroke="{line}" stroke-width="2"/>
        <path d="M890 650 Q770 625 665 660 L665 860 Q770 828 890 850 Z" fill="#cfc4b0" stroke="{line}" stroke-width="2"/>
        <path d="M430 855 Q560 835 665 868 Q770 835 900 855 L900 872 Q770 852 665 884 Q560 852 430 872 Z" fill="#2a2724"/>
        {rows}
        </svg>"""
    js = [f"tl.fromTo('#{sid}-art', {{opacity: 0}}, {{opacity: 1, duration: 1.2, ease: 'sine.out'}}, .2);",
          f"tl.fromTo('.{sid}-row', {{opacity: 0}}, {{opacity: 1, duration: .3, stagger: .08}}, .6);",
          f"tl.fromTo('#{sid}-beam', {{opacity: 0}}, {{opacity: 1, duration: 2.4, ease: 'sine.inOut'}}, 2.2);",
          f"tl.fromTo('#{sid}-scr', {{opacity: .08}}, {{opacity: 1, duration: 2.4, ease: 'sine.inOut'}}, 2.8);",
          f"tl.fromTo('#{sid}-art', {{scale: 1}}, {{scale: 1.04, duration: D, ease: 'sine.inOut', transformOrigin: '50% 55%'}}, 0);"]
    return svg, "\n      ".join(js)


def illus(sid, dur, p, ctx, xfade=0.5):
    kind = p.get("kind")
    if kind == "camcorder":
        art, js = _camcorder(sid, dur)
    elif kind in ("cinema", "tv", "monitor"):
        art, js = _screen_box(sid, kind, p)
    elif kind == "city":
        art, js = _city(sid, p)
    elif kind == "marquee":
        txt = p.get("text", [])
        art = (f'<div id="{sid}-art" class="abs" style="left:460px;top:270px;width:1000px;height:420px;border:2px solid {P3};'
               f'background:repeating-radial-gradient(circle at 12px 12px,rgba(226,169,72,.35) 0 3px,transparent 3px 24px) 0 0/24px 24px;padding:70px;text-align:center">'
               + "".join(f'<div style="{ROLE["heading"] if i == 0 else ROLE["date"]};margin-top:{0 if i == 0 else 22}px">{esc(t)}</div>' for i, t in enumerate(txt)) + "</div>")
        js = fade_in(f"#{sid}-art", .3, 1.2, 0)
    elif kind == "controller":
        art, js = _controller(sid)
    elif kind == "book-to-screen":
        art, js = _book_to_screen(sid)
    else:
        raise ValueError(f"illus: no drawing for kind {kind!r}")
    body = f"""{art}
      <div class="top"></div>
      {label(sid, p.get('label', 'ILLUSTRATION'))}"""
    return scene(sid, dur, "", body, "      " + js + "\n      " + label_js(sid, .5), xfade)


# ---------------------------------------------------------------- comparisons and chains

def _panel(sid, k, x, y, w, h, text, extra=""):
    return (f'<div id="{sid}-n{k}" class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:1px solid rgba(236,230,218,.22);'
            f'background:linear-gradient(180deg,#1b1a19,#121212);box-shadow:0 30px 70px rgba(0,0,0,.6);display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center;gap:16px">'
            f'<div style="font:500 42px/1.1 \'Oswald\',sans-serif;letter-spacing:.08em;text-transform:uppercase;color:{PAPER};text-align:center;padding:0 24px">{esc(text)}</div>{extra}</div>')


def flow(sid, dur, p, ctx, xfade=0.5):
    nodes = p["nodes"]
    n = len(nodes)
    w, gap = 440, 110
    total = n * w + (n - 1) * gap
    x0 = (1920 - total) / 2
    body, js = [light_beam(sid, 30, 112, .05)], []
    for k, t in enumerate(nodes):
        x = x0 + k * (w + gap)
        body.append(f'<div id="{sid}-i{k}" class="abs mono" style="left:{round(x)}px;top:385px;width:{w}px;text-align:center;font-size:28px;color:{AMBER};letter-spacing:.3em">{k + 1:02d}</div>')
        body.append(_panel(sid, k, round(x), 440, w, 200, t))
        js.append(fade_in(f"#{sid}-n{k}", .5 + k * 1.1, .9, 20))
        js.append(fade_in(f"#{sid}-i{k}", .7 + k * 1.1, .6, 0))
        if k:
            ax = round(x - gap + 14)
            body.append(f'<div id="{sid}-a{k}" class="abs" style="left:{ax}px;top:539px;width:{gap - 28}px;height:2px;background:{AMBER};transform-origin:0 50%"></div>'
                        f'<div id="{sid}-h{k}" class="abs" style="left:{ax + gap - 40}px;top:531px;width:0;height:0;border-left:14px solid {AMBER};border-top:9px solid transparent;border-bottom:9px solid transparent"></div>')
            js.append(f"tl.fromTo('#{sid}-a{k}', {{scaleX: 0}}, {{scaleX: 1, duration: .5, ease: 'power2.out'}}, {.1 + k * 1.1});")
            js.append(f"tl.fromTo('#{sid}-h{k}', {{opacity: 0}}, {{opacity: 1, duration: .2}}, {.5 + k * 1.1});")
    js.append(f"tl.to('#{sid}-n{n - 1}', {{borderColor: '{AMBER}', boxShadow: '0 0 40px rgba(226,169,72,.35), 0 30px 70px rgba(0,0,0,.6)', duration: .8}}, {.5 + n * 1.1});")
    js.append(f"tl.fromTo('#{sid}-beam', {{x: -160}}, {{x: 160, duration: D, ease: 'sine.inOut'}}, 0);")
    js.append(f"tl.fromTo('#{sid}-row', {{scale: 1.08}}, {{scale: 1, duration: D, ease: 'sine.out'}}, 0);")
    return scene(sid, dur, "", f'<div id="{sid}-row" class="abs" style="inset:0">' + "\n      ".join(body) + "</div>",
                 "\n".join("      " + j for j in js), xfade)


def compare(sid, dur, p, ctx, xfade=0.5):
    link = p.get("link", "none")
    body, js = [], []
    if p.get("items"):
        items = p["items"]
        for k, t in enumerate(items):
            body.append(_panel(sid, k, 192 + k * 540, 440, 456, 200, t))
            js.append(fade_in(f"#{sid}-n{k}", .5 + k * 1.2, .9, 20))
    elif link == "divider":
        body.append(f'<div id="{sid}-div" class="abs" style="left:959px;top:250px;width:2px;height:530px;background:{PAPER};transform-origin:50% 0"></div>')
        body.append(f'<div id="{sid}-L" class="abs" style="left:192px;top:490px;width:680px;text-align:right;{ROLE["heading"]}">{esc(p["left"])}</div>')
        body.append(f'<div id="{sid}-R" class="abs" style="left:1048px;top:490px;width:680px;{ROLE["heading"]}">{esc(p["right"])}</div>')
        body.append(f'<div id="{sid}-M" class="abs mono" style="left:660px;top:180px;width:600px;text-align:center;font-size:28px;color:{AMBER};letter-spacing:.4em;padding-left:.4em">{esc(p["middle"])}</div>')
        js += [f"tl.fromTo('#{sid}-div', {{scaleY: 0}}, {{scaleY: 1, duration: 1.2, ease: 'power2.inOut'}}, .3);",
               fade_in(f"#{sid}-L", 1.0), fade_in(f"#{sid}-R", 1.3), fade_in(f"#{sid}-M", 2.6, 1.4, 0)]
    else:
        notes = p.get("notes", ["", ""])
        for k, (t, x) in enumerate(((p["left"], 192), (p["right"], 1088))):
            extra = f'<div style="{ROLE["body"]};font-size:30px;text-align:center">{esc(notes[k])}</div>' if notes[k] else ""
            body.append(_panel(sid, k, x, 370, 640, 300, t, extra))
        js += [fade_in(f"#{sid}-n0", .5), fade_in(f"#{sid}-n1", 1.4)]
        if link == "incomplete":
            body.append(f'<div id="{sid}-ln" class="abs" style="left:832px;top:519px;width:150px;height:2px;background:{AMBER};transform-origin:0 50%"></div>')
            js.append(f"tl.fromTo('#{sid}-ln', {{scaleX: 0}}, {{scaleX: 1, duration: 1.6, ease: 'power2.out'}}, 2.4);")
        elif link == "right-unlit":
            js.append(f"tl.to('#{sid}-n1', {{opacity: .28, duration: .8}}, 2.6);")
            js.append(f"tl.to('#{sid}-n0', {{borderColor: '{AMBER}', duration: .6}}, 2.6);")
        elif link == "sequence":
            js.append(f"tl.to('#{sid}-n1', {{borderColor: '{AMBER}', duration: .6}}, 2.6);")
        elif link in ("scale", "balance"):
            body.append(f'<div id="{sid}-beamr" class="abs" style="left:412px;top:750px;width:1096px;height:2px;background:{PAPER};transform-origin:50% 50%"></div>'
                        f'<div class="abs" style="left:944px;top:752px;width:0;height:0;border-left:16px solid transparent;border-right:16px solid transparent;border-bottom:30px solid {PAPER}"></div>')
            js.append(f"tl.fromTo('#{sid}-beamr', {{rotation: {-3 if link == 'scale' else 0}}}, {{rotation: {3 if link == 'scale' else 0}, duration: 4, ease: 'sine.inOut', yoyo: true, repeat: 1}}, 1);")
        elif link == "overlap":
            js.append(f"tl.to('#{sid}-n1', {{x: -380, duration: 2.4, ease: 'sine.inOut'}}, 2.2);")
    js.append(f"tl.fromTo('#{sid}-row', {{scale: 1}}, {{scale: 1.02, duration: D, ease: 'sine.inOut'}}, 0);")
    return scene(sid, dur, "", f'<div id="{sid}-row" class="abs" style="inset:0">' + "\n      ".join(body) + "</div>",
                 "\n".join("      " + j for j in js), xfade)


def frames(sid, dur, p, ctx, xfade=0.5):
    n, lit = p.get("count", 4), p.get("lit", 3)
    body = [f'<div id="{sid}-f{k}" class="abs" style="left:{276 + k * 350}px;top:380px;width:320px;height:240px;border:2px solid {P3};background:#121110"></div>' for k in range(n)]
    body.append(f'<div class="abs" style="left:240px;top:350px;width:1440px;height:300px;background:repeating-linear-gradient(90deg,{P3} 0 14px,transparent 14px 34px) 0 0/100% 14px no-repeat,repeating-linear-gradient(90deg,{P3} 0 14px,transparent 14px 34px) 0 286px/100% 14px no-repeat"></div>')
    js = [fade_in(f"#{sid}-f{k}", .3 + k * .3, .6, 0) for k in range(n)]
    js += [f"tl.to('#{sid}-f{k}', {{background: 'rgba(236,222,190,.85)', duration: .5}}, {2 + k * .8});" for k in range(lit)]
    js.append(f"tl.fromTo('#{sid}-reel', {{scale: 1}}, {{scale: 1.05, duration: D, ease: 'sine.inOut'}}, 0);")
    return scene(sid, dur, "", f'<div id="{sid}-reel" class="abs" style="inset:0">' + "\n      ".join(body) + "</div>",
                 "\n".join("      " + j for j in js), xfade)


def folders(sid, dur, p, ctx, xfade=0.5):
    body = [f'<div id="{sid}-f{k}" class="abs" style="left:{252 + k * 290}px;top:400px;width:260px;height:300px;border:1px solid {P3};background:linear-gradient(180deg,#d9cdb4,#c4b597);padding:20px;box-shadow:0 30px 70px rgba(0,0,0,.6)">'
            f'<div style="font:500 30px/1.25 \'IBM Plex Mono\',monospace;color:#2a2620">{esc(c)}</div></div>' for k, c in enumerate(p["cases"])]
    js = [fade_in(f"#{sid}-f{k}", .3 + k * .3, .8, 20) for k in range(len(body))]
    js.append(f"tl.fromTo('#{sid}-row', {{scale: 1}}, {{scale: .94, duration: D, ease: 'sine.inOut'}}, 0);")
    js.append(f"tl.to('#{sid}-row', {{opacity: 0, duration: 1.6, ease: 'power2.in'}}, Math.max(2.5, D - 1.8));")
    return scene(sid, dur, "", f'<div id="{sid}-row" class="abs" style="inset:0">' + "\n      ".join(body) + "</div>",
                 "\n".join("      " + j for j in js), xfade)


def fragments(sid, dur, p, ctx, xfade=0.5):
    body = f'<div id="{sid}-word" class="abs cond" style="left:192px;top:470px;width:1536px;text-align:center;font-size:96px;font-weight:500;letter-spacing:.3em;color:{PAPER}">{esc(p.get("word", ""))}</div>'
    js = [fade_in(f"#{sid}-word", .5, 2, 0),
          f"tl.fromTo('#{sid}-word', {{scale: 1}}, {{scale: 1.06, duration: D, ease: 'sine.inOut'}}, 0);"]
    return scene(sid, dur, "", body, "\n".join("      " + j for j in js), xfade)


def matrix(sid, dur, p, ctx, xfade=0.5):
    rows, every = p["rows"], p.get("every", 6)
    body, js = [], []
    for k, (a, b) in enumerate(rows):
        y = 230 + k * 130
        body.append(f'<div id="{sid}-r{k}" class="abs" style="left:150px;top:{y}px;width:1620px;height:100px;border-bottom:1px solid {P3};display:flex;align-items:center">'
                    f'<div style="{ROLE["heading"]};font-size:40px;width:760px">{esc(a)}</div><div style="{ROLE["body"]}">{esc(b)}</div></div>')
        js.append(fade_in(f"#{sid}-r{k}", .5 + k * every, .9, 16))
    js.append(f"tl.fromTo('#{sid}-grid', {{scale: 1}}, {{scale: 1.025, duration: D, ease: 'sine.inOut', transformOrigin: '50% 40%'}}, 0);")
    return scene(sid, dur, "", f'<div id="{sid}-grid" class="abs" style="inset:0">' + "\n      ".join(body) + "</div>",
                 "\n".join("      " + j for j in js), xfade)


# ---------------------------------------------------------------- people and key art (supplied photographs)

def _cred_line(ctx, aid):
    return (ctx.license(aid).get("credit_line") or "").upper()


def _name_css(sid):
    return f"""
.{sid}-nk {{ font: 500 26px 'IBM Plex Mono', monospace; letter-spacing: .26em; color: {AMBER}; text-transform: uppercase; margin-bottom: 14px; }}
.{sid}-nt {{ font: 600 84px/1.04 'Oswald', sans-serif; letter-spacing: .03em; color: {PAPER}; text-transform: uppercase; white-space: nowrap;
  text-shadow: 0 2px 14px rgba(0,0,0,.55); }}
.{sid}-nt.mem {{ font-weight: 400; letter-spacing: .1em; }}
.{sid}-nr {{ width: 100%; max-width: 420px; height: 3px; background: {AMBER}; margin: 18px 0 16px; transform-origin: 0 50%; }}
.{sid}-nr.mem {{ height: 2px; background: rgba(236,230,218,.55); max-width: 260px; }}
.{sid}-nd {{ font: 400 28px/1.45 'IBM Plex Mono', monospace; letter-spacing: .12em; color: {P2}; text-transform: uppercase; white-space: nowrap;
  text-shadow: 0 1px 6px rgba(0,0,0,.6); }}"""


def _name_html(sid, k, n, x, y, w, mem):
    """A person's name as a motion title: kicker, the name (sized to its column), a rule, one detail line."""
    size = int(min(84, w / (0.56 * max(8, len(n["name"]))), 80 if mem else 84))
    return (f'<div id="{sid}-n{k}" class="abs" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px">'
            + (f'<div id="{sid}-n{k}k" class="{sid}-nk">{esc(n["kick"])}</div>' if n.get("kick") else "")
            + f'<div id="{sid}-n{k}t" class="{sid}-nt{" mem" if mem else ""}" style="font-size:{size}px">{esc(n["name"])}</div>'
            + f'<div id="{sid}-n{k}r" class="{sid}-nr{" mem" if mem else ""}"></div>'
            + "".join(f'<div id="{sid}-n{k}d{j}" class="{sid}-nd">{esc(d)}</div>' for j, d in enumerate(_lines(n.get("detail"))))
            + "</div>")


def _lines(v):
    return [] if not v else ([v] if isinstance(v, str) else list(v))


def _name_js(sid, k, n, at, mem):
    """The name is wiped on, left to right, as it slides into place; then the rule and the detail."""
    d = 1.7 if mem else 1.0
    js = []
    if n.get("kick"):
        js.append(f"tl.fromTo('#{sid}-n{k}k', {{opacity: 0, x: -14}}, {{opacity: 1, x: 0, duration: .6, ease: 'power3.out'}}, {max(0, at - .25):.3f});")
    js.append(f"tl.fromTo('#{sid}-n{k}t', {{opacity: 0, clipPath: 'inset(0% 100% 0% 0%)', x: {-18 if mem else -34}}}, "
              f"{{opacity: 1, clipPath: 'inset(0% 0% 0% 0%)', x: 0, duration: {d}, ease: 'power3.out'}}, {at:.3f});")
    js.append(f"tl.fromTo('#{sid}-n{k}r', {{scaleX: 0}}, {{scaleX: 1, duration: .9, ease: 'power2.inOut'}}, {at + .35:.3f});")
    for j, _ in enumerate(_lines(n.get("detail"))):
        js.append(f"tl.fromTo('#{sid}-n{k}d{j}', {{opacity: 0, x: -12}}, {{opacity: 1, x: 0, duration: .7, ease: 'power3.out'}}, {at + .65 + j * .25:.3f});")
    return js


def person(sid, dur, p, ctx, xfade=0.5):
    """Photographs of real people, uncut, as prints in a room lit by their own blurred enlargement, with each
    person's name written on as the narration says it. look N (victims: natural colour, softer title), A
    (defendants and investigative material). layout: right (one print, name at left), pair (two prints side
    by side, names beneath), left (the mirror of right), evidence (one print, callouts pointing at what the court
    record describes). Two people's photographs never dissolve into each other: give the second shot "cut": "hard"."""
    look, mem, layout = p.get("look", "A"), bool(p.get("memorial")), p.get("layout", "right")
    prints = p["prints"]
    rels = []
    for pr in prints:
        rel0 = ctx.asset(pr["src"])
        if not rel0:
            return placeholder(sid, dur, f"{pr['src']}: not supplied yet", p.get("label"), xfade)
        rels.append((rel0, graded(ctx, rel0, look, pr.get("crop"))))
    bd = backdrop(ctx, rels[0][0], look, prints[0].get("crop"))
    border = "#efe9df" if look == "N" else "#e3dccd"
    css = [_name_css(sid), f"#{sid}-bd {{ position: absolute; inset: -60px; background: url({bd}) center/cover; }}",
           f"#{sid}-room {{ position: absolute; inset: 0; background: radial-gradient(ellipse 70% 65% at 62% 48%, rgba(0,0,0,0) 30%, rgba(6,6,7,{.35 if look == 'N' else .6}) 100%); }}"]
    body = [f'<div id="{sid}-bd"></div><div id="{sid}-room"></div>']
    js = [f"tl.fromTo('#{sid}-bd', {{scale: 1.1}}, {{scale: 1.0, duration: D, ease: 'sine.out'}}, 0);"]
    boxes = []
    for k, (pr, (_, rel)) in enumerate(zip(prints, rels)):
        w, h = Image.open(os.path.join(ctx.chdir, rel)).size
        if layout == "pair":
            H = pr.get("h", 520); W = H * w / h
            gap = p.get("gap", 190)
            tot = sum(p2.get("h", 520) * Image.open(os.path.join(ctx.chdir, r2)).size[0] / Image.open(os.path.join(ctx.chdir, r2)).size[1]
                      for p2, (_, r2) in zip(prints, rels)) + gap * (len(prints) - 1)
            X = (1920 - tot) / 2 + sum(b[2] + gap for b in boxes); Y = 150
        else:
            H = pr.get("h", 720); W = H * w / h
            if W > 880:
                W = 880; H = W * h / w
            X = 150 if layout == "left" else 1920 - 150 - W
            Y = max(110, (1080 - H) / 2 - 40)
        rot = pr.get("rot", [-1.4, 1.2][k % 2] if layout == "pair" else (1.0 if layout == "left" else -1.0))
        boxes.append((X, Y, W, H))
        css.append(f"""#{sid}-p{k} {{ position: absolute; left: {X:.1f}px; top: {Y:.1f}px; width: {W:.1f}px; height: {H:.1f}px; transform: rotate({rot}deg);
  border: 12px solid {border}; box-shadow: 0 36px 80px rgba(0,0,0,.7), 0 3px 10px rgba(0,0,0,.45); box-sizing: content-box; }}""")
        body.append(f'<img id="{sid}-p{k}" src="{rel}" alt="">')
        n = pr.get("person")
        at = n.get("at", .9 + k * 1.3) if n else .9 + k * 1.3
        if k == 0 or at < 1.2:
            js.append(f"tl.fromTo('#{sid}-p{k}', {{y: 26, scale: .985}}, {{y: 0, scale: 1, duration: 1.4, ease: 'power3.out'}}, 0);")
        else:  # a later print arrives with its name
            js.append(f"tl.fromTo('#{sid}-p{k}', {{opacity: 0, y: 40, rotation: {rot - 3}}}, {{opacity: 1, y: 0, rotation: {rot}, duration: 1.1, ease: 'power3.out'}}, {max(0, at - .5):.3f});")
        js.append(f"tl.fromTo('#{sid}-p{k}', {{scale: 1}}, {{scale: 1.035, duration: D, ease: 'sine.inOut', immediateRender: false}}, {1.4 if k == 0 or at < 1.2 else at + .6:.3f});")
        if n:
            if layout == "pair":
                nx, ny, nw = X, Y + H + 40, max(W + 120, 560)
            elif layout == "left":
                nx = X + W + 24 + 110; nw = 1770 - nx
                ny = 430 if not n.get("kick") else 400
            else:
                nx, nw = 150, X - 150 - 90
                ny = 430 if not n.get("kick") else 400
            body.append(_name_html(sid, k, n, nx, ny, nw, mem))
            js += _name_js(sid, k, n, at, mem)
    for c, co in enumerate(p.get("callouts", [])):  # evidence: point at a detail of print 0, coordinates in its pixels
        X, Y, W, H = boxes[0]
        w, h = Image.open(os.path.join(ctx.chdir, rels[0][1])).size
        px, py = X + 12 + co["pt"][0] * W / w, Y + 12 + co["pt"][1] * H / h
        tx = 760
        ln = px - tx - 24
        body.append(f'<div id="{sid}-c{c}" class="abs" style="left:{tx - 560}px;top:{py - 22:.0f}px;width:560px;text-align:right;'
                    f'font:500 30px \'IBM Plex Mono\',monospace;letter-spacing:.14em;color:{PAPER};text-shadow:0 1px 6px rgba(0,0,0,.7)">{esc(co["t"])}</div>'
                    f'<div id="{sid}-c{c}l" class="abs" style="left:{tx + 24}px;top:{py - 1:.0f}px;width:{ln:.0f}px;height:2px;background:{AMBER};transform-origin:0 50%"></div>'
                    f'<div id="{sid}-c{c}d" class="abs" style="left:{px - 9:.0f}px;top:{py - 9:.0f}px;width:18px;height:18px;border-radius:50%;border:2px solid {AMBER};box-sizing:border-box"></div>')
        a = co.get("at", 1.6 + c * 1.4)
        js += [fade_in(f"#{sid}-c{c}", a, .6, 0),
               f"tl.fromTo('#{sid}-c{c}l', {{scaleX: 0}}, {{scaleX: 1, duration: .7, ease: 'power2.inOut'}}, {a + .2:.3f});",
               f"tl.fromTo('#{sid}-c{c}d', {{scale: 0, opacity: 0}}, {{scale: 1, opacity: 1, duration: .4, ease: 'back.out(2)'}}, {a + .85:.3f});"]
    lbl = p.get("label", "")
    body.append(f'<div class="top photo"></div>{label(sid, lbl, kick=p.get("kick"), big=bool(p.get("big")))}')
    cr = " · ".join(x for x in dict.fromkeys(_cred_line(ctx, pr["src"]) for pr in prints) if x)
    if cr:
        body.append(f'<div id="{sid}-cr" class="cred" data-layout-ignore>{esc(cr)}</div>')
        js.append(fade_in(f"#{sid}-cr", .9, .6, 0))
    if lbl or p.get("kick"):
        js.append(label_js(sid, .5))
    if p.get("fadeout"):
        js.append(f"tl.to('#{sid}-w', {{opacity: 0, duration: 2.4, ease: 'sine.inOut'}}, Math.max(1, D - 2.8));")
    return scene(sid, dur, "\n".join(css), "\n      ".join(body), "\n".join("      " + j for j in js), xfade)


def poster(sid, dur, p, ctx, xfade=0.5):
    """Key art of a film, series or game (fiction), in the darker cinematic grade. fit poster: the poster as a
    print at right with the work's title, year and maker written on at left; fit wide: landscape artwork
    full frame behind the same text."""
    rel0 = ctx.asset(p["src"])
    if not rel0:
        return placeholder(sid, dur, f"{p['src']}: not supplied yet", p.get("label"), xfade)
    rel = graded(ctx, rel0, "C", p.get("crop"))
    w, h = Image.open(os.path.join(ctx.chdir, rel)).size
    fit = p.get("fit", "poster")
    css = [f"#{sid}-col {{ position: absolute; display: flex; flex-direction: column; gap: 22px; }}",
           f"#{sid}-col > div {{ text-wrap: balance; }}"]
    js = []
    if fit == "wide":
        k = max(1920 / w, 1080 / h) * 1.02
        W, H = w * k, h * k
        top = 0 if p.get("anchor", "top") == "top" else (1080 - H) / 2  # artwork logos sit at the top: never crop them
        css.append(f"#{sid}-art {{ position: absolute; left: {(1920 - W) / 2:.1f}px; top: {top:.1f}px; width: {W:.1f}px; height: {H:.1f}px; transform-origin: 40% 0%; }}")
        css.append(f"#{sid}-shade {{ position: absolute; inset: 0; background: linear-gradient(90deg, rgba(8,9,10,.9) 0, rgba(8,9,10,.72) 34%, rgba(8,9,10,.12) 70%, rgba(8,9,10,0) 100%); }}")
        body = [f'<img id="{sid}-art" src="{rel}" alt=""><div id="{sid}-shade"></div>']
        js.append(f"tl.fromTo('#{sid}-art', {{scale: 1, x: 0}}, {{scale: 1.06, x: -30, duration: D, ease: 'sine.inOut'}}, 0);")
        colx, colw = 150, 980
    else:
        bd = backdrop(ctx, rel0, "C", p.get("crop"))
        H = p.get("h", 800); W = H * w / h
        X, Y = 1920 - 170 - W, (1080 - H) / 2 - 30
        css.append(f"#{sid}-bd {{ position: absolute; inset: -60px; background: url({bd}) center/cover; }}")
        css.append(f"""#{sid}-art {{ position: absolute; left: {X:.1f}px; top: {Y:.1f}px; width: {W:.1f}px; height: {H:.1f}px;
  box-shadow: 0 50px 110px rgba(0,0,0,.8), 0 0 0 1px rgba(236,230,218,.08); }}""")
        body = [f'<div id="{sid}-bd"></div>', light_beam(sid, 30, 108, .06), f'<img id="{sid}-art" src="{rel}" alt="">']
        js += [f"tl.fromTo('#{sid}-bd', {{scale: 1.1}}, {{scale: 1, duration: D, ease: 'sine.out'}}, 0);",
               f"tl.fromTo('#{sid}-beam', {{x: -160, opacity: 0}}, {{x: 100, opacity: 1, duration: D, ease: 'sine.inOut'}}, 0);",
               f"tl.fromTo('#{sid}-art', {{opacity: 0, y: 40, scale: .97}}, {{opacity: 1, y: 0, scale: 1, duration: 1.3, ease: 'power3.out'}}, .15);",
               f"tl.fromTo('#{sid}-art', {{scale: 1}}, {{scale: 1.03, duration: Math.max(1, D - 1.5), ease: 'sine.inOut', immediateRender: false}}, 1.45);"]
        colx, colw = 150, X - 150 - 110
    css.append(f"#{sid}-col {{ left: {colx}px; top: 0; height: 1080px; width: {colw:.0f}px; justify-content: center; }}")
    items = []
    for i, ln in enumerate(p.get("lines", [])):
        role = ln.get("role", "body")
        style = ROLE.get(role, ROLE["body"])
        if role == "heading":
            longest = max(len(x) for x in ln["t"].split())
            size = int(min(150, colw / (0.56 * max(6, longest))))
            style = f"font: 700 {size}px/.94 'Oswald', sans-serif; text-transform: uppercase; color: #efe8dc; text-shadow: 0 4px 30px rgba(0,0,0,.6);"
        items.append(f'<div id="{sid}-l{i}" style="{style}">{esc(ln["t"])}</div>')
        at = ln.get("at", .5 + i * .35)
        if role == "heading":
            js.append(f"tl.fromTo('#{sid}-l{i}', {{opacity: 0, clipPath: 'inset(0% 100% 0% 0%)', x: -40}}, "
                      f"{{opacity: 1, clipPath: 'inset(0% 0% 0% 0%)', x: 0, duration: 1.2, ease: 'power3.out'}}, {at:.3f});")
        else:
            js.append(fade_in(f"#{sid}-l{i}", at, .9, 20))
    body.append(f'<div id="{sid}-col">{"".join(items)}</div>')
    body.append(f'<div class="top"></div>{label(sid, p.get("label", ""), kick=p.get("kick"))}')
    if p.get("label") or p.get("kick"):
        js.append(label_js(sid, .5))
    cr = _cred_line(ctx, p["src"])
    if cr:
        body.append(f'<div id="{sid}-cr" class="cred" data-layout-ignore>{esc(cr)}</div>')
        js.append(fade_in(f"#{sid}-cr", .9, .6, 0))
    return scene(sid, dur, "\n".join(css), "\n      ".join(body), "\n".join("      " + j for j in js), xfade)


# ---------------------------------------------------------------- the cold open (Prologue, first seconds)

def _hook_words(sid, text, hi):
    """Words as spans, so they can be revealed one by one; words containing any of `hi` are amber."""
    out = []
    for i, w in enumerate(text.split()):
        amber = any(h.lower() in w.lower() for h in hi)
        out.append(f'<span id="{sid}-w{i}" class="{sid}-wd"{" style=" + chr(34) + "color:" + AMBER + chr(34) if amber else ""}>{esc(w)}</span>')
    return " ".join(out), len(text.split())


def hook(sid, dur, p, ctx, xfade=0):
    """The cold open, before the narration: words from the court record, then the five works and the five
    places, then a promise. No voice reads a real person's words: quotes are text, attributed on screen.
      kind quote   : p.quote (verbatim), p.hi (words in amber), p.kick (above), p.attr (lines below)
      kind montage : p.items [{src, place, year, work?}], hard cuts, p.each seconds apiece (the key art carries
                     its own title; a "work" line is only for art that does not)
      kind card    : p.lines [{t, amber?}]"""
    kind = p["kind"]
    css, body, js = [], [], []
    if kind == "quote":
        words, n = _hook_words(sid, p["quote"], p.get("hi", []))
        size = p.get("size", 118)
        css.append(f"""#{sid}-col {{ position: absolute; left: 196px; top: 0; width: 1540px; height: 1080px; display: flex; flex-direction: column; justify-content: center; transform-origin: 0 50%; }}
#{sid}-k {{ font: 500 28px 'IBM Plex Mono', monospace; letter-spacing: .26em; color: {AMBER}; text-transform: uppercase; margin-bottom: 34px; }}
#{sid}-q {{ position: relative; font: 700 {size}px/1.02 'Oswald', sans-serif; text-transform: uppercase; color: #efe8dc; text-wrap: balance;
  text-shadow: 0 4px 30px rgba(0,0,0,.6); }}
#{sid}-qm {{ position: absolute; left: -84px; top: -14px; font: 700 {int(size * 1.5)}px/1 'Oswald', sans-serif; color: {AMBER}; }}
.{sid}-wd {{ display: inline-block; }}
#{sid}-r {{ width: 420px; height: 3px; background: {AMBER}; margin: 40px 0 22px; transform-origin: 0 50%; }}
.{sid}-a {{ font: 400 28px/1.5 'IBM Plex Mono', monospace; letter-spacing: .12em; color: {P2}; text-transform: uppercase; }}""")
        body.append(light_beam(sid, 30, 108, .06))
        attr = "".join(f'<div id="{sid}-a{j}" class="{sid}-a">{esc(a)}</div>' for j, a in enumerate(_lines(p.get("attr"))))
        body.append(f'<div id="{sid}-col"><div id="{sid}-k">{esc(p.get("kick", ""))}</div>'
                    f'<div id="{sid}-q"><span id="{sid}-qm">&ldquo;</span>{words}</div><div id="{sid}-r"></div>{attr}</div>')
        t0, step = p.get("at", .35), p.get("step", .11)
        js += [f"tl.fromTo('#{sid}-beam', {{x: -160, opacity: 0}}, {{x: 100, opacity: 1, duration: D, ease: 'sine.inOut'}}, 0);",
               f"tl.fromTo('#{sid}-k', {{opacity: 0, x: -14}}, {{opacity: 1, x: 0, duration: .5, ease: 'power3.out'}}, {max(0, t0 - .25):.3f});",
               f"tl.fromTo('#{sid}-qm', {{opacity: 0, scale: .6}}, {{opacity: 1, scale: 1, duration: .5, ease: 'back.out(2)'}}, {t0:.3f});",
               f"tl.fromTo('.{sid}-wd', {{opacity: 0, y: 34}}, {{opacity: 1, y: 0, duration: .38, ease: 'power3.out', stagger: {step}}}, {t0 + .1:.3f});"]
        t1 = t0 + .1 + n * step + .2
        js.append(f"tl.fromTo('#{sid}-r', {{scaleX: 0}}, {{scaleX: 1, duration: .7, ease: 'power2.inOut'}}, {t1:.3f});")
        for j, _ in enumerate(_lines(p.get("attr"))):
            js.append(f"tl.fromTo('#{sid}-a{j}', {{opacity: 0, x: -12}}, {{opacity: 1, x: 0, duration: .55, ease: 'power3.out'}}, {t1 + .25 + j * .2:.3f});")
        js.append(f"tl.fromTo('#{sid}-col', {{scale: 1}}, {{scale: 1.04, duration: D, ease: 'sine.inOut'}}, 0);")
    elif kind == "montage":
        each = p.get("each", .86)
        for i, it in enumerate(p["items"]):
            rel0 = ctx.asset(it["src"])
            rel = graded(ctx, rel0, "C", it.get("crop"))
            w, h = Image.open(os.path.join(ctx.chdir, rel)).size
            g = f"{sid}-g{i}"
            if w / h > 1.2:  # landscape artwork: full frame, anchored at the top, shaded at left for the words
                k = max(1920 / w, 1080 / h) * 1.04
                W, H = w * k, h * k
                css.append(f"#{g}-art {{ position: absolute; left: {(1920 - W) / 2:.1f}px; top: 0; width: {W:.1f}px; height: {H:.1f}px; transform-origin: 60% 0%; }}")
                css.append(f"#{g}-sh {{ position: absolute; inset: 0; background: linear-gradient(90deg, rgba(8,9,10,.92) 0, rgba(8,9,10,.74) 36%, rgba(8,9,10,.1) 72%, rgba(8,9,10,0) 100%); }}")
                inner = f'<img id="{g}-art" src="{rel}" alt=""><div id="{g}-sh"></div>'
                colw = 900
            else:  # a poster: a print at right on its own blurred enlargement
                bd = backdrop(ctx, rel0, "C", it.get("crop"))
                H = 880; W = H * w / h
                X, Y = 1920 - 150 - W, (1080 - H) / 2
                css.append(f"#{g}-bd {{ position: absolute; inset: -60px; background: url({bd}) center/cover; }}")
                css.append(f"""#{g}-art {{ position: absolute; left: {X:.1f}px; top: {Y:.1f}px; width: {W:.1f}px; height: {H:.1f}px;
  box-shadow: 0 50px 110px rgba(0,0,0,.8), 0 0 0 1px rgba(236,230,218,.08); }}""")
                inner = f'<div id="{g}-bd"></div><img id="{g}-art" src="{rel}" alt="">'
                colw = X - 150 - 90
            big = max(len(it["place"]), len(str(it["year"])))
            size = int(min(150, colw / (0.55 * max(6, big))))
            css.append(f"#{g}-col {{ position: absolute; left: 150px; top: 0; width: {colw:.0f}px; height: 1080px; display: flex; flex-direction: column; justify-content: center; }}")
            cr = _cred_line(ctx, it["src"])
            body.append(f'<div id="{g}" class="abs" style="inset:0;opacity:0">{inner}<div id="{g}-col">'
                        + (f'<div id="{g}-k" style="font: 500 30px \'IBM Plex Mono\', monospace; letter-spacing: .2em; color: {P2}; text-transform: uppercase; margin-bottom: 26px">{esc(it["work"])}</div>' if it.get("work") else "") +
                        f'<div id="{g}-p" style="font: 700 {size}px/.94 \'Oswald\', sans-serif; text-transform: uppercase; color: #efe8dc; text-shadow: 0 4px 30px rgba(0,0,0,.6)">{esc(it["place"])}</div>'
                        f'<div id="{g}-y" style="font: 700 {size}px/.94 \'Oswald\', sans-serif; color: {AMBER}; margin-top: 6px; text-shadow: 0 4px 30px rgba(0,0,0,.6)">{esc(it["year"])}</div>'
                        f'</div>' + (f'<div class="cred" data-layout-ignore>{esc(cr)}</div>' if cr else "") + '</div>')
            a = round(i * each, 3)
            js.append(f"tl.set('#{g}', {{opacity: 1}}, {a});")
            if i + 1 < len(p["items"]):
                js.append(f"tl.set('#{g}', {{opacity: 0}}, {round(a + each, 3)});")
            js.append(f"tl.fromTo('#{g}-art', {{scale: 1.07}}, {{scale: 1, duration: {each + .3:.2f}, ease: 'power2.out'}}, {a});")
            js.append(f"tl.fromTo(['#{g}-p', '#{g}-y'], {{x: -36}}, {{x: 0, duration: .5, ease: 'power3.out'}}, {a});")
    else:  # card
        css.append(f"#{sid}-col {{ position: absolute; left: 192px; top: 0; width: 1536px; height: 1080px; display: flex; flex-direction: column; justify-content: center; align-items: center; gap: 10px; }}")
        body.append(light_beam(sid, 34, 112, .07))
        items = []
        for i, ln in enumerate(p["lines"]):
            items.append(f'<div id="{sid}-l{i}" style="font: 700 {ln.get("size", 150)}px/.98 \'Oswald\', sans-serif; text-transform: uppercase; '
                         f'color: {AMBER if ln.get("amber") else "#efe8dc"}; text-shadow: 0 4px 30px rgba(0,0,0,.6)">{esc(ln["t"])}</div>')
            js.append(f"tl.fromTo('#{sid}-l{i}', {{opacity: 0, clipPath: 'inset(0% 100% 0% 0%)', x: -30}}, "
                      f"{{opacity: 1, clipPath: 'inset(0% 0% 0% 0%)', x: 0, duration: .55, ease: 'power3.out'}}, {ln.get('at', .05 + i * .35):.3f});")
        body.append(f'<div id="{sid}-col">{"".join(items)}</div>')
        js.append(f"tl.fromTo('#{sid}-beam', {{x: -200, opacity: 0}}, {{x: 120, opacity: 1, duration: D, ease: 'sine.inOut'}}, 0);")
        js.append(f"tl.fromTo('#{sid}-col', {{scale: 1}}, {{scale: 1.05, duration: D, ease: 'sine.out'}}, 0);")
    return scene(sid, dur, "\n".join(css), "\n      ".join(body), "\n".join("      " + j for j in js), xfade)
