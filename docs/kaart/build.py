"""Step 2 of the map build: simplify the downloaded data with mapshaper and write the map into the pages.

    python docs/kaart/fetch.py    (once: downloads into docs/kaart/data/, git-ignored)
    python docs/kaart/build.py    (needs Node for npx mapshaper)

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

# The view (RD metres: west, south, east, north): both municipalities with a little room around them, and to the
# south the A50/A1 junction, where the route of the car dips 2.5 km below Deventer (lowest point 467.7 km).
VIEW = (184800, 467500, 223600, 490400)
UNIT = 20                       # metres per svg unit
# The share image: wider, to fill its 1200 x 520 map area (the same 2.31 : 1).
OG_VIEW = (179000, 469000, 229770, 491000)

NEIGHBOURS = ["Deventer", "Epe", "Apeldoorn", "Voorst", "Olst-Wijhe", "Heerde", "Raalte", "Lochem", "Rijssen-Holten"]
SIMPLIFY = "interval=40"        # metres; finer than one screen pixel at the widest map (about 35 m per px)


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


def geometry(view):
    gm = {f["properties"]["naam"]: f["geometry"] for f in load("gemeenten-s.geojson")["features"]}
    borders = [c for f in load("grenzen-s.geojson")["features"] if f["geometry"] for c in parts(f["geometry"])]
    lines = [f for f in load("lijnen-s.geojson")["features"] if f["geometry"]]
    water = [c for f in lines if f["properties"]["soort"] == "water" for c in parts(f["geometry"])]
    roads = {f["properties"]["ref"]: parts(f["geometry"]) for f in lines if f["properties"]["soort"] == "weg"}
    return {
        "borders": view.path(chains(borders)),
        "water": view.path(water),
        "roads": view.path([c for r in roads.values() for c in r]),
        "deventer": view.path(rings(gm["Deventer"]), close=True),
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
    """Town names (OSM place points) and the two road shields, as HTML over the map."""
    i = " " * indent
    towns = {f["properties"]["naam"]: f["geometry"]["coordinates"] for f in load("plaatsen.geojson")["features"]}
    out = []
    # Both names to the left of their dot: the A50 runs just east of both towns.
    for name, side in [("Epe", "l"), ("Apeldoorn", "l")]:
        x, y = view.pct(towns[name])
        out.append(f'{i}<span class="map-town map-town--{side}" style="--x: {x}; --y: {y}">{name}</span>')
    # Zutphen lies south of the view: its name stands at the bottom edge, straight above the town, with an arrow down.
    zx = view.pct(towns["Zutphen"])[0]
    out.append(f'{i}<span class="map-town map-town--edge" style="--x: {zx}; --y: 100">Zutphen</span>')
    # Shields: on the A50 between Vaassen and Apeldoorn, on the A1 east of Deventer (clear of the stops).
    a50 = max(g["roads_raw"]["A50"], key=len); a1 = max(g["roads_raw"]["A1"], key=len)
    y50 = 473500; x1 = 220500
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
    print(f"view {view.W} x {view.H} svg units ({UNIT} m each)")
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
        replace_between(og, "<!-- kaart:begin svg -->", "  <!-- kaart:end svg -->",
                        f'  <svg class="map-svg" viewBox="0 0 {ov.W} {ov.H}">\n' + svg_inner(ov, og_g, 4) + "\n  </svg>")
        replace_between(og, "/* kaart:begin badges */", "  /* kaart:end badges */", "  " + badge_css(ov).replace("\n", "\n  "))
    size = sum(len(v) for k, v in g.items() if k != "roads_raw") + 2 * len(g["route"])   # the route is in three times
    print(f"svg path data: {size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
