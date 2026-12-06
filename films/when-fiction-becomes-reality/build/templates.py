"""Shot templates for When Fiction Becomes Reality. One function per "tpl" in the shot lists.

Each function returns a HyperFrames scene file (everything inside <template>) for one shot:
    fn(sid, dur, p, ctx, xfade) -> str
sid is the shot id (also the scene's composition id), dur its length in seconds, p its parameters from
the shot list, ctx the build context (tools/build_chapter.py: Ctx) and xfade the dissolve-in length.
Values follow SPEC.md; change both together.
"""

import html
import json
import os
from string import Template

from PIL import Image

OBS, CHAR, PAPER, RED = "#090c0e", "#282d2f", "#e4e0d7", "#a9544d"
P2, P3 = "rgba(228,224,215,.62)", "rgba(228,224,215,.18)"
MASK = "#15191b"
ROMAN = {"01": "I", "02": "II", "03": "III", "04": "IV", "05": "V"}

BASE_CSS = Template("""
#root { position: absolute; inset: 0; overflow: hidden; }
.w { position: absolute; inset: 0; background: $OBS; overflow: hidden; }
.abs { position: absolute; }
.lbl { position: absolute; left: 192px; top: 918px; font: 400 28px 'IBM Plex Mono', monospace; letter-spacing: .06em;
       color: $P2; text-transform: uppercase; white-space: nowrap; }
.cred { position: absolute; right: 192px; top: 872px; font: 400 18px 'IBM Plex Mono', monospace; letter-spacing: .05em;
        color: rgba(228,224,215,.42); text-align: right; white-space: nowrap; }
.band { position: absolute; left: 0; right: 0; bottom: 0; height: 300px;
        background: linear-gradient(180deg, rgba(9,12,14,0), rgba(9,12,14,.88) 70%); }
.mono { font-family: 'IBM Plex Mono', monospace; text-transform: uppercase; letter-spacing: .08em; }
.sans { font-family: 'Inter', sans-serif; }
.serif { font-family: 'Playfair Display', serif; }
""").substitute(OBS=OBS, P2=P2)


def esc(s):
    return html.escape(str(s), quote=True)


def scene(sid, dur, css, body, js, xfade=0.5, bg=True):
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


def placeholder(sid, dur, what, label, xfade):
    body = f"""
      <div id="{sid}-ph" class="abs mono" style="left:192px;top:470px;width:1536px;text-align:center;font-size:26px;color:{P2}">
        PENDING ASSET<br><span style="font-size:28px;color:{P2}">{esc(what)}</span></div>
      <div id="{sid}-lbl" class="lbl">{esc(label or '')}</div>"""
    js = fade_in(f"#{sid}-ph", 0.2, 0.6, 0) + f"\n      tl.fromTo('#{sid}-ph', {{scale: 1}}, {{scale: 1.04, duration: D, ease: 'sine.inOut'}}, 0);"
    return scene(sid, dur, "", body, js, xfade)


# ---------------------------------------------------------------- film-wide overlay

def fx(sid, dur, p, ctx, xfade=0):
    rel = "assets/fx/grain.png"
    path = os.path.join(ctx.chdir, rel)
    if not os.path.exists(path):
        import numpy as np
        os.makedirs(os.path.dirname(path), exist_ok=True)
        rng = np.random.default_rng(7)
        n = np.clip(128 + rng.normal(0, 46, (256, 256)), 0, 255).astype("uint8")
        Image.fromarray(n, "L").save(path)
    steps = max(1, int(dur * 12))
    css = f"""
#{sid}-v {{ position: absolute; inset: 0; background: radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,.38) 100%); }}
#{sid}-g {{ position: absolute; inset: 0; background-image: url({rel}); background-size: 256px 256px; opacity: .07; mix-blend-mode: overlay; }}
"""
    body = f'      <div id="{sid}-v"></div>\n      <div id="{sid}-g"></div>'
    js = (f"tl.fromTo('#{sid}-g', {{backgroundPosition: '0px 0px'}}, {{backgroundPosition: '{-steps * 97}px {-steps * 61}px', "
          f"duration: D, ease: 'steps({steps})'}}, 0);")
    return scene(sid, dur, css, body, js, 0, bg=False)


# ---------------------------------------------------------------- MG05 chapter card

def _motif(sid, motif, dur):
    if motif == "filmstrip":
        css = f"""
.{sid}-strip {{ position: absolute; top: -1200px; width: 132px; height: 3600px; opacity: .2;
  background: repeating-linear-gradient(180deg, transparent 0 10px, {PAPER} 10px 34px, transparent 34px 52px) 10px 0 / 18px 100% no-repeat,
              repeating-linear-gradient(180deg, transparent 0 10px, {PAPER} 10px 34px, transparent 34px 52px) 104px 0 / 18px 100% no-repeat,
              repeating-linear-gradient(180deg, {P3} 0 2px, transparent 2px 180px) 36px 0 / 60px 100% no-repeat; }}"""
        body = (f'<div id="{sid}-s1" class="{sid}-strip" style="left:40px"></div>'
                f'<div id="{sid}-s2" class="{sid}-strip" style="left:1748px"></div>')
        js = (f"tl.fromTo('#{sid}-s1', {{y: 0}}, {{y: 720, duration: D, ease: 'none'}}, 0);"
              f"tl.fromTo('#{sid}-s2', {{y: 720}}, {{y: 0, duration: D, ease: 'none'}}, 0);")
    elif motif == "doclayers":
        css = f""".{sid}-pg {{ position: absolute; width: 520px; height: 672px; background:
  repeating-linear-gradient(180deg, transparent 0 22px, rgba(9,12,14,.5) 22px 26px) 60px 90px / 400px 480px no-repeat, {PAPER}; opacity: .07; }}"""
        body = "".join(f'<div id="{sid}-pg{i}" class="{sid}-pg" style="left:{1080 + i * 120}px;top:{150 + i * 60}px"></div>' for i in range(3))
        js = "".join(f"tl.fromTo('#{sid}-pg{i}', {{x: {40 * (i + 1)}, opacity: 0}}, {{x: 0, opacity: .07, duration: 3, ease: 'sine.out'}}, {1 + i * .4});" for i in range(3))
    elif motif == "pixelgrid":
        cells = "".join(f'<div class="{sid}-px" style="left:{1100 + (i % 12) * 44}px;top:{220 + (i // 12) * 44}px"></div>' for i in range(12 * 14))
        css = f""".{sid}-px {{ position: absolute; width: 36px; height: 36px; background: {PAPER}; opacity: 0; }}
#{sid}-doc {{ position: absolute; left: 1100px; top: 220px; width: 520px; height: 612px; border: 2px solid {P3}; opacity: 0;
  background: repeating-linear-gradient(180deg, transparent 0 30px, {P3} 30px 32px) 40px 60px / 440px 500px no-repeat; }}"""
        body = f'<div id="{sid}-grid">{cells}</div><div id="{sid}-doc"></div>'
        js = (f"tl.fromTo('.{sid}-px', {{opacity: 0}}, {{opacity: .09, duration: .4, stagger: {{each: .012, from: 'random'}}}}, 1);"
              f"tl.to('.{sid}-px', {{opacity: 0, duration: 1, stagger: {{each: .006, from: 'center'}}}}, 4.2);"
              f"tl.fromTo('#{sid}-doc', {{opacity: 0}}, {{opacity: 1, duration: 1.4}}, 4.6);")
    elif motif == "streetgrid":
        lines = "".join(f'<line x1="{-400 + i * 90}" y1="-200" x2="{-400 + i * 90 + 600}" y2="1300"/>' for i in range(30))
        lines += "".join(f'<line x1="-400" y1="{-200 + i * 120}" x2="2400" y2="{-200 + i * 120 - 1500}"/>' for i in range(30))
        css = f"#{sid}-grid line {{ stroke: {P3}; stroke-width: 1; }}"
        body = f'<svg id="{sid}-grid" class="abs" width="1920" height="1080" style="left:0;top:0;opacity:0">{lines}</svg>'
        js = f"tl.fromTo('#{sid}-grid', {{opacity: 0, scale: 1.08}}, {{opacity: .5, scale: 1, duration: 5, ease: 'sine.out'}}, .8);"
    else:  # columns
        cols = "".join(f'<div class="{sid}-col" style="left:{1040 + c * 150}px;top:{200 + (c % 2) * 40}px;height:{560 - (c % 3) * 80}px"></div>' for c in range(5))
        tvs = "".join(f'<div class="{sid}-tv" style="left:{1180 + k * 160}px;top:{300 + k * 110}px"></div>' for k in range(2))
        css = f""".{sid}-col {{ position: absolute; width: 120px; opacity: .08;
  background: repeating-linear-gradient(180deg, {PAPER} 0 6px, transparent 6px 16px); }}
.{sid}-tv {{ position: absolute; width: 360px; height: 270px; border: 2px solid {P3}; border-radius: 18px; }}"""
        body = cols + tvs
        js = (f"tl.fromTo('.{sid}-col', {{opacity: 0, y: 40}}, {{opacity: .08, y: 0, duration: 2, stagger: .2}}, .8);"
              f"tl.fromTo('.{sid}-tv', {{opacity: 0}}, {{opacity: 1, duration: 1.5, stagger: .4}}, 1.6);")
    return css, body, js


def card(sid, dur, p, ctx, xfade=0.5):
    mcss, mbody, mjs = _motif(sid, p.get("motif", "filmstrip"), dur)
    css = f"""
#{sid}-w {{ background: radial-gradient(ellipse 80% 70% at 60% 50%, #13171a 0%, {OBS} 70%); }}
#{sid}-num {{ position: absolute; right: 120px; top: 150px; font: 900 620px/1 'Inter', sans-serif; color: {PAPER};
  letter-spacing: -.04em; opacity: 0; }}
#{sid}-txt {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 192px 540px; }}
#{sid}-chap {{ position: absolute; left: 192px; top: 352px; font: 400 28px 'IBM Plex Mono', monospace; letter-spacing: .6em; color: {P2}; }}
#{sid}-title {{ position: absolute; left: 186px; top: 392px; font: 400 132px/1.1 'Playfair Display', serif; color: {PAPER};
  white-space: nowrap; clip-path: inset(0 100% 0 0); }}
#{sid}-sub {{ position: absolute; left: 192px; top: 560px; font: 400 40px 'Inter', sans-serif; color: {P2}; }}
#{sid}-place {{ position: absolute; left: 192px; top: 640px; font: 400 28px 'IBM Plex Mono', monospace; letter-spacing: .14em; color: {RED}; }}
{mcss}"""
    body = f"""
      {mbody}
      <div id="{sid}-num">{esc(p['num'])}</div>
      <div id="{sid}-txt">
        <div id="{sid}-chap">{esc(p['chapter'])}</div>
        <div id="{sid}-title">{esc(p['title'])}</div>
        <div id="{sid}-sub">{esc(p['sub'])}</div>
        <div id="{sid}-place">{esc(p['place'])}</div>
      </div>"""
    js = f"""
      {mjs}
      tl.fromTo('#{sid}-num', {{opacity: 0, y: 40}}, {{opacity: .12, y: 0, duration: 1.5, ease: 'sine.out'}}, 1.5);
      tl.fromTo('#{sid}-chap', {{opacity: 0, x: -14}}, {{opacity: 1, x: 0, duration: 1, ease: 'power3.out'}}, 3);
      tl.fromTo('#{sid}-title', {{clipPath: 'inset(0 100% 0 0)'}}, {{clipPath: 'inset(0 0% 0 0)', duration: 1.5, ease: 'power3.inOut'}}, 4);
      {fade_in(f'#{sid}-sub', 5.5)}
      {fade_in(f'#{sid}-place', 5.8)}
      tl.fromTo('#{sid}-txt', {{scale: 1}}, {{scale: 1.03, duration: D - 5.5, ease: 'sine.inOut'}}, 5.5);
      tl.to('#{sid}-w', {{opacity: 0, duration: 1.4, ease: 'power2.in'}}, Math.max(7.5, D - 1.5));"""
    return scene(sid, dur, css, body, js, xfade=1.5 if xfade else 0)


# ---------------------------------------------------------------- MG02 court pages

FOCUS_Y = 470     # where a lit passage sits on screen: clear of the label band
MAX_LIT_H = 520   # tallest lit area held in one framing (px); lights further apart get a pan between them
PAN = 1.4         # seconds for the camera to travel between two lit passages


def _union(rects):
    return (min(r[0] for r in rects), min(r[1] for r in rects),
            max(r[0] + r[2] for r in rects), max(r[1] + r[3] for r in rects))


def _framing(rects, aspect):
    """Page width (px) and focal point (page fractions) that frame these rects."""
    x0, y0, x1, y1 = _union(rects)
    pw = 1920 / min(0.95, max(0.5, (x1 - x0) * 1.5))
    pw = max(1300, min(2700, pw))
    if (y1 - y0) * pw / aspect > MAX_LIT_H:
        pw = max(1300, MAX_LIT_H * aspect / (y1 - y0))
    return pw, (x0 + x1) / 2, (y0 + y1) / 2


def doc(sid, dur, p, ctx, xfade=0.5):
    """A court page. Lights are phrases on the page ("light": ["...", {"t": "...", "at": <cue>}]).
    isolate: everything but the lights is covered from the first frame (pages with violent detail);
    highlight: the rest of the page dims; reading: a light dim; sweep: the page is lit left to right."""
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
    starts = []
    for gi, g in enumerate(groups):
        given = [lights[k]["at"] for k in g[3] if isinstance(lights[k].get("at"), (int, float))]
        starts.append(0.0 if gi == 0 else max(starts[-1] + PAN + 1, min(given) if given else dur * gi / len(groups)))

    def pose(g, push):
        k = g[0] / pw0 * push
        return f"x: {960 - k * g[1] * pw0:.1f}, y: {FOCUS_Y - k * g[2] * ph0:.1f}, scale: {k:.4f}"

    pad_x, pad_y = 0.006, 0.0045
    holes = "".join(f"M{r[0] - pad_x:.4f} {r[1] - pad_y:.4f}h{r[2] + 2 * pad_x:.4f}v{r[3] + 2 * pad_y:.4f}h{-(r[2] + 2 * pad_x):.4f}Z" for r in allr)
    rules, rule_js = [], []
    for k, x in enumerate(lights):
        gi = next(i for i, g in enumerate(groups) if k in g[3])
        t0 = starts[gi] + (PAN if gi else 0) + .7
        for j, r in enumerate(R[x["t"]]):
            rid = f"{sid}-r{k}-{j}"
            rules.append(f'<div id="{rid}" class="abs" style="left:{r[0] * pw0:.1f}px;top:{(r[1] + r[3] + .004) * ph0:.1f}px;'
                         f'width:{r[2] * pw0:.1f}px;height:{max(3, 4 * pw0 / 2400):.1f}px;background:{RED};transform-origin:0 50%"></div>')
            rule_js.append(f"tl.fromTo('#{rid}', {{scaleX: 0}}, {{scaleX: 1, duration: .6, ease: 'power3.out'}}, {t0 + .3 * j:.2f});")
    css = f"""
#{sid}-cam {{ position: absolute; left: 0; top: 0; width: {pw0:.1f}px; height: {ph0:.1f}px; overflow: hidden;
  transform-origin: 0 0; box-shadow: 0 40px 120px rgba(0,0,0,.7); }}
#{sid}-tint {{ position: absolute; inset: 0; background: {PAPER}; mix-blend-mode: multiply; }}
#{sid}-sweep {{ position: absolute; top: 0; left: {-pw0:.1f}px; width: {2 * pw0:.1f}px; height: 100%;
  background: linear-gradient(90deg, rgba(21,25,27,0) 0%, rgba(21,25,27,0) 44%, rgba(21,25,27,.96) 56%, rgba(21,25,27,.96) 100%); }}"""
    sweep = f'<div id="{sid}-sweep"></div>' if mode == "sweep" else ""
    body = f"""
      <div id="{sid}-cam" data-layout-allow-overflow>
        <img id="{sid}-pg" src="{info['png']}" class="abs" style="left:0;top:0;width:100%;height:100%" alt="">
        <div id="{sid}-tint"></div>
        <svg id="{sid}-mask" class="abs" style="left:0;top:0" width="{pw0:.1f}" height="{ph0:.1f}" viewBox="0 0 1 1" preserveAspectRatio="none">
          <path fill="{MASK}" fill-rule="evenodd" d="M0 0H1V1H0Z{holes}"/></svg>
        {''.join(rules)}{sweep}
      </div>
      <div class="band"></div>
      <div id="{sid}-lbl" class="lbl">{esc(tag)}</div>"""
    js = [fade_in(f"#{sid}-lbl", 0.5, 0.6, 0)]
    for gi, g in enumerate(groups):
        end = starts[gi + 1] if gi + 1 < len(groups) else dur
        if gi == 0:
            js.append(f"tl.fromTo('#{sid}-cam', {{{pose(g, .95)}}}, {{{pose(g, 1)}, duration: {end:.2f}, ease: 'sine.inOut'}}, 0);")
        else:
            prev = groups[gi - 1]
            js.append(f"tl.fromTo('#{sid}-cam', {{{pose(prev, 1)}}}, {{{pose(g, .95)}, duration: {PAN}, ease: 'sine.inOut', immediateRender: false}}, {starts[gi]:.2f});")
            js.append(f"tl.fromTo('#{sid}-cam', {{{pose(g, .95)}}}, {{{pose(g, 1)}, duration: {max(.5, end - starts[gi] - PAN):.2f}, ease: 'sine.inOut', immediateRender: false}}, {starts[gi] + PAN:.2f});")
    op = {"isolate": .94, "highlight": .58, "reading": .25, "sweep": 0}[mode]
    if mode == "isolate":
        js.append(f"tl.set('#{sid}-mask', {{opacity: {op}}}, 0);")
    elif op:
        js.append(f"tl.fromTo('#{sid}-mask', {{opacity: 0}}, {{opacity: {op}, duration: .8, ease: 'power2.inOut'}}, .6);")
    else:
        js.append(f"tl.set('#{sid}-mask', {{opacity: 0}}, 0);")
    js += rule_js
    if mode == "sweep":
        js.append(f"tl.fromTo('#{sid}-sweep', {{x: 0}}, {{x: {pw0 * 1.1:.1f}, duration: Math.max(1.5, D - .5), ease: 'sine.inOut'}}, 0);")
    return scene(sid, dur, css, body, "\n".join("      " + j for j in js), xfade)


def docpair(sid, dur, p, ctx, xfade=0.5):
    pages = []
    for k, pg in enumerate(p["pages"]):
        info = ctx.page(pg["src"], pg.get("page", 1), [], view_px=760)
        if not info:
            return placeholder(sid, dur, f"{pg['src']} not yet obtained", "", xfade)
        h = 800
        w = h * info["aspect"]
        x = 960 + (k - .5) * (w + 90) - w / 2
        pages.append(f"""
      <div id="{sid}-p{k}" class="abs" style="left:{x:.1f}px;top:110px;width:{w:.1f}px;height:{h}px;box-shadow:0 30px 90px rgba(0,0,0,.7)">
        <img src="{info['png']}" class="abs" style="left:0;top:0;width:100%;height:100%" alt="">
        <div class="abs" style="inset:0;background:{PAPER};mix-blend-mode:multiply"></div></div>
      <div id="{sid}-t{k}" class="abs mono" style="left:{x:.1f}px;top:930px;width:{w:.1f}px;text-align:center;font-size:28px;color:{P2}">{esc(pg.get('tag', ''))}</div>""")
    js = "\n".join(f"      tl.fromTo('#{sid}-p{k}', {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 1.2, ease: 'power3.out'}}, {.3 + k * .5});"
                   f"\n      {fade_in(f'#{sid}-t{k}', 1 + k * .5, .6, 0)}" for k in range(len(pages)))
    js += f"\n      tl.fromTo('#{sid}-w', {{scale: 1}}, {{scale: 1.03, duration: D, ease: 'sine.inOut'}}, 0);"
    return scene(sid, dur, "", "".join(pages), js, xfade)


def docstack(sid, dur, p, ctx, xfade=0.5):
    items = []
    for k, (src, page) in enumerate(p["pages"]):
        info = ctx.page(src, page, [], view_px=700)
        if not info:
            items.append(f'<div id="{sid}-p{k}" class="abs mono" style="left:{560 + k * 260}px;top:300px;width:420px;height:540px;border:1px solid {P3};color:{P3};font-size:18px;padding:24px">{esc(src)} pending</div>')
            continue
        h = 760
        w = h * info["aspect"]
        items.append(f"""<div id="{sid}-p{k}" class="abs" style="left:{420 + k * 300:.0f}px;top:{160 + k * 30}px;width:{w:.0f}px;height:{h}px;box-shadow:0 30px 90px rgba(0,0,0,.75)">
        <img src="{info['png']}" class="abs" style="left:0;top:0;width:100%;height:100%" alt="">
        <div class="abs" style="inset:0;background:{PAPER};mix-blend-mode:multiply"></div></div>""")
    js = "\n".join(f"      tl.fromTo('#{sid}-p{k}', {{opacity: 0, x: {-60 - k * 20}, rotation: {-4 + k * 3}}}, {{opacity: {.55 + .15 * k}, x: 0, rotation: {-2 + k * 2}, duration: 2.2, ease: 'sine.out'}}, {.4 + k * .7});" for k in range(len(items)))
    js += f"\n      tl.fromTo('#{sid}-w', {{scale: 1.04}}, {{scale: 1, duration: D, ease: 'sine.inOut'}}, 0);"
    return scene(sid, dur, "", "\n      ".join(items), js, xfade)


def doctext(sid, dur, p, ctx, xfade=0.5):
    """Court-authored text typeset on paper, for opinions we hold as text (D07, D08 from the Caselaw Access Project)."""
    passage = p.get("passage", "")
    css = f"""#{sid}-sheet {{ position: absolute; left: 360px; top: 150px; width: 1200px; height: 760px; background: {PAPER};
  box-shadow: 0 40px 120px rgba(0,0,0,.7); padding: 90px 110px; }}
#{sid}-body {{ font: 400 40px/1.5 'EB Garamond', serif; color: #1d2022; }}
#{sid}-date {{ font: 400 22px 'IBM Plex Mono', monospace; color: #555; letter-spacing: .08em; margin-bottom: 40px; }}"""
    body = f"""<div id="{sid}-sheet"><div id="{sid}-date">{esc(p.get('date', ''))}</div><div id="{sid}-body">{esc(passage)}</div></div>
      <div class="band"></div><div id="{sid}-lbl" class="lbl">{esc(p.get('tag', ''))}</div>"""
    js = (f"tl.fromTo('#{sid}-sheet', {{scale: .96, opacity: 0}}, {{scale: 1, opacity: 1, duration: 1.4, ease: 'power3.out'}}, .2);\n"
          f"      {fade_in(f'#{sid}-lbl', .6, .6, 0)}")
    return scene(sid, dur, css, body, js, xfade)


# ---------------------------------------------------------------- type

ROLE = {
    "maintitle": f"font: 400 112px/1.1 'Playfair Display', serif; color: {PAPER};",
    "title": f"font: 400 88px/1.15 'Playfair Display', serif; color: {PAPER};",
    "subtitle": f"font: 400 32px 'Inter', sans-serif; color: {P2};",
    "heading": f"font: 700 58px 'Inter', sans-serif; letter-spacing: .14em; text-transform: uppercase; color: {PAPER};",
    "date": f"font: 400 28px 'IBM Plex Mono', monospace; letter-spacing: .1em; text-transform: uppercase; color: {P2};",
    "body": f"font: 400 34px/1.4 'Inter', sans-serif; color: {P2};",
    "name": f"font: 400 84px/1.15 'Playfair Display', serif; color: {PAPER};",
    "number": f"font: 400 230px/1 'IBM Plex Mono', monospace; color: {PAPER}; letter-spacing: .02em;",
    "quote": f"font: italic 400 50px/1.35 'Playfair Display', serif; color: {PAPER};",
    "footer": f"font: 400 18px 'IBM Plex Mono', monospace; letter-spacing: .08em; color: {P2};",
    "small": f"font: 400 24px/1.5 'Inter', sans-serif; color: {P2};",
    "logo": f"font: 900 40px 'Inter', sans-serif; letter-spacing: .45em; color: {PAPER};",
}


def type(sid, dur, p, ctx, xfade=0.5):  # noqa: A001 (template name from the shot list)
    lines, layout = p.get("lines", []), p.get("layout", "title")
    align = "left" if layout == "left" else "center"
    box = ("left:192px;top:0;width:1536px;height:1080px;justify-content:center;align-items:flex-start"
           if layout == "left" else "left:192px;top:0;width:1536px;height:1080px;justify-content:center;align-items:center")
    css = f"""#{sid}-col {{ position: absolute; {box.replace(';', '; ')}; display: flex; flex-direction: column; gap: 26px; text-align: {align}; }}"""
    if layout == "screen":
        css += f"""#{sid}-scr {{ position: absolute; left: 260px; top: 170px; width: 1400px; height: 700px;
  background: radial-gradient(ellipse at 50% 40%, rgba(228,224,215,.10), rgba(228,224,215,.03) 70%); border: 1px solid {P3}; }}"""
    if layout == "memorial-pair":
        css = f"#{sid}-col {{ position: absolute; left: 192px; top: 0; width: 1536px; height: 1080px; display: flex; justify-content: space-around; align-items: center; }}"
    if layout == "layers":
        css = f"#{sid}-col {{ position: absolute; inset: 0; }}"
    items = []
    for i, ln in enumerate(lines):
        style = ROLE.get(ln.get("role", "body"), ROLE["body"])
        pos = ""
        if layout == "layers":
            pos = f"position:absolute;left:{300 + i * 380}px;top:{300 + i * 170}px;opacity:0;"
        items.append(f'<div id="{sid}-l{i}" style="{pos}{style}">{esc(ln["t"])}</div>')
    scr = f'<div id="{sid}-scr"></div>' if layout == "screen" else ""
    body = f"{scr}<div id=\"{sid}-col\">{''.join(items)}</div>"
    js = []
    if layout == "screen":
        js.append(f"tl.fromTo('#{sid}-scr', {{opacity: 0}}, {{opacity: 1, duration: 1.2, ease: 'sine.out'}}, .2);")
    slow = layout in ("memorial", "memorial-pair", "credits")
    for i, ln in enumerate(lines):
        at = (.6 if slow else .3) + i * (.8 if slow else .25)
        if layout == "layers":
            js.append(f"tl.fromTo('#{sid}-l{i}', {{opacity: 0, x: -40}}, {{opacity: {1 - i * .2}, x: 0, duration: 1.2, ease: 'power3.out'}}, {.4 + i * 1.1});")
        else:
            js.append(fade_in(f"#{sid}-l{i}", at, 1.6 if slow else .9, 0 if slow else 24))
    fo = p.get("fadeout")
    if fo:
        targets = [f"#{sid}-l{i}" for i, ln in enumerate(lines) if not ln.get("keep")] if fo == "name" else [f"#{sid}-col"]
        js.append(f"tl.to({json.dumps(targets)}, {{opacity: 0, duration: 2, ease: 'sine.inOut'}}, Math.max(1, D - 2.4));")
    if layout in ("title", "memorial", "quote", "number", "screen"):
        js.append(f"tl.fromTo('#{sid}-col', {{scale: 1}}, {{scale: 1.025, duration: D, ease: 'sine.inOut'}}, 0);")
    return scene(sid, dur, css, body, "\n".join("      " + j for j in js), xfade)


# ---------------------------------------------------------------- MG03 timeline

def timeline(sid, dur, p, ctx, xfade=0.5):
    ev = p["events"]
    n = len(ev)
    if p.get("space"):
        lo, hi = min(p["space"]), max(p["space"])
        xs = [520 + (v - lo) / (hi - lo or 1) * 880 for v in p["space"]]
    else:
        xs = [192 + 1536 * (i + .5) / n for i in range(n)]
    css = f"""#{sid}-line {{ position: absolute; left: 192px; top: 539px; width: 1536px; height: 2px; background: {P3}; transform-origin: 0 50%; }}
.{sid}-tick {{ position: absolute; top: 527px; width: 2px; height: 26px; background: {PAPER}; }}
.{sid}-date {{ position: absolute; top: 452px; width: 420px; text-align: center; font: 400 32px 'IBM Plex Mono', monospace; letter-spacing: .1em; color: {PAPER}; }}
.{sid}-txt {{ position: absolute; top: 580px; width: 420px; text-align: center; font: 400 30px/1.35 'Inter', sans-serif; color: {P2}; }}
.{sid}-dot {{ position: absolute; top: 531px; width: 18px; height: 18px; border-radius: 50%; background: {RED}; }}"""
    body = [f'<div id="{sid}-line"></div>']
    js = [f"tl.fromTo('#{sid}-line', {{scaleX: 0}}, {{scaleX: 1, duration: 1.1, ease: 'power2.inOut'}}, .3);"]
    step = min(1.3, max(.6, (dur - 3) / max(n, 1)))
    for i, (e, x) in enumerate(zip(ev, xs)):
        body.append(f'<div id="{sid}-g{i}"><div class="{sid}-tick" style="left:{x - 1:.0f}px"></div>'
                    f'<div class="{sid}-date" style="left:{x - 210:.0f}px">{esc(e["date"])}</div>'
                    f'<div class="{sid}-txt" style="left:{x - 210:.0f}px">{esc(e["text"])}</div>'
                    + (f'<div class="{sid}-dot" style="left:{x - 9:.0f}px"></div>' if e.get("lit") else "") + "</div>")
        js.append(fade_in(f"#{sid}-g{i}", e.get("at", 1.0 + i * step), .8, 16))
    if p.get("hold_dim"):
        dim = [f"#{sid}-g{i}" for i, e in enumerate(ev) if not e.get("lit")]
        js.append(f"tl.to({json.dumps(dim)}, {{opacity: .3, duration: .9, ease: 'sine.inOut'}}, {1.0 + n * step + 1.2});")
    js.append(f"tl.fromTo('#{sid}-w', {{scale: 1}}, {{scale: 1.02, duration: D, ease: 'sine.inOut'}}, 0);")
    return scene(sid, dur, css, "\n      ".join(body), "\n".join("      " + j for j in js), xfade)


# ---------------------------------------------------------------- MG01 map

def map(sid, dur, p, ctx, xfade=0.5):  # noqa: A001
    m = ctx.map(p["place"], p["state"])

    def fit(b, frac):
        x, y, w, h = b
        s = min(1920 * frac / w, 1080 * frac / h)
        return s, 960 - s * (x + w / 2), 540 - s * (y + h / 2)

    s0, x0, y0 = fit(m["us_bounds"], .94)
    s1, x1, y1 = fit(m["state_bounds"], .62)
    px, py = m["point"]
    sx, sy = x1 + s1 * px, y1 + s1 * py
    s2 = s1 * 1.22
    x2, y2 = sx - s2 * px, sy - s2 * py
    r = 7 / s1

    def tr(x, y, k):  # SVG transform attribute: GSAP tweens its numbers, and vectors stay sharp at any zoom
        return f"translate({x:.2f} {y:.2f}) scale({k:.5f})"

    css = f"""#{sid}-svg path {{ vector-effect: non-scaling-stroke; }}
#{sid}-co path {{ fill: #121618; stroke: rgba(228,224,215,.10); stroke-width: 1; }}
#{sid}-st path {{ fill: #1c2123; stroke: rgba(228,224,215,.16); stroke-width: 1; }}
#{sid}-fo path {{ fill: #1c2123; stroke: {PAPER}; stroke-width: 1.6; }}
#{sid}-rv path {{ fill: none; stroke: rgba(150,170,185,.35); stroke-width: 1.2; }}
#{sid}-city {{ position: absolute; left: {sx + 26:.0f}px; top: {sy - 22:.0f}px; font: 700 30px 'Inter', sans-serif; letter-spacing: .12em; color: {PAPER}; white-space: nowrap; }}
#{sid}-crd {{ position: absolute; left: {sx + 28:.0f}px; top: {sy + 16:.0f}px; font: 400 18px 'IBM Plex Mono', monospace; letter-spacing: .08em; color: {P2}; white-space: nowrap; }}"""
    body = f"""<svg id="{sid}-svg" class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">
        <g id="{sid}-g" transform="{tr(x0, y0, s0)}"><g id="{sid}-co">{m['countries']}</g><g id="{sid}-st">{m['states']}</g><g id="{sid}-fo">{m['focus']}</g>
          <g id="{sid}-rv">{m['rivers']}</g>
          <circle id="{sid}-ring" cx="{px:.2f}" cy="{py:.2f}" r="{r:.3f}" fill="none" stroke="{RED}" stroke-width="{2 / s1:.3f}"/>
          <circle id="{sid}-pin" cx="{px:.2f}" cy="{py:.2f}" r="{r:.3f}" fill="{RED}"/></g></svg>
      <div id="{sid}-city">{esc(p['place'].upper())}</div>
      <div id="{sid}-crd" data-layout-ignore>{esc(m['coords'])}</div>
      <div class="band"></div>
      <div id="{sid}-lbl" class="lbl">{esc(p.get('label', ''))}</div>
      <div class="cred" data-layout-ignore>MAP DATA: NATURAL EARTH</div>"""
    t1 = min(4.2, dur * .55)
    js = f"""
      tl.fromTo('#{sid}-g', {{attr: {{transform: '{tr(x0, y0, s0)}'}}}}, {{attr: {{transform: '{tr(x1, y1, s1)}'}}, duration: {t1 - .9:.2f}, ease: 'power2.inOut'}}, .9);
      tl.fromTo('#{sid}-g', {{attr: {{transform: '{tr(x1, y1, s1)}'}}}}, {{attr: {{transform: '{tr(x2, y2, s2)}'}}, duration: Math.max(1, D - {t1:.2f}), ease: 'sine.inOut', immediateRender: false}}, {t1:.2f});
      tl.fromTo('#{sid}-fo path', {{fill: '#1c2123'}}, {{fill: '#343b3e', duration: .8, ease: 'sine.inOut'}}, .5);
      tl.fromTo('#{sid}-pin', {{opacity: 0}}, {{opacity: 1, duration: .4}}, {t1 - .3:.2f});
      tl.fromTo('#{sid}-ring', {{attr: {{r: {r:.3f}}}, opacity: 1}}, {{attr: {{r: {r * 4:.3f}}}, opacity: 0, duration: 1.6, ease: 'power2.out'}}, {t1 - .1:.2f});
      {fade_in(f'#{sid}-city', t1, .8, 10)}
      {fade_in(f'#{sid}-crd', t1 + .3, .8, 10)}
      {fade_in(f'#{sid}-lbl', .5, .6, 0)}"""
    return scene(sid, dur, css, body, js, xfade)


# ---------------------------------------------------------------- photographs and footage

def _credit(ctx, aid):
    lic = ctx.license(aid)
    who = (lic.get("creator") or "").strip()
    return f"PHOTO: {who} · {lic.get('license', '')} · WIKIMEDIA COMMONS".upper() if lic else ""


def photo(sid, dur, p, ctx, xfade=0.5):
    rel = ctx.asset(p["src"])
    if not rel:
        return placeholder(sid, dur, f"{p['src']}: Wikimedia Commons download refused (HTTP 429); needs a manual download", p.get("label"), xfade)
    w, h = Image.open(os.path.join(ctx.chdir, rel)).size
    fit, push = p.get("fit", "full"), p.get("push", .03)
    if fit == "banner":
        W = 1920; H = W * h / w; X, Y = 0, (1080 - H) / 2 - 30
    elif fit == "framed":
        k = min(900 / w, 600 / h, 1.4); W, H = w * k, h * k; X, Y = (1920 - W) / 2, (1080 - H) / 2 - 40
    elif fit == "vertical":
        H = 820; W = H * w / h; X, Y = (1920 - W) / 2, 90
    else:
        k = max(1920 / w, 1080 / h); W, H = w * k, h * k; X, Y = (1920 - W) / 2, (1080 - H) / 2
    frame = fit in ("framed", "vertical")
    css = f"""#{sid}-ph {{ position: absolute; left: {X:.1f}px; top: {Y:.1f}px; width: {W:.1f}px; height: {H:.1f}px;
  {'outline: 1px solid ' + P3 + '; outline-offset: 22px;' if frame else ''} }}"""
    body = f"""<img id="{sid}-ph" src="{rel}" alt="">
      <div class="band"></div>
      <div id="{sid}-lbl" class="lbl">{esc(p.get('label', ''))}</div>
      <div id="{sid}-cr" class="cred" data-layout-ignore>{esc(_credit(ctx, p['src']))}</div>"""
    js = (f"tl.fromTo('#{sid}-ph', {{scale: 1}}, {{scale: {1 + push}, duration: D, ease: 'sine.inOut'}}, 0);\n"
          f"      {fade_in(f'#{sid}-lbl', .6, .6, 0)}\n      {fade_in(f'#{sid}-cr', .8, .6, 0)}")
    return scene(sid, dur, css, body, js, xfade)


def footage(sid, dur, p, ctx, xfade=0.5):
    rel = ctx.asset(p["src"])
    lic = ctx.license(p["src"]) if rel else {}
    label = p.get("label") or ("ARCHIVE FOOTAGE · " + (lic.get("file", p["src"]).rsplit(".", 1)[0].replace("_", " ")).upper())
    if not rel:
        return placeholder(sid, dur, f"{p['src']}: Wikimedia Commons download refused (HTTP 429); needs a manual download", label, xfade)
    frame = p.get("frame", "full")
    vids = []
    boxes = {"full": [(0, 0, 1920, 1080)], "tv": [(480, 180, 960, 720)],
             "tv3": [(300, 200, 640, 480), (700, 300, 640, 480), (1040, 160, 640, 480)]}[frame]
    for k, (x, y, w, h) in enumerate(boxes):
        bezel = "" if frame == "full" else f"border: 22px solid #1a1d1f; border-radius: 26px; box-shadow: 0 0 0 1px {P3}, 0 30px 90px rgba(0,0,0,.7);"
        vids.append(f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;{bezel}">'
                    f'<video id="{sid}-v{k}" class="clip" data-start="0" data-duration="{round(dur, 3)}" data-media-start="{p.get("in", 0)}" '
                    f'src="{rel}" muted playsinline style="width:100%;height:100%;object-fit:cover"></video></div>')
    body = "\n      ".join(vids) + f"""
      <div class="band"></div>
      <div id="{sid}-lbl" class="lbl">{esc(label)}</div>
      <div class="cred" data-layout-ignore>{esc((lic.get('creator') or '') + ' · ' + (lic.get('license') or ''))}</div>"""
    return scene(sid, dur, "", body, fade_in(f"#{sid}-lbl", .6, .6, 0), xfade)


# ---------------------------------------------------------------- MG06 illustrations (2.5D, labelled)

def _camcorder(sid):
    bars = "".join(f'<rect class="{sid}-bar" x="{x}" y="0" width="10" height="1" rx="5"/>' for x in range(0, 1920, 24))
    svg = f"""<svg id="{sid}-wave" class="abs" style="left:0;top:340px" width="1920" height="400" viewBox="0 -200 1920 400" preserveAspectRatio="none">
        <g fill="{P3}">{bars}</g></svg>
      <svg id="{sid}-cam" class="abs" style="left:560px;top:290px" width="800" height="500" viewBox="0 0 800 500">
        <defs>
          <linearGradient id="{sid}-body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2e3436"/><stop offset="1" stop-color="#15191b"/></linearGradient>
          <radialGradient id="{sid}-glass" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#3b4a55"/><stop offset=".6" stop-color="#0c1012"/><stop offset="1" stop-color="#050708"/></radialGradient>
        </defs>
        <rect x="120" y="150" width="470" height="240" rx="38" fill="url(#{sid}-body)" stroke="{P3}"/>
        <rect x="170" y="96" width="260" height="62" rx="18" fill="#1d2224" stroke="{P3}"/>
        <rect x="590" y="190" width="120" height="160" rx="22" fill="#1a1f21" stroke="{P3}"/>
        <circle cx="650" cy="270" r="108" fill="#121618" stroke="{P3}" stroke-width="2"/>
        <circle cx="650" cy="270" r="84" fill="none" stroke="rgba(228,224,215,.28)" stroke-width="3"/>
        <circle cx="650" cy="270" r="62" fill="url(#{sid}-glass)"/>
        <circle cx="628" cy="248" r="14" fill="rgba(228,224,215,.22)"/>
        <rect x="70" y="200" width="60" height="120" rx="12" fill="#1a1f21" stroke="{P3}"/>
        <circle id="{sid}-rec" cx="200" cy="190" r="9" fill="{RED}"/>
        <rect x="200" y="330" width="300" height="10" rx="5" fill="rgba(228,224,215,.08)"/>
      </svg>"""
    js = (f"tl.fromTo('#{sid}-cam', {{scale: 1, x: 0, y: 0}}, {{scale: 2.1, x: -560, y: -10, duration: D, ease: 'sine.in', transformOrigin: '650px 270px'}}, 0);\n"
          f"      tl.fromTo('#{sid}-wave', {{opacity: 0}}, {{opacity: 1, duration: 1.5}}, .3);\n"
          f"      tl.fromTo('.{sid}-bar', {{attr: {{height: 2, y: -1}}}}, {{attr: {{height: (i) => 30 + 150 * Math.abs(Math.sin(i * 0.37) * Math.cos(i * 0.11)), "
          f"y: (i) => -(15 + 75 * Math.abs(Math.sin(i * 0.37) * Math.cos(i * 0.11)))}}, duration: 2.4, ease: 'sine.inOut', stagger: {{each: .01, from: 'center'}}}}, .5);")
    return svg, js


def _screen_box(sid, kind, p):
    """Cinema screen, TV or monitor: a lit rectangle in a dark room, drawn flat with depth cues."""
    if kind == "cinema":
        shape = f"""<svg id="{sid}-art" class="abs" style="left:0;top:0" width="1920" height="1080" viewBox="0 0 1920 1080">
        <defs><radialGradient id="{sid}-g" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#d9d4ca"/><stop offset="1" stop-color="#9c978e"/></radialGradient></defs>
        <polygon id="{sid}-scr" points="470,150 1450,150 1420,620 500,620" fill="url(#{sid}-g)"/>
        <polygon points="470,150 1450,150 1420,620 500,620" fill="none" stroke="rgba(0,0,0,.6)" stroke-width="10"/>
        {''.join(f'<path d="M{160 - r * 40} {760 + r * 70} Q960 {700 + r * 70} {1760 + r * 40} {760 + r * 70}" stroke="#05070a" stroke-width="58" fill="none" opacity=".95"/>' for r in range(5))}
        </svg>"""
    elif kind == "tv":
        shape = f"""<div id="{sid}-art" class="abs" style="left:560px;top:190px;width:800px;height:620px;border-radius:46px;background:#1b1f21;box-shadow:0 0 0 1px {P3},0 40px 120px rgba(0,0,0,.8)">
          <div id="{sid}-scr" class="abs" style="left:60px;top:60px;width:560px;height:440px;border-radius:60px/40px;background:radial-gradient(ellipse at 45% 40%,#9aa3a6,#3a4246 75%)"></div>
          <div class="abs" style="left:660px;top:90px;width:90px;height:90px;border-radius:50%;border:2px solid {P3}"></div>
          <div class="abs" style="left:660px;top:220px;width:90px;height:90px;border-radius:50%;border:2px solid {P3}"></div></div>"""
    else:  # monitor
        shape = f"""<div id="{sid}-art" class="abs" style="left:390px;top:170px;width:1140px;height:660px">
          <div id="{sid}-scr" class="abs" style="left:0;top:0;width:1140px;height:620px;border:18px solid #14181a;border-radius:14px;background:radial-gradient(ellipse at 50% 45%,#4a575e,#11171a 80%);box-shadow:0 0 0 1px {P3}"></div>
          <div class="abs" style="left:520px;top:620px;width:100px;height:90px;background:#14181a"></div>
          <div class="abs" style="left:400px;top:700px;width:340px;height:18px;border-radius:9px;background:#14181a"></div></div>"""
    txt = p.get("text")
    words = ""
    if txt:
        words = f'<div id="{sid}-words" class="abs" style="left:0;top:380px;width:1920px;text-align:center">' + "".join(
            f'<div style="{ROLE["heading"] if i == 0 else ROLE["date"]};margin-top:{0 if i == 0 else 14}px">{esc(t)}</div>' for i, t in enumerate(txt)) + "</div>"
    js = [f"tl.fromTo('#{sid}-art', {{scale: 1}}, {{scale: 1.05, duration: D, ease: 'sine.inOut', transformOrigin: '50% 45%'}}, 0);"]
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
            x, y = 960 + (gx - gy) * 70, 620 + (gx + gy) * 40
            top = f"{x},{y - hgt} {x + 60},{y - 34 - hgt} {x},{y - 68 - hgt} {x - 60},{y - 34 - hgt}"
            left = f"{x - 60},{y - 34 - hgt} {x},{y - hgt} {x},{y} {x - 60},{y - 34}"
            right = f"{x},{y - hgt} {x + 60},{y - 34 - hgt} {x + 60},{y - 34} {x},{y}"
            win = f'<rect class="{sid}-win" x="{x + 18}" y="{y - hgt + 6}" width="10" height="{max(8, hgt - 30)}" fill="{PAPER}" opacity=".5"/>'
            blocks.append((gx + gy, f'<g class="{sid}-b"><polygon points="{left}" fill="#15191b"/><polygon points="{right}" fill="#1d2224"/>'
                                    f'<polygon points="{top}" fill="#2a3033" stroke="{P3}" stroke-width="1"/>{win}</g>'))
    blocks.sort(key=lambda b: b[0])
    svg = f'<svg id="{sid}-art" class="abs" style="left:0;top:0" width="1920" height="1080">{"".join(b for _, b in blocks)}</svg>'
    js = [f"tl.fromTo('.{sid}-b', {{opacity: 0, y: 30}}, {{opacity: {'.35' if p.get('soft') else '1'}, y: 0, duration: .8, stagger: {{each: .015, from: 'center'}}}}, .2);",
          f"tl.fromTo('#{sid}-art', {{scale: 1}}, {{scale: 1.04, duration: D, ease: 'sine.inOut', transformOrigin: '50% 55%'}}, 0);"]
    if p.get("lightsout"):
        js.append(f"tl.to('.{sid}-win', {{opacity: 0, duration: .2, stagger: {{each: .06, from: 'random'}}}}, 1);")
        js.append(f"tl.to('.{sid}-b', {{opacity: 0, duration: 1.5}}, Math.max(2, D - 1.8));")
    return svg, "\n      ".join(js)


def illus(sid, dur, p, ctx, xfade=0.5):
    kind = p.get("kind")
    if kind == "camcorder":
        art, js = _camcorder(sid)
    elif kind in ("cinema", "tv", "monitor"):
        art, js = _screen_box(sid, kind, p)
    elif kind == "city":
        art, js = _city(sid, p)
    elif kind == "marquee":
        txt = p.get("text", [])
        art = (f'<div id="{sid}-art" class="abs" style="left:460px;top:250px;width:1000px;height:420px;border:2px solid {P3};'
               f'background:repeating-radial-gradient(circle at 12px 12px,{P3} 0 3px,transparent 3px 24px) 0 0/24px 24px;padding:70px;text-align:center">'
               + "".join(f'<div style="{ROLE["heading"] if i == 0 else ROLE["date"]};margin-top:{0 if i == 0 else 22}px">{esc(t)}</div>' for i, t in enumerate(txt)) + "</div>")
        js = fade_in(f"#{sid}-art", .3, 1.2, 0)
    else:  # controller, book-to-screen, anything not drawn yet
        art = f'<div id="{sid}-art" class="abs mono" style="left:192px;top:500px;width:1536px;text-align:center;color:{P3};font-size:22px">{esc(kind)} (drawing to come)</div>'
        js = fade_in(f"#{sid}-art", .3, .8, 0)
    body = f"""{art}
      <div class="band"></div>
      <div id="{sid}-lbl" class="lbl">{esc(p.get('label', 'ILLUSTRATION'))}</div>"""
    return scene(sid, dur, "", body, "      " + js + "\n      " + fade_in(f"#{sid}-lbl", .5, .6, 0), xfade)


# ---------------------------------------------------------------- MG04 comparisons and chains

def _panel(sid, k, x, y, w, h, text, extra=""):
    return (f'<div id="{sid}-n{k}" class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:1px solid {P3};'
            f'background:rgba(40,45,47,.55);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px">'
            f'<div style="{ROLE["heading"]};font-size:36px;text-align:center;padding:0 24px">{esc(text)}</div>{extra}</div>')


def flow(sid, dur, p, ctx, xfade=0.5):
    nodes = p["nodes"]
    n = len(nodes)
    w, gap = 420, 110
    total = n * w + (n - 1) * gap
    x0 = (1920 - total) / 2
    body, js = [], []
    for k, t in enumerate(nodes):
        x = x0 + k * (w + gap)
        body.append(_panel(sid, k, round(x), 450, w, 180, t))
        js.append(fade_in(f"#{sid}-n{k}", .5 + k * 1.1, .9, 20))
        if k:
            ax = round(x - gap + 14)
            body.append(f'<div id="{sid}-a{k}" class="abs" style="left:{ax}px;top:539px;width:{gap - 28}px;height:2px;background:{PAPER};transform-origin:0 50%"></div>'
                        f'<div id="{sid}-h{k}" class="abs" style="left:{ax + gap - 40}px;top:531px;width:0;height:0;border-left:14px solid {PAPER};border-top:9px solid transparent;border-bottom:9px solid transparent"></div>')
            js.append(f"tl.fromTo('#{sid}-a{k}', {{scaleX: 0}}, {{scaleX: 1, duration: .5, ease: 'power2.out'}}, {.1 + k * 1.1});")
            js.append(f"tl.fromTo('#{sid}-h{k}', {{opacity: 0}}, {{opacity: 1, duration: .2}}, {.5 + k * 1.1});")
    js.append(f"tl.to('#{sid}-n{n - 1}', {{borderColor: '{RED}', duration: .6}}, {.5 + n * 1.1});")
    js.append(f"tl.fromTo('#{sid}-w', {{scale: 1.12}}, {{scale: 1, duration: D, ease: 'sine.out'}}, 0);")
    return scene(sid, dur, "", "\n      ".join(body), "\n".join("      " + j for j in js), xfade)


def compare(sid, dur, p, ctx, xfade=0.5):
    link = p.get("link", "none")
    body, js = [], []
    if p.get("items"):
        items = p["items"]
        for k, t in enumerate(items):
            body.append(_panel(sid, k, 192 + k * 540, 450, 456, 180, t))
            js.append(fade_in(f"#{sid}-n{k}", .5 + k * 1.2, .9, 20))
    elif link == "divider":
        body.append(f'<div id="{sid}-div" class="abs" style="left:959px;top:240px;width:2px;height:600px;background:{PAPER};transform-origin:50% 0"></div>')
        body.append(f'<div id="{sid}-L" class="abs" style="left:192px;top:500px;width:680px;text-align:right;{ROLE["heading"]}">{esc(p["left"])}</div>')
        body.append(f'<div id="{sid}-R" class="abs" style="left:1048px;top:500px;width:680px;{ROLE["heading"]}">{esc(p["right"])}</div>')
        body.append(f'<div id="{sid}-M" class="abs mono" style="left:660px;top:880px;width:600px;text-align:center;font-size:28px;color:{RED};letter-spacing:.4em">{esc(p["middle"])}</div>')
        js += [f"tl.fromTo('#{sid}-div', {{scaleY: 0}}, {{scaleY: 1, duration: 1.2, ease: 'power2.inOut'}}, .3);",
               fade_in(f"#{sid}-L", 1.0), fade_in(f"#{sid}-R", 1.3), fade_in(f"#{sid}-M", 2.6, 1.4, 0)]
    else:
        notes = p.get("notes", ["", ""])
        for k, (t, x) in enumerate(((p["left"], 192), (p["right"], 1088))):
            extra = f'<div style="{ROLE["body"]};font-size:28px;text-align:center">{esc(notes[k])}</div>' if notes[k] else ""
            body.append(_panel(sid, k, x, 380, 640, 300, t, extra))
        js += [fade_in(f"#{sid}-n0", .5), fade_in(f"#{sid}-n1", 1.4)]
        if link == "incomplete":
            body.append(f'<div id="{sid}-ln" class="abs" style="left:832px;top:529px;width:150px;height:2px;background:{RED};transform-origin:0 50%"></div>')
            js.append(f"tl.fromTo('#{sid}-ln', {{scaleX: 0}}, {{scaleX: 1, duration: 1.6, ease: 'power2.out'}}, 2.4);")
        elif link == "right-unlit":
            js.append(f"tl.to('#{sid}-n1', {{opacity: .28, duration: .8}}, 2.6);")
            js.append(f"tl.to('#{sid}-n0', {{borderColor: '{RED}', duration: .6}}, 2.6);")
        elif link == "sequence":
            js.append(f"tl.to('#{sid}-n1', {{borderColor: '{RED}', duration: .6}}, 2.6);")
        elif link in ("scale", "balance"):
            body.append(f'<div id="{sid}-beam" class="abs" style="left:412px;top:760px;width:1096px;height:2px;background:{PAPER};transform-origin:50% 50%"></div>'
                        f'<div class="abs" style="left:944px;top:762px;width:0;height:0;border-left:16px solid transparent;border-right:16px solid transparent;border-bottom:30px solid {PAPER}"></div>')
            js.append(f"tl.fromTo('#{sid}-beam', {{rotation: {-3 if link == 'scale' else 0}}}, {{rotation: {3 if link == 'scale' else 0}, duration: 4, ease: 'sine.inOut', yoyo: true, repeat: 1}}, 1);")
        elif link == "overlap":
            js.append(f"tl.to('#{sid}-n1', {{x: -380, duration: 2.4, ease: 'sine.inOut'}}, 2.2);")
    js.append(f"tl.fromTo('#{sid}-w', {{scale: 1}}, {{scale: 1.02, duration: D, ease: 'sine.inOut'}}, 0);")
    return scene(sid, dur, "", "\n      ".join(body), "\n".join("      " + j for j in js), xfade)


def frames(sid, dur, p, ctx, xfade=0.5):
    n, lit = p.get("count", 4), p.get("lit", 3)
    body = [f'<div id="{sid}-f{k}" class="abs" style="left:{276 + k * 350}px;top:380px;width:320px;height:240px;border:2px solid {P3};background:#101416"></div>' for k in range(n)]
    body.append(f'<div class="abs" style="left:240px;top:350px;width:1440px;height:300px;background:repeating-linear-gradient(90deg,{P3} 0 14px,transparent 14px 34px) 0 0/100% 14px no-repeat,repeating-linear-gradient(90deg,{P3} 0 14px,transparent 14px 34px) 0 286px/100% 14px no-repeat"></div>')
    js = [fade_in(f"#{sid}-f{k}", .3 + k * .3, .6, 0) for k in range(n)]
    js += [f"tl.to('#{sid}-f{k}', {{background: 'rgba(228,224,215,.82)', duration: .5}}, {2 + k * .8});" for k in range(lit)]
    return scene(sid, dur, "", "\n      ".join(body), "\n".join("      " + j for j in js), xfade)


def folders(sid, dur, p, ctx, xfade=0.5):
    body = [f'<div id="{sid}-f{k}" class="abs" style="left:{252 + k * 290}px;top:420px;width:260px;height:300px;border:1px solid {P3};background:#14181a;padding:20px">'
            f'<div class="mono" style="font-size:16px;color:{P2}">{esc(c)}</div></div>' for k, c in enumerate(p["cases"])]
    js = [fade_in(f"#{sid}-f{k}", .3 + k * .3, .8, 20) for k in range(len(body))]
    js.append(f"tl.fromTo('#{sid}-w', {{scale: 1}}, {{scale: .55, opacity: 0, duration: D - .5, ease: 'power2.in'}}, 2.5);")
    return scene(sid, dur, "", "\n      ".join(body), "\n".join("      " + j for j in js), xfade)


def fragments(sid, dur, p, ctx, xfade=0.5):
    body = f'<div id="{sid}-word" class="abs mono" style="left:192px;top:500px;width:1536px;text-align:center;font-size:60px;letter-spacing:.5em;color:{PAPER}">{esc(p.get("word", ""))}</div>'
    return scene(sid, dur, "", body, fade_in(f"#{sid}-word", .5, 2, 0), xfade)


def matrix(sid, dur, p, ctx, xfade=0.5):
    rows, every = p["rows"], p.get("every", 6)
    body, js = [], []
    for k, (a, b) in enumerate(rows):
        y = 230 + k * 130
        body.append(f'<div id="{sid}-r{k}" class="abs" style="left:192px;top:{y}px;width:1536px;height:100px;border-bottom:1px solid {P3};display:flex;align-items:center">'
                    f'<div style="{ROLE["heading"]};font-size:34px;width:760px">{esc(a)}</div><div style="{ROLE["body"]}">{esc(b)}</div></div>')
        js.append(fade_in(f"#{sid}-r{k}", .5 + k * every, .9, 16))
    return scene(sid, dur, "", "\n      ".join(body), "\n".join("      " + j for j in js), xfade)
