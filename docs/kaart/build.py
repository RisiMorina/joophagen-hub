"""Step 2 of the map build: simplify the downloaded data with mapshaper and write the map into the pages.

    python docs/kaart/fetch.py    (once: downloads into docs/kaart/data/, git-ignored)
    python docs/kaart/build.py    (needs Node for npx mapshaper, and shapely: pip install shapely)

Writes the generated part of the map between the "kaart:begin" and "kaart:end" marks in index.html
(the svg geometry with the route of the car, the town names and road shields) and css/hub.css (the size of the
view and the badge positions), and the share-image map in docs/og-image.html (without the route). Never edit between the marks; change this script.

Projection: RD New (EPSG:28992) throughout. The view is fixed in RD metres (VIEW); one svg unit is UNIT metres,
so the svg is a plain scaled copy of RD with y flipped. Everything placed over the map (badges, town names,
shields) is positioned in percent of the view, so it stays on the right spot at every size.
"""
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = HERE / "data"

# The view (RD metres: west, south, east, north): gemeente Epe whole, and Deventer's lesson area with room around it
# (since 17 December 2026 it reaches Zutphen in the south and Nieuw Heeten in the east; the area ends 1.6 km above the
# bottom edge and 1.7 km before the right one). The route of the car dips to 467.7 km, well inside.
VIEW = (185000, 458500, 224000, 490500)
UNIT = 20                       # metres per svg unit
# The share image: wider, to fill its 1200 x 520 map area (the same 2.31 : 1).
OG_VIEW = (168500, 459000, 240000, 490000)

NEIGHBOURS = ["Deventer", "Epe", "Apeldoorn", "Voorst", "Olst-Wijhe", "Heerde", "Raalte", "Lochem", "Rijssen-Holten",
              "Zutphen", "Brummen"]
SIMPLIFY = "interval=40"        # metres; finer than one screen pixel at the widest map (about 35 m per px)

# Deventer's lesson area (Sabine, 17 December 2026): one soft outline around the places in AREA (fetch.py plaatsen).
# A concave hull (shapely, ratio HULL_RATIO: 0 hugs the points, 1 is the convex hull), buffered by BUFFER, then
# smoothed: a closing (CLOSE) fills the narrow bays, an opening (OPEN) rounds the bulges, and a Gaussian over the edge
# (SIGMA, sampled every STEP metres) takes out the last corners, so it reads as a region drawn by hand. Every place
# keeps at least BUFFER to the edge (checked; the outline grows a little where the smoothing came closer).
AREA = ["Deventer", "Diepenveen", "Schalkhaar", "Lettele", "Epse",
        "Oene", "Welsum", "Olst", "Wesepe", "Heeten", "Nieuw Heeten", "Okkenbroek", "Nijbroek", "Terwolde",
        "Twello", "Wilp", "Bathmen", "Gorssel", "Joppe", "Harfsen", "Voorst", "Eefde", "Zutphen"]
FURTHER = ["Apeldoorn", "Vaassen"]   # Deventer comes here too, but they lie further out: a ringed dot, not in the area
HULL_RATIO, BUFFER, CLOSE, OPEN, SIGMA, STEP = 0.3, 1500, 3000, 1200, 1500, 100
# How each place is written on the map: "r" name right of the dot, "l" left, "t" above it, "" dot only. A name near
# the edge of the area points inward, so the outline never runs through it (check-map.js: namesOnOutline). Names show
# from 700px; on phones only the dots, except KEEP. No dot for Deventer and Schalkhaar (the Deventer badge stands
# there: Schalkhaar's dot would touch it) nor for Vaassen: its village centre is 1.2 km from the Vaassen school,
# under the red badge at every size.
PLACE_NAMES = {"Oene": "", "Welsum": "", "Olst": "r", "Wesepe": "r", "Heeten": "r", "Nieuw Heeten": "l",
               "Okkenbroek": "l", "Lettele": "r", "Bathmen": "l", "Diepenveen": "r",
               "Terwolde": "", "Nijbroek": "", "Twello": "t", "Wilp": "", "Epse": "r", "Joppe": "l", "Harfsen": "l",
               "Gorssel": "l", "Eefde": "l", "Voorst": "t", "Zutphen": "t", "Apeldoorn": "l"}
KEEP = ["Zutphen"]


def mapshaper(*args):
    cmd = "npx -y mapshaper " + " ".join(args)
    print(">", cmd)
    subprocess.run(cmd, shell=True, check=True, cwd=HERE)


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def chains(segs):
    """Join line segments that share end points into continuous chains."""
    key = lambda p: (round(p[0]), round(p[1]))
    by_start = {}
    for i, s in enumerate(segs):
        by_start.setdefault(key(s[0]), []).append(i)
    ends = {key(s[-1]) for s in segs}
    used, out = set(), []
    for i, s in enumerate(segs):
        if i in used or key(s[0]) in ends:
            continue
        c = list(s); used.add(i)
        while True:
            nxt = [j for j in by_start.get(key(c[-1]), []) if j not in used]
            if not nxt:
                break
            used.add(nxt[0]); c += segs[nxt[0]][1:]
        out.append(c)
    for i, s in enumerate(segs):   # loops or leftovers
        if i not in used:
            out.append(list(s))
    return out


def prepare_lines():
    """One chain per motorway (OSM has one way per direction; at this scale they are one line) and the IJssel."""
    feats = []
    roads = load("snelwegen.geojson")["features"]
    for ref in ["A1", "A50"]:
        c = max(chains([f["geometry"]["coordinates"] for f in roads if f["properties"]["ref"] == ref]), key=len)
        feats.append({"type": "Feature", "properties": {"soort": "weg", "ref": ref},
                      "geometry": {"type": "LineString", "coordinates": c}})
    river = load("ijssel.geojson")["features"]
    for c in chains([f["geometry"]["coordinates"] for f in river]):
        feats.append({"type": "Feature", "properties": {"soort": "water"},
                      "geometry": {"type": "LineString", "coordinates": c}})
    (DATA / "lijnen.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")


def simplify():
    w, s, e, n = (min(VIEW[0], OG_VIEW[0]), min(VIEW[1], OG_VIEW[1]), max(VIEW[2], OG_VIEW[2]), max(VIEW[3], OG_VIEW[3]))
    m = 3000   # clip a little outside both views, so no line ends inside them
    bbox = f"bbox={w - m},{s - m},{e + m},{n + m}"
    flt = '"' + json.dumps(NEIGHBOURS).replace('"', "'") + '.indexOf(naam) > -1"'
    mapshaper("-i data/gemeenten.geojson", "-filter", flt, "-simplify", SIMPLIFY, "keep-shapes",
              "-o data/gemeenten-s.geojson precision=1 force")
    mapshaper("-i data/gemeenten-s.geojson", "-lines", "-clip", bbox, "-o data/grenzen-s.geojson precision=1 force")
    mapshaper("-i data/lijnen.geojson", "-clip", bbox, "-simplify", SIMPLIFY, "-o data/lijnen-s.geojson precision=1 force")
    mapshaper("-i data/route.geojson", "-simplify", SIMPLIFY, "-o data/route-s.geojson precision=1 force")


class View:
    def __init__(self, box):
        self.w, self.s, self.e, self.n = box
        self.W = round((self.e - self.w) / UNIT)
        self.H = round((self.n - self.s) / UNIT)

    def u(self, p):                       # RD -> svg units (integers)
        return round((p[0] - self.w) / UNIT), round((self.n - p[1]) / UNIT)

    def pct(self, p):                     # RD -> percent of the view
        return round((p[0] - self.w) / (self.e - self.w) * 100, 2), round((self.n - p[1]) / (self.n - self.s) * 100, 2)

    def path(self, lines, close=False):
        out = []
        for line in lines:
            pts = [self.u(p) for p in line]
            pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
            if close and len(pts) > 1 and pts[0] == pts[-1]:
                pts = pts[:-1]
            if len(pts) < 2:
                continue
            d = f"M{pts[0][0]} {pts[0][1]}"
            prev = pts[0]
            run = []
            for p in pts[1:]:
                dx, dy = p[0] - prev[0], p[1] - prev[1]
                run.append(f"{dx}" + (f"{dy}" if dy < 0 else f" {dy}"))
                prev = p
            d += "l" + " ".join(run).replace(" -", "-")
            out.append(d + ("z" if close else ""))
        return "".join(out)


def parts(geom):
    """The lines of a LineString or MultiLineString (clipping can split a line in two)."""
    return [geom["coordinates"]] if geom["type"] == "LineString" else geom["coordinates"]


def rings(geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return [poly[0] for poly in polys]


def at_y(line, y):
    """x where a roughly north-south line crosses y."""
    for a, b in zip(line, line[1:]):
        if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
            t = (y - a[1]) / (b[1] - a[1])
            return a[0] + t * (b[0] - a[0])
    raise ValueError("no crossing")


def at_x(line, x):
    for a, b in zip(line, line[1:]):
        if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]:
            t = (x - a[0]) / (b[0] - a[0])
            return a[1] + t * (b[1] - a[1])
    raise ValueError("no crossing")


def lesgebied():
    """Deventer's lesson area as one smooth polygon in RD, and the smallest distance from a place to its edge."""
    import numpy as np
    import shapely
    from shapely.geometry import MultiPoint, Point, Polygon
    pl = {f["properties"]["naam"]: f["geometry"]["coordinates"] for f in load("lesplaatsen.geojson")["features"]}
    pts = [Point(pl[n]) for n in AREA]
    g = shapely.concave_hull(MultiPoint(pts), ratio=HULL_RATIO).buffer(BUFFER, quad_segs=24)
    g = g.buffer(CLOSE, quad_segs=24).buffer(-CLOSE, quad_segs=24)    # closing: fill the narrow bays
    g = g.buffer(-OPEN, quad_segs=24).buffer(OPEN, quad_segs=24)      # opening: round the bulges
    ring = g.exterior                                                 # Gaussian along the edge
    n = int(ring.length // STEP)
    xy = np.array([ring.interpolate(i * ring.length / n).coords[0] for i in range(n)])
    k = int(3 * SIGMA / STEP)
    w = np.exp(-0.5 * (np.arange(-k, k + 1) * STEP / SIGMA) ** 2); w /= w.sum()
    g = Polygon(np.stack([np.convolve(np.r_[xy[-k:, j], xy[:, j], xy[:k, j]], w, mode="valid") for j in (0, 1)], 1))
    g = g.simplify(30)
    d = min(g.exterior.distance(p) if g.contains(p) else -g.exterior.distance(p) for p in pts)
    if d < BUFFER:                                                    # the smoothing came closer than BUFFER: grow back
        g = g.buffer(BUFFER - d + 40, quad_segs=24).simplify(30)
        d = min(g.exterior.distance(p) for p in pts)
    (DATA / "lesgebied.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature",
        "properties": {"naam": "lesgebied Deventer"}, "geometry": shapely.geometry.mapping(g)}]}), encoding="utf-8")
    return [list(g.exterior.coords)], d


def geometry(view):
    gm = {f["properties"]["naam"]: f["geometry"] for f in load("gemeenten-s.geojson")["features"]}
    area, _ = lesgebied()
    borders = [c for f in load("grenzen-s.geojson")["features"] if f["geometry"] for c in parts(f["geometry"])]
    lines = [f for f in load("lijnen-s.geojson")["features"] if f["geometry"]]
    water = [c for f in lines if f["properties"]["soort"] == "water" for c in parts(f["geometry"])]
    roads = {f["properties"]["ref"]: parts(f["geometry"]) for f in lines if f["properties"]["soort"] == "weg"}
    return {
        "borders": view.path(chains(borders)),
        "water": view.path(water),
        "roads": view.path([c for r in roads.values() for c in r]),
        "deventer": view.path(area, close=True),
        "epe": view.path(rings(gm["Epe"]), close=True),
        "route": view.path([c for f in load("route-s.geojson")["features"] for c in parts(f["geometry"])]),
        "roads_raw": roads,
    }


def svg_inner(view, g, indent, route=False):
    i = " " * indent
    # The route of the car (page only): a white edge under the outlines (it takes the motorway's line away where the car
    # drove, so the dots show there too), the dotted line on top, and a copy in a mask that js/map-car.js uncovers behind the car.
    car = [
        f'{i}<defs>',
        f'{i}  <mask id="map-route-reveal" maskUnits="userSpaceOnUse" x="0" y="0" width="{view.W}" height="{view.H}">',
        f'{i}    <path class="map-route-mask" pathLength="1" d="{g["route"]}"/>',
        f'{i}  </mask>',
        f'{i}</defs>',
    ] if route else []
    return "\n".join(car + [
        f'{i}<g class="map-base">',
        f'{i}  <path class="map-water" d="{g["water"]}"/>',
        f'{i}  <path class="map-borders" d="{g["borders"]}"/>',
        f'{i}  <path class="map-roads" d="{g["roads"]}"/>',
        f'{i}</g>',
    ] + ([f'{i}<path class="map-route-edge" d="{g["route"]}"/>'] if route else []) + [
        f'{i}<path class="region region--deventer" pathLength="1" d="{g["deventer"]}"/>',
        f'{i}<path class="region region--epe" pathLength="1" d="{g["epe"]}"/>',
    ] + ([f'{i}<path class="map-route" d="{g["route"]}"/>'] if route else []))


def labels(view, g, indent):
    """Town names and places (OSM place points) and the two road shields, as HTML over the map."""
    i = " " * indent
    towns = {f["properties"]["naam"]: f["geometry"]["coordinates"] for f in load("plaatsen.geojson")["features"]}
    places = {f["properties"]["naam"]: f["geometry"]["coordinates"] for f in load("lesplaatsen.geojson")["features"]}
    out = []
    # Epe in grey, to the left of its dot: the A50 runs just east of it. It is not one of Deventer's places.
    x, y = view.pct(towns["Epe"])
    out.append(f'{i}<span class="map-town map-town--l" style="--x: {x}; --y: {y}">Epe</span>')
    # Deventer's places: an orange dot each, with the name where it fits (PLACE_NAMES). Further places get a ring.
    # Sorted west to east, so the reading order follows the map.
    names = sorted((n for n in AREA + FURTHER if n in PLACE_NAMES), key=lambda n: places[n][0])
    for name in names:
        side = PLACE_NAMES[name]
        cls = ["map-town", "map-town--les"] + (["map-town--ring"] if name in FURTHER else []) \
            + ([f"map-town--{side}"] if side in ("l", "t") else []) + (["map-town--keep"] if name in KEEP else [])
        x, y = view.pct(places[name])
        text = f'<span class="map-town-name">{name}</span>' if side else ""
        out.append(f'{i}<span class="{" ".join(cls)}" style="--x: {x}; --y: {y}">{text}</span>')
    # Shields: on the A50 between Vaassen and Apeldoorn, on the A1 near the right edge (clear of Bathmen and Harfsen).
    a50 = max(g["roads_raw"]["A50"], key=len); a1 = max(g["roads_raw"]["A1"], key=len)
    y50 = 473500; x1 = 222600
    sx, sy = view.pct((at_y(a50, y50), y50))
    out.append(f'{i}<span class="map-shield" style="--x: {sx}; --y: {sy}">A50</span>')
    sx, sy = view.pct((x1, at_x(a1, x1)))
    out.append(f'{i}<span class="map-shield" style="--x: {sx}; --y: {sy}">A1</span>')
    return "\n".join(out)


def badge_css(view, page=False):
    adr = {f["properties"]["school"]: f["geometry"]["coordinates"] for f in load("adressen.geojson")["features"]}
    out = [f".map {{ --vbw: {view.W}; --vbh: {view.H}; --ratio: {view.W / view.H:.4f}; }}"] if page else []
    for school in ["deventer", "vaassen"]:
        x, y = view.pct(adr[school])
        out.append(f".stop--{school} {{ --bx: {x}; --by: {y}; }}")
    return "\n".join(out)


def replace_between(path, begin, end, text):
    src = path.read_text(encoding="utf-8")
    pat = re.compile(r"(" + re.escape(begin) + r")(.*?)(" + re.escape(end) + r")", re.S)
    if not pat.search(src):
        sys.exit(f"marks not found in {path.name}: {begin}")
    new = pat.sub(lambda m: m.group(1) + "\n" + text + "\n" + m.group(3), src, count=1)
    # keep the indent of the end mark
    path.write_text(new, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


def main():
    if "--no-mapshaper" not in sys.argv:
        prepare_lines()
        simplify()
    view = View(VIEW)
    g = geometry(view)
    print(f"view {view.W} x {view.H} svg units ({UNIT} m each); lesson area: every place at least {lesgebied()[1]:.0f} m inside")
    index = ROOT / "index.html"
    replace_between(index, "<!-- kaart:begin svg -->", "        <!-- kaart:end svg -->",
                    f'        <svg class="map-svg" viewBox="0 0 {view.W} {view.H}" aria-hidden="true" focusable="false">\n'
                    + svg_inner(view, g, 10, route=True) + "\n        </svg>")
    replace_between(index, "<!-- kaart:begin labels -->", "        <!-- kaart:end labels -->", labels(view, g, 8))
    replace_between(ROOT / "css" / "hub.css", "/* kaart:begin badges */", "/* kaart:end badges */", badge_css(view, page=True))
    og = ROOT / "docs" / "og-image.html"
    if "kaart:begin" in og.read_text(encoding="utf-8"):
        ov = View(OG_VIEW)
        og_g = geometry(ov)
        # Deventer's places as orange dots (no names: too small to read in a feed), so the area reads as villages.
        places = {f["properties"]["naam"]: f["geometry"]["coordinates"] for f in load("lesplaatsen.geojson")["features"]}
        r = round(4.5 * ov.W / 1200)                                        # 4.5 px on the 1200 px image
        dots = "\n".join('      <circle cx="{}" cy="{}" r="{}"/>'.format(*ov.u(places[n]), r)
                         for n in AREA if n != "Deventer")
        replace_between(og, "<!-- kaart:begin svg -->", "  <!-- kaart:end svg -->",
                        f'  <svg class="map-svg" viewBox="0 0 {ov.W} {ov.H}">\n' + svg_inner(ov, og_g, 4)
                        + f'\n    <g class="map-dots">\n{dots}\n    </g>' + "\n  </svg>")
        replace_between(og, "/* kaart:begin badges */", "  /* kaart:end badges */", "  " + badge_css(ov).replace("\n", "\n  "))
    size = sum(len(v) for k, v in g.items() if k != "roads_raw") + 2 * len(g["route"])   # the route is in three times
    print(f"svg path data: {size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
