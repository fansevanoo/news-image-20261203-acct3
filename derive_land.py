"""Derive simplified world land polygons from public GeoJSON (johan/world.geo.json,
Natural Earth-derived country outlines) into land.py for the news-image entry.
Stdlib only. Run once; output is deterministic.
"""
import json, math

SRC = "/tmp/countries.geo.json"
OUT = "/home/hatch/workspace/makefun/news-image-20261203-acct3/land.py"

def simplify(ring, step):
    # keep every step-th point, always keep first/last
    if len(ring) <= step:
        return ring
    out = ring[::step]
    if out[-1] != ring[-1]:
        out.append(ring[-1])
    return out

def area(ring):
    a = 0.0
    for i in range(len(ring)):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % len(ring)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0

data = json.load(open(SRC))
polys = []
for feat in data["features"]:
    g = feat["geometry"]
    if g is None:
        continue
    rings = []
    if g["type"] == "Polygon":
        rings = g["coordinates"]
    elif g["type"] == "MultiPolygon":
        for p in g["coordinates"]:
            rings.extend(p)
    for ring in rings:
        if len(ring) < 4:
            continue
        if area(ring) < 4.0:  # drop tiny islands (in deg^2)
            continue
        step = 2 if len(ring) < 120 else 3
        r = simplify(ring, step)
        polys.append([(round(x, 1), round(y, 1)) for x, y in r])

# drop Antarctica (keeps map compact, like top entries)
polys = [p for p in polys if not all(y < -60 for _, y in p)]

total = sum(len(p) for p in polys)
with open(OUT, "w") as f:
    f.write('"""Simplified world land polygons, derived from public Natural Earth-based\nGeoJSON (johan/world.geo.json, CC0-ish public data). Coordinates are (lon, lat).\nAntarctica dropped; tiny islands dropped. Deterministic output.\n"""\n\n')
    f.write("POLYS = [\n")
    for p in polys:
        f.write("    " + repr(p) + ",\n")
    f.write("]\n")
print(f"{len(polys)} polygons, {total} points -> {OUT}")
