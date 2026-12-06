#!/usr/bin/env python3
"""Style frames for the film's graphic redesign: three directions, the same four shots in each.

  python3 look/styleframes/make.py <data.json>     (data: map paths and phrase boxes, written by the session)
  node look/styleframes/render.mjs                  (screenshots every .html here to .jpg, then contact sheets)

Directions
  A  Evidence Room   cinematic true crime: dark, warm practical light, paper you could touch, condensed type
  B  Paper & Ink     editorial collage: newsprint, ink duotone prints, red pencil, a serif with a voice
  C  Cinema Archive  the film-within-the-film: scanned film strips, a projector's gate of light, intertitles

Shots: 1 chapter card · 2 court record (D01 p. 6, everything but the quoted line masked) · 3 location photo
with subtitles (P09) · 4 map (Pocatello, Idaho). Assets are real; the subtitles are the film's own cues.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(sys.argv[1]))
RECTS = D["rects"]
PX, PY = D["point"]
sx, sy, sw, sh = D["state_bounds"]
VB_H = sh * 1.5                       # the whole state in frame, Pocatello a little below centre
VB_W = VB_H * 16 / 9
VB = (PX - VB_W * 0.47, PY - VB_H * 0.63, VB_W, VB_H)
U = 1920 / VB_W  # screen px per map unit


def to_screen(x, y):
    return (x - VB[0]) * U, (y - VB[1]) * U


PIN = to_screen(PX, PY)

FONTS = ("https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500"
         "&family=Inter:wght@500;600;700&family=Playfair+Display:ital,wght@0,700;0,900;1,500;1,700;1,900"
         "&family=Libre+Franklin:wght@500;600;700&family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500"
         "&family=Courier+Prime:wght@400;700&display=block")

GRAIN = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='400' height='400'>"
         "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/>"
         "<feColorMatrix values='0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 0 0 0 1.2 -.1'/></filter>"
         "<rect width='400' height='400' filter='url(%23n)'/></svg>")
PAPER = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='900' height='900'>"
         "<filter id='p'><feTurbulence type='fractalNoise' baseFrequency='.012' numOctaves='4' seed='4'/>"
         "<feColorMatrix values='0 0 0 0 .45 0 0 0 0 .40 0 0 0 0 .32 0 0 0 .55 0'/></filter>"
         "<rect width='900' height='900' filter='url(%23p)'/></svg>")

SUB_PHOTO = ["She attended high school in Pocatello,", "a city in southeastern Idaho."]
SUB_DOC = ["contains an explicit reference to Scream."]
SUB_MAP = ["Ten years later, the film's title appeared", "in an Idaho murder investigation."]
QUOTE = "We’re gonna be just like Scream except real life terms."


def page(title, css, body):
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>
<link rel="stylesheet" href="{FONTS}">
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1920px; height: 1080px; overflow: hidden; }}
.abs {{ position: absolute; }}
.grain {{ position: absolute; inset: -50px; background: url("{GRAIN}"); opacity: .10; mix-blend-mode: overlay; pointer-events: none; }}
{css}
</style></head><body>{body}</body></html>"""


def mapsvg(cls, extra_defs="", focus_attr="", other_attr="", country_attr="", river_attr="", pin=""):
    return f"""<svg class="abs {cls}" style="left:0;top:0" width="1920" height="1080" viewBox="{' '.join(f'{v:.2f}' for v in VB)}">
  <defs>{extra_defs}</defs>
  <g {country_attr}>{D['countries']}</g>
  <g {other_attr}>{D['states']}</g>
  <g {focus_attr}>{D['focus']}</g>
  <g {river_attr}>{D['rivers']}</g>
  {pin}
</svg>"""


def page_div(width, cls, inner=""):
    h = width * 2420 / 1870
    marks = "".join(
        f'<div class="hl" style="left:{x * 100:.2f}%;top:{y * 100:.2f}%;width:{w * 100:.2f}%;height:{hh * 100:.2f}%"></div>'
        for x, y, w, hh in RECTS)
    return f'<div class="{cls}" style="width:{width}px;height:{h:.0f}px"><img src="img/D01-p6-masked.png" style="width:100%;height:100%;display:block">{marks}{inner}</div>'


def subs(lines, cls="sub"):
    return f'<div class="{cls}">' + "<br>".join(lines) + "</div>"


# ------------------------------------------------------------------------------------------------ A

A_CSS = """
body { background: #08090a; color: #ece6da; font-family: 'IBM Plex Mono', monospace; }
.sub { position: absolute; left: 0; right: 0; bottom: 74px; text-align: center; font: 600 46px/1.28 Inter, sans-serif;
  color: #fff; text-shadow: 0 2px 3px rgba(0,0,0,.9), 0 0 24px rgba(0,0,0,.65); }
.vig { position: absolute; inset: 0; background: radial-gradient(ellipse 75% 70% at 50% 46%, transparent 45%, rgba(0,0,0,.72) 100%); }
.kick { font: 500 26px 'IBM Plex Mono'; letter-spacing: .28em; color: #e2a948; }
.cred { position: absolute; right: 96px; bottom: 30px; font: 400 18px 'IBM Plex Mono'; letter-spacing: .12em; color: rgba(236,230,218,.55); }
"""


def A1():
    body = f"""
<div class="abs" style="inset:0;background:radial-gradient(ellipse 60% 70% at 28% 44%, #2b2621 0%, #141516 52%, #08090a 100%)"></div>
<div class="abs" style="inset:0;background:linear-gradient(112deg, transparent 38%, rgba(255,226,180,.07) 47%, transparent 58%)"></div>
<div class="abs" style="right:40px;top:40px;font:700 1000px/.82 Oswald;color:transparent;-webkit-text-stroke:2px rgba(236,230,218,.07)">01</div>
<div class="abs" style="left:150px;top:300px">
  <div class="kick" style="display:flex;align-items:center;gap:26px"><span style="display:inline-block;width:90px;height:3px;background:#b0463a"></span>CHAPTER I</div>
  <div style="font:700 300px/.92 Oswald;letter-spacing:.005em;margin-top:22px;color:#efe8dc">SCREAM</div>
  <div style="font:500 58px Oswald;letter-spacing:.14em;margin-top:18px">THE RECORDED EVIDENCE</div>
  <div style="margin-top:44px;font:400 28px 'IBM Plex Mono';letter-spacing:.2em;color:#948c80">POCATELLO, IDAHO &nbsp;·&nbsp; 2006</div>
</div>
<div class="vig"></div><div class="grain" style="opacity:.16"></div>"""
    return page("A1", A_CSS, body)


def A2():
    ux0 = min(r[0] for r in RECTS); ux1 = max(r[0] + r[2] for r in RECTS)
    uy0 = min(r[1] for r in RECTS); uy1 = max(r[1] + r[3] for r in RECTS)
    x0, y0, w0, h0 = ux0, uy0, ux1 - ux0, uy1 - uy0  # the whole quote, both lines
    pw = 2150
    ph = pw * 2420 / 1870
    left, top = 960 - (x0 + w0 / 2) * pw, 540 - (y0 + h0 / 2) * ph
    pg = page_div(pw, "pg")
    css = A_CSS + f"""
.desk {{ position: absolute; inset: 0; background: #0a0a0a; }}
.stage {{ position: absolute; inset: 0; perspective: 2600px; }}
.pg {{ position: absolute; left: {left:.0f}px; top: {top:.0f}px; transform: rotateX(9deg) rotateZ(-2.5deg); transform-origin: {(x0 + w0 / 2) * 100:.1f}% {(y0 + h0 / 2) * 100:.1f}%;
  box-shadow: 0 50px 90px rgba(0,0,0,.75); }}
.hl {{ position: absolute; background: rgba(240,184,40,.6); mix-blend-mode: multiply; border-radius: 4px;
  transform: skewX(-8deg) scaleX(1.02) scaleY(1.3); }}
.light {{ position: absolute; inset: 0; background: radial-gradient(ellipse 52% 34% at 50% 50%, rgba(255,214,160,.05) 0%, rgba(10,8,6,.30) 45%, rgba(6,6,6,.88) 100%); }}
"""
    body = f"""<div class="desk"></div><div class="stage">{pg}</div><div class="light"></div>
<div class="abs" style="left:96px;top:72px">
  <div class="kick">COURT RECORD</div>
  <div style="font:500 30px Oswald;letter-spacing:.1em;margin-top:10px">STATE v. ADAMCIK &nbsp;·&nbsp; IDAHO SUPREME COURT &nbsp;·&nbsp; 2012</div>
  <div style="font:400 22px 'IBM Plex Mono';letter-spacing:.16em;color:#948c80;margin-top:8px">TRANSCRIPT REPRODUCED IN THE OPINION · P. 6</div>
</div>
{subs(SUB_DOC)}<div class="vig" style="opacity:.6"></div><div class="grain"></div>"""
    return page("A2", css, body)


def A3():
    x, y = PIN
    body = f"""
<img class="abs" src="img/P09-A.jpg" style="left:-40px;top:-30px;width:2000px;height:1140px;object-fit:cover">
<div class="abs" style="inset:0;background:linear-gradient(180deg, rgba(0,0,0,.55) 0%, transparent 30%, transparent 62%, rgba(0,0,0,.6) 100%)"></div>
<div class="abs" style="left:96px;top:78px">
  <div class="kick">LOCATION · NOT THE SCENE</div>
  <div style="font:600 92px/1 Oswald;letter-spacing:.02em;margin-top:12px;color:#f3ece0">POCATELLO, IDAHO</div>
  <div style="font:400 26px 'IBM Plex Mono';letter-spacing:.16em;margin-top:14px;color:#cfc7b9">42.86° N &nbsp;·&nbsp; 112.45° W &nbsp;·&nbsp; NEAR THE CITY, 2022</div>
</div>
<div class="cred">PHOTO: CAROL M. HIGHSMITH · LIBRARY OF CONGRESS</div>
{subs(SUB_PHOTO)}<div class="vig" style="opacity:.75"></div><div class="grain"></div>"""
    return page("A3", A_CSS, body)


def A4():
    x, y = PIN
    defs = """<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>"""
    svg = mapsvg("map", defs,
                 focus_attr='fill="#2c2722" stroke="#e2a948" stroke-width="0.55" filter="url(#glow)"',
                 other_attr='fill="#15181a" stroke="#30363a" stroke-width="0.22"',
                 country_attr='fill="#0e1011" stroke="#22272a" stroke-width="0.2"',
                 river_attr='fill="none" stroke="#2c4250" stroke-width="0.3"')
    body = f"""<div class="abs" style="inset:0;background:#0b0d0e"></div>{svg}
<div class="abs" style="inset:0;background:radial-gradient(ellipse 40% 45% at {x / 19.2:.1f}% {y / 10.8:.1f}%, rgba(255,214,150,.10), transparent 70%)"></div>
<div class="abs" style="left:{x - 60:.0f}px;top:{y - 60:.0f}px;width:120px;height:120px;border:2px solid rgba(226,169,72,.35);border-radius:50%"></div>
<div class="abs" style="left:{x - 32:.0f}px;top:{y - 32:.0f}px;width:64px;height:64px;border:2px solid rgba(226,169,72,.7);border-radius:50%"></div>
<div class="abs" style="left:{x - 9:.0f}px;top:{y - 9:.0f}px;width:18px;height:18px;background:#e2a948;border-radius:50%;box-shadow:0 0 22px #e2a948"></div>
<div class="abs" style="left:{x + 70:.0f}px;top:{y - 1:.0f}px;width:150px;height:2px;background:rgba(236,230,218,.6)"></div>
<div class="abs" style="left:{x + 240:.0f}px;top:{y - 52:.0f}px">
  <div style="font:600 76px/1 Oswald;letter-spacing:.03em">POCATELLO</div>
  <div style="font:400 24px 'IBM Plex Mono';letter-spacing:.16em;color:#a59d90;margin-top:10px">IDAHO &nbsp;·&nbsp; 42.86° N, 112.45° W</div>
</div>
<div class="cred">MADE WITH NATURAL EARTH</div>
{subs(SUB_MAP)}<div class="vig" style="opacity:.8"></div><div class="grain"></div>"""
    return page("A4", A_CSS, body)


# ------------------------------------------------------------------------------------------------ B

B_CSS = f"""
body {{ background: #ebe3d3; color: #1d1b19; font-family: 'Libre Franklin', sans-serif; }}
.paper {{ position: absolute; inset: 0; background: url("{PAPER}"); mix-blend-mode: multiply; opacity: .55; }}
.sub {{ position: absolute; left: 50%; bottom: 64px; transform: translateX(-50%); text-align: center; white-space: nowrap;
  font: 600 44px/1.3 'Libre Franklin', sans-serif; color: #fff; background: rgba(22,20,18,.86); padding: 10px 26px 12px; }}
.kick {{ font: 700 24px 'Libre Franklin'; letter-spacing: .26em; color: #b8382a; text-transform: uppercase; }}
.print {{ position: absolute; background: #f7f3ea; padding: 18px; box-shadow: 0 2px 3px rgba(0,0,0,.2), 0 18px 40px rgba(60,40,20,.25); }}
.tape {{ position: absolute; width: 150px; height: 44px; background: rgba(232,220,190,.72); box-shadow: 0 1px 2px rgba(0,0,0,.12); }}
.cap {{ font: italic 500 28px 'Playfair Display'; color: #3a342d; }}
.cred {{ font: 600 17px 'Libre Franklin'; letter-spacing: .14em; color: #6d645a; text-transform: uppercase; }}
.grain {{ opacity: .14; mix-blend-mode: multiply; }}
"""


def B1():
    body = f"""<div class="paper"></div>
<div class="abs" style="left:150px;top:250px;width:980px">
  <div class="kick" style="display:flex;align-items:center;gap:22px">Chapter I<span style="flex:1;height:3px;background:#b8382a"></span></div>
  <div style="font:italic 900 300px/1 'Playfair Display';letter-spacing:-.02em;margin-top:6px">Scream</div>
  <div style="font:italic 500 64px 'Playfair Display';margin-top:6px;color:#3a342d">The recorded evidence</div>
  <div style="margin-top:44px;font:600 26px 'Libre Franklin';letter-spacing:.24em;text-transform:uppercase;color:#6d645a">Pocatello, Idaho &nbsp;—&nbsp; 2006</div>
</div>
<div class="print" style="left:1210px;top:210px;width:560px;transform:rotate(3deg)">
  <img src="img/P08-B.jpg" style="width:100%;display:block">
  <div class="cred" style="margin-top:14px">Archive photo · 1958 · Library of Congress</div>
</div>
<div class="tape" style="left:1420px;top:186px;transform:rotate(-4deg)"></div>
<div class="grain"></div>"""
    return page("B1", B_CSS, body)


def B2():
    x0, y0, w0, h0 = RECTS[0]
    pw = 1500
    ph = pw * 2420 / 1870
    cx, cy = (x0 + w0 / 2) * pw, (y0 + h0 / 2) * ph
    left, top = 40 - x0 * pw * .25, 440 - cy
    ring = (f'<svg class="abs" style="left:{cx - w0 * pw / 2 - 70:.0f}px;top:{cy - 70:.0f}px;overflow:visible" width="{w0 * pw + 140:.0f}" height="170">'
            f'<path d="M 30 92 C 20 30, {w0 * pw * .5:.0f} 8, {w0 * pw + 110:.0f} 40 C {w0 * pw + 160:.0f} 70, {w0 * pw + 100:.0f} 150, '
            f'{w0 * pw * .5:.0f} 150 C 120 152, -10 130, 40 62" fill="none" stroke="#c23b2a" stroke-width="6" stroke-linecap="round" opacity=".9"/>'
            f'<path d="M 46 70 C 120 26, {w0 * pw * .7:.0f} 18, {w0 * pw + 90:.0f} 36" fill="none" stroke="#c23b2a" stroke-width="3" stroke-linecap="round" opacity=".6"/></svg>')
    css = B_CSS + f""".pg {{ position: absolute; left: {left:.0f}px; top: {top:.0f}px; transform: rotate(-2deg);
  box-shadow: 0 2px 3px rgba(0,0,0,.18), 0 20px 50px rgba(60,40,20,.28); }}
.hl {{ position: absolute; }}
"""
    body = f"""<div class="paper"></div>{page_div(pw, 'pg', ring)}
<div class="abs" style="left:1290px;top:150px;width:540px">
  <div class="kick">Idaho Supreme Court · 2012</div>
  <div style="font:italic 500 30px 'Playfair Display';color:#3a342d;margin-top:10px">State v. Adamcik, page 6</div>
  <div style="font:italic 700 66px/1.12 'Playfair Display';margin-top:46px">“{QUOTE}”</div>
  <div class="cred" style="margin-top:28px">Transcript as reproduced in the court’s opinion</div>
</div>
{subs(SUB_DOC)}<div class="grain"></div>"""
    return page("B2", css, body)


def B3():
    body = f"""<div class="paper"></div>
<div class="print" style="left:180px;top:70px;width:1560px;transform:rotate(-1deg)">
  <img src="img/P09-B.jpg" style="width:100%;height:690px;object-fit:cover;display:block">
  <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:16px">
    <div class="cap">Near Pocatello, Idaho, 2022. <span style="font-style:normal;font-weight:700;color:#b8382a">Location only — not the scene.</span></div>
    <div class="cred">Carol M. Highsmith · Library of Congress</div>
  </div>
</div>
<div class="tape" style="left:250px;top:44px;transform:rotate(-8deg)"></div>
<div class="tape" style="left:1560px;top:50px;transform:rotate(6deg)"></div>
{subs(SUB_PHOTO)}<div class="grain"></div>"""
    return page("B3", B_CSS, body)


def B4():
    x, y = PIN
    defs = """<pattern id="hatch" width="1.1" height="1.1" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<line x1="0" y1="0" x2="0" y2="1.1" stroke="#1d1b19" stroke-width=".22"/></pattern>"""
    svg = mapsvg("map", defs,
                 focus_attr='fill="url(#hatch)" stroke="#1d1b19" stroke-width="0.5"',
                 other_attr='fill="none" stroke="#6d645a" stroke-width="0.16"',
                 country_attr='fill="rgba(29,27,25,.05)" stroke="#8d847a" stroke-width="0.14" stroke-dasharray="0.8 0.6"',
                 river_attr='fill="none" stroke="#5f7d93" stroke-width="0.32"')
    body = f"""<div class="paper"></div>{svg}
<svg class="abs" style="left:{x - 60:.0f}px;top:{y - 52:.0f}px;overflow:visible" width="120" height="104">
  <path d="M 18 54 C 14 18, 92 4, 106 42 C 118 80, 60 104, 30 86 C 12 74, 20 44, 40 32" fill="none" stroke="#c23b2a" stroke-width="5" stroke-linecap="round"/></svg>
<div class="abs" style="left:{x - 8:.0f}px;top:{y - 8:.0f}px;width:16px;height:16px;background:#c23b2a;border-radius:50%"></div>
<div class="abs" style="left:{x + 90:.0f}px;top:{y - 70:.0f}px">
  <div style="font:italic 700 82px/1 'Playfair Display'">Pocatello</div>
  <div class="kick" style="color:#1d1b19;margin-top:10px">Idaho · 42.86° N, 112.45° W</div>
</div>
<div class="abs" style="left:{to_screen(*D['state_centroid'])[0] - 150:.0f}px;width:300px;text-align:center;top:{to_screen(*D['state_centroid'])[1] - 80:.0f}px;font:700 30px 'Libre Franklin';letter-spacing:.6em;padding-left:.6em;color:#1d1b19;background:rgba(235,227,211,.85)">IDAHO</div>
<div class="cred abs" style="right:96px;bottom:24px">Made with Natural Earth</div>
{subs(SUB_MAP)}<div class="grain"></div>"""
    return page("B4", B_CSS, body)


# ------------------------------------------------------------------------------------------------ C

C_CSS = """
body { background: #050505; color: #f3e9d4; font-family: 'Courier Prime', monospace; }
.sub { position: absolute; left: 0; right: 0; bottom: 62px; text-align: center; font: 600 46px/1.28 Inter, sans-serif;
  color: #fff; text-shadow: 0 2px 3px #000, 0 0 20px rgba(0,0,0,.8); }
.strip { position: absolute; left: 150px; right: 150px; top: -40px; bottom: -40px; background: #17110c;
  box-shadow: 0 0 0 1px #2a1f16; }
.perf { position: absolute; width: 34px; height: 48px; border-radius: 6px; background: #050505; }
.gate { position: absolute; left: 250px; right: 250px; top: 70px; height: 860px; overflow: hidden; border-radius: 14px; }
.edge { position: absolute; font: 700 20px 'Courier Prime'; letter-spacing: .3em; color: rgba(232,170,90,.55); writing-mode: vertical-rl; }
.label { font: 400 26px 'Courier Prime'; letter-spacing: .14em; color: #f3e9d4; }
.cred { position: absolute; right: 96px; bottom: 22px; font: 400 18px 'Courier Prime'; letter-spacing: .14em; color: rgba(243,233,212,.5); }
.dust { position: absolute; inset: 0; pointer-events: none; }
"""


def perfs():
    out = []
    for i in range(-1, 14):
        y = i * 84 + 10
        out.append(f'<div class="perf" style="left:186px;top:{y}px"></div><div class="perf" style="right:186px;top:{y}px"></div>')
    out.append('<div class="edge" style="left:160px;top:300px">SAFETY FILM · 14A</div>'
               '<div class="edge" style="right:160px;top:540px">▸ 15</div>')
    return "".join(out)


def dust(seed):
    import random
    r = random.Random(seed)
    specks = "".join(f'<circle cx="{r.uniform(260, 1660):.0f}" cy="{r.uniform(80, 920):.0f}" r="{r.uniform(.8, 2.6):.1f}" fill="#000" opacity="{r.uniform(.3, .7):.2f}"/>'
                     for _ in range(26))
    hair = f'<path d="M {r.uniform(400, 1500):.0f} {r.uniform(100, 400):.0f} q 30 40 10 90 t 20 70" stroke="#000" stroke-width="1.4" fill="none" opacity=".45"/>'
    scratch = f'<line x1="{r.uniform(500, 1400):.0f}" y1="70" x2="{r.uniform(500, 1400):.0f}" y2="930" stroke="rgba(255,250,235,.10)" stroke-width="2"/>'
    return f'<svg class="dust" width="1920" height="1080">{specks}{hair}{scratch}</svg>'


def film(inner, seed):
    return f"""<div class="strip"></div>{perfs()}<div class="gate">{inner}
<div class="abs" style="inset:0;background:radial-gradient(ellipse 70% 70% at 50% 48%, rgba(255,236,200,.06), transparent 60%, rgba(0,0,0,.55) 100%)"></div>
</div>
<div class="abs" style="left:250px;right:250px;top:-30px;height:82px;border-radius:0 0 14px 14px;overflow:hidden;opacity:.45">{inner}</div>
{dust(seed)}"""


def C1():
    inner = """<div class="abs" style="inset:0;background:radial-gradient(ellipse 65% 65% at 50% 50%, #221c16 0%, #0b0908 80%)"></div>
<div class="abs" style="left:110px;right:110px;top:90px;bottom:90px;border:3px solid rgba(243,233,212,.75)"></div>
<div class="abs" style="left:126px;right:126px;top:106px;bottom:106px;border:1px solid rgba(243,233,212,.45)"></div>
<div class="abs" style="left:0;right:0;top:250px;text-align:center">
  <div style="font:600 30px 'Cormorant Garamond';letter-spacing:.5em;color:#e8b46a">CHAPTER I</div>
  <div style="font:600 200px/1 'Cormorant Garamond';letter-spacing:.06em;margin-top:24px">SCREAM</div>
  <div style="font:italic 500 58px 'Cormorant Garamond';margin-top:8px;color:#e9dcc2">The Recorded Evidence</div>
  <div style="margin:34px auto 0;width:120px;height:1px;background:rgba(243,233,212,.6)"></div>
  <div style="font:400 26px 'Courier Prime';letter-spacing:.3em;margin-top:30px;color:#bfb29a">POCATELLO, IDAHO · 2006</div>
</div>"""
    return page("C1", C_CSS, film(inner, 1) + '<div class="grain" style="opacity:.2"></div>')


def C2():
    ux0 = min(r[0] for r in RECTS); ux1 = max(r[0] + r[2] for r in RECTS)
    uy0 = min(r[1] for r in RECTS); uy1 = max(r[1] + r[3] for r in RECTS)
    pw = 2300
    ph = pw * 2420 / 1870
    left, top = 960 - (ux0 + ux1) / 2 * pw, 470 - (uy0 + uy1) / 2 * ph
    gx, gy = left + ux0 * pw - 40, top + uy0 * ph - 30
    gw, gh = (ux1 - ux0) * pw + 80, (uy1 - uy0) * ph + 60
    css = C_CSS + f""".pg {{ position: absolute; left: {left}px; top: {top}px; }}
.hl {{ position: absolute; }}
.cut {{ position: absolute; left: {gx:.0f}px; top: {gy:.0f}px; width: {gw:.0f}px; height: {gh:.0f}px; border-radius: 14px;
  box-shadow: 0 0 0 3000px rgba(5,5,5,.84), 0 0 40px 10px rgba(5,5,5,.55) inset; }}
.beam {{ position: absolute; inset: 0; background: radial-gradient(ellipse 34% 16% at {(gx + gw / 2) / 19.2:.1f}% {(gy + gh / 2) / 10.8:.1f}%, rgba(255,214,150,.22), transparent 70%); mix-blend-mode: screen; }}
"""
    body = f"""<div class="abs" style="inset:0;background:#0d0b09"></div>{page_div(pw, 'pg')}
<div class="cut"></div><div class="beam"></div>
<div class="abs" style="left:96px;top:70px">
  <div style="font:600 26px 'Cormorant Garamond';letter-spacing:.42em;color:#e8b46a">THE COURT RECORD</div>
  <div class="label" style="margin-top:12px">STATE v. ADAMCIK — IDAHO SUPREME COURT — 2012 — P. 6</div>
</div>
{subs(SUB_DOC)}<div class="grain" style="opacity:.18"></div>"""
    return page("C2", css, body)


def C3():
    inner = '<img class="abs" src="img/P09-C.jpg" style="inset:0;width:100%;height:100%;object-fit:cover">'
    body = film(inner, 3) + f"""
<div class="abs label" style="left:290px;top:110px;background:rgba(5,5,5,.6);padding:8px 16px">LOCATION — NEAR POCATELLO, IDAHO — 2022 — NOT THE SCENE</div>
<div class="cred">PHOTO: CAROL M. HIGHSMITH · LIBRARY OF CONGRESS</div>
{subs(SUB_PHOTO)}<div class="grain" style="opacity:.2"></div>"""
    return page("C3", C_CSS, body)


def C4():
    x, y = PIN
    defs = """<filter id="halo"><feGaussianBlur stdDeviation=".7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>"""
    svg = mapsvg("map", defs,
                 focus_attr='fill="rgba(243,233,212,.16)" stroke="#f3e9d4" stroke-width="0.5" filter="url(#halo)"',
                 other_attr='fill="none" stroke="rgba(243,233,212,.32)" stroke-width="0.18"',
                 country_attr='fill="none" stroke="rgba(243,233,212,.15)" stroke-width="0.15"',
                 river_attr='fill="none" stroke="rgba(232,180,106,.45)" stroke-width="0.25"')
    # the map lives inside the gate, so shift the whole SVG into gate space
    inner = f'<div class="abs" style="left:-250px;top:-70px;width:1920px;height:1080px">{svg}</div>'
    body = film(inner, 4) + f"""
<div class="abs" style="left:{x - 40:.0f}px;top:{y - 1:.0f}px;width:80px;height:2px;background:#e8b46a"></div>
<div class="abs" style="left:{x - 1:.0f}px;top:{y - 40:.0f}px;width:2px;height:80px;background:#e8b46a"></div>
<div class="abs" style="left:{x - 18:.0f}px;top:{y - 18:.0f}px;width:36px;height:36px;border:2px solid #e8b46a;border-radius:50%"></div>
<div class="abs" style="left:{x + 70:.0f}px;top:{y - 64:.0f}px">
  <div style="font:600 84px/1 'Cormorant Garamond';letter-spacing:.08em">POCATELLO</div>
  <div class="label" style="margin-top:6px;color:#bfb29a">IDAHO — 42.86° N, 112.45° W</div>
</div>
<div class="cred">MADE WITH NATURAL EARTH</div>
{subs(SUB_MAP)}<div class="grain" style="opacity:.2"></div>"""
    return page("C4", C_CSS, body)


for fn in (A1, A2, A3, A4, B1, B2, B3, B4, C1, C2, C3, C4):
    open(os.path.join(HERE, f"{fn.__name__}.html"), "w", encoding="utf-8").write(fn())
print("wrote 12 frames")
