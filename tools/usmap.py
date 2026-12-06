#!/usr/bin/env python3
"""Vector maps of the contiguous United States from Natural Earth, for MG01 map shots.

Projects Natural Earth states, neighbouring countries and rivers with an Albers equal-area conic (the
usual projection for the lower 48), simplifies them for the screen, and returns SVG markup plus the
boxes a camera needs: the whole country, one state, and a point. Used by tools/build_chapter.py.

  python3 tools/usmap.py films/<slug> Idaho 42.8622 -112.4506   # writes a test SVG to stdout
"""

import math
import os
import sys

import shapefile
from shapely.geometry import box, shape
from shapely.ops import transform

PHI1, PHI2, PHI0, LAM0 = map(math.radians, (29.5, 45.5, 37.5, -96.0))
N = (math.sin(PHI1) + math.sin(PHI2)) / 2
C = math.cos(PHI1) ** 2 + 2 * N * math.sin(PHI1)
RHO0 = math.sqrt(C - 2 * N * math.sin(PHI0)) / N
R = 1000.0
VIEW = box(-128, 22, -64, 51)  # lon/lat window drawn around the lower 48


def project(lon, lat):
    lam, phi = math.radians(lon), math.radians(lat)
    rho = math.sqrt(max(C - 2 * N * math.sin(phi), 0)) / N
    th = N * (lam - LAM0)
    return R * rho * math.sin(th), -R * (RHO0 - rho * math.cos(th))


def _proj_geom(g):
    return transform(lambda xs, ys, zs=None: tuple(zip(*[project(x, y) for x, y in zip(xs, ys)])), g)


def _path(g, prec=1):
    out = []
    geoms = getattr(g, "geoms", [g])
    for p in geoms:
        if p.is_empty:
            continue
        if p.geom_type == "Polygon":
            rings = [p.exterior, *p.interiors]
        elif p.geom_type == "LineString":
            rings = [p]
        else:
            continue
        for r in rings:
            cs = list(r.coords)
            out.append("M" + " L".join(f"{x:.{prec}f} {y:.{prec}f}" for x, y in cs) + ("Z" if p.geom_type == "Polygon" else ""))
    return "".join(out)


def _read(path, keep):
    rd = shapefile.Reader(path)
    fields = [f[0] for f in rd.fields[1:]]
    for sr in rd.iterShapeRecords():
        rec = dict(zip(fields, sr.record))
        if keep(rec):
            yield rec, shape(sr.shape.__geo_interface__)


def build(film, state_name, tol=0.35):
    """Return dict with svg body (paths), bounds of the lower 48 and of the state, in SVG units."""
    base = os.path.join(film, "research", "maps")
    states, focus, countries, rivers = [], None, [], []
    st_dir = os.path.join(base, "ne_10m_admin_1_states_provinces_lakes", "ne_10m_admin_1_states_provinces_lakes.shp")
    for rec, g in _read(st_dir, lambda r: r.get("iso_a2") == "US" and r.get("name") not in ("Alaska", "Hawaii")):
        pg = _proj_geom(g.intersection(VIEW)).simplify(tol)
        states.append((rec["name"], pg))
        if rec["name"] == state_name:
            focus = pg
    if focus is None:
        sys.exit(f"no state named {state_name!r} in Natural Earth")
    co_dir = os.path.join(base, "ne_50m_admin_0_countries_lakes", "ne_50m_admin_0_countries_lakes.shp")
    for rec, g in _read(co_dir, lambda r: r.get("ADMIN") in ("Canada", "Mexico")):
        countries.append(_proj_geom(g.intersection(VIEW)).simplify(tol))
    rv_dir = os.path.join(base, "ne_10m_rivers_lake_centerlines", "ne_10m_rivers_lake_centerlines.shp")
    fb = focus.bounds
    pad = max(fb[2] - fb[0], fb[3] - fb[1]) * 0.6
    near = box(fb[0] - pad, fb[1] - pad, fb[2] + pad, fb[3] + pad)
    for rec, g in _read(rv_dir, lambda r: (r.get("scalerank") or 99) <= 6):
        pg = _proj_geom(g.intersection(VIEW))
        if pg.is_empty or not pg.intersects(near):
            continue
        rivers.append((rec.get("name") or "", pg.intersection(near).simplify(tol / 2)))
    us = [g for _, g in states]
    minx = min(g.bounds[0] for g in us); miny = min(g.bounds[1] for g in us)
    maxx = max(g.bounds[2] for g in us); maxy = max(g.bounds[3] for g in us)
    return {
        "countries": "".join(f'<path d="{_path(g)}"/>' for g in countries),
        "states": "".join(f'<path data-name="{n}" d="{_path(g)}"/>' for n, g in states if n != state_name),
        "focus": f'<path d="{_path(focus)}"/>',
        "rivers": "".join(f'<path d="{_path(g)}"/>' for _, g in rivers),
        "us_bounds": (minx, miny, maxx - minx, maxy - miny),
        "state_bounds": (fb[0], fb[1], fb[2] - fb[0], fb[3] - fb[1]),
        "state_centroid": (focus.centroid.x, focus.centroid.y),
    }


if __name__ == "__main__":
    film, st, lat, lon = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    m = build(film, st)
    x, y, w, h = m["us_bounds"]
    px, py = project(lon, lat)
    print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="1600">'
          f'<g fill="#1b1f21" stroke="#555" stroke-width="0.4">{m["countries"]}</g>'
          f'<g fill="#282d2f" stroke="#777" stroke-width="0.4">{m["states"]}</g>'
          f'<g fill="#3a4043" stroke="#e4e0d7" stroke-width="0.8">{m["focus"]}</g>'
          f'<g fill="none" stroke="#4a6070" stroke-width="0.5">{m["rivers"]}</g>'
          f'<circle cx="{px}" cy="{py}" r="3" fill="#a9544d"/></svg>')
