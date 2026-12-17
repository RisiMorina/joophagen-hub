"""Step 1 of the map build: download the source data once and write it as RD New GeoJSON.

    python docs/kaart/fetch.py              all steps
    python docs/kaart/fetch.py adressen route   only these steps (gemeenten, osm, adressen, route, plaatsen)

Writes docs/kaart/data/*.geojson (git-ignored; only the finished SVG in index.html is committed):
  gemeenten.geojson   CBS/PDOK "Gebiedsindelingen", gemeente_niet_gegeneraliseerd, latest year, in RD (EPSG:28992)
  ijssel.geojson      OpenStreetMap: waterway=river, name=IJssel
  snelwegen.geojson   OpenStreetMap: highway=motorway, ref A1 / A50
  plaatsen.geojson    OpenStreetMap: place nodes of Deventer, Vaassen, Apeldoorn, Epe, Zutphen
  adressen.geojson    PDOK Locatieserver: the two school addresses (RD, plus lon/lat for the route)
  route.geojson       OpenStreetMap through the OSRM demo server: the road from the Vaassen school to the Deventer school
  lesplaatsen.geojson OpenStreetMap: place nodes of the places where the Deventer school gives lessons (Sabine,
                      17 December 2026), see LESPLAATSEN; build.py draws the lesson area around them
OpenStreetMap coordinates are converted to RD with rd.py. No third party is contacted at runtime.
"""
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

from rd import wgs84_to_rd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
UA = {"User-Agent": "map-build/1.0"}
BBOX_LL = (5.70, 52.05, 6.55, 52.55)   # lon/lat: west, south, east, north

PDOK_GM = "https://api.pdok.nl/cbs/gebiedsindelingen/ogc/v1/collections/gemeente_niet_gegeneraliseerd/items"
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter"]
LOCATIESERVER = "https://api.pdok.nl/bzk/locatieserver/search/v3_1/free"
OSRM = "https://router.project-osrm.org/route/v1/driving/"   # the OSRM demo server, OpenStreetMap roads
ADDRESSES = {"deventer": "Hunneperkade 42, 7418 BT Deventer", "vaassen": "Emsterweg 102, 8171 PK Vaassen"}
PLACES = ["Deventer", "Vaassen", "Apeldoorn", "Epe", "Zutphen"]
# Where Joop Hagen Deventer gives lessons (Sabine, 17 December 2026): the villages she circled, the places she listed,
# and Deventer itself with the villages inside all of that. Which of them make the area is decided in build.py.
LESPLAATSEN = ["Oene", "Welsum", "Olst", "Wesepe", "Heeten", "Nieuw Heeten", "Okkenbroek", "Nijbroek", "Terwolde",
               "Twello", "Wilp", "Bathmen", "Gorssel", "Joppe", "Harfsen",              # circled on her map
               "Voorst", "Eefde", "Zutphen", "Vaassen", "Apeldoorn",                    # her list (Olst is on both)
               "Deventer", "Diepenveen", "Schalkhaar", "Lettele", "Epse"]               # inside all of that
PLACE_RANK = ["city", "town", "village", "hamlet", "suburb", "neighbourhood", "isolated_dwelling"]


def get(url, data=None, timeout=180):
    req = urllib.request.Request(url, data=data, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def fc(features):
    return {"type": "FeatureCollection", "features": features}


def write(name, obj):
    (DATA / name).write_text(json.dumps(obj), encoding="utf-8")
    print("wrote", name, len(obj["features"]), "features")


def gemeenten():
    w, s, e, n = BBOX_LL
    for year in range(2030, 2019, -1):   # the latest year PDOK has (2025 on 14 December 2026)
        q = {"f": "json", "limit": "200", "jaarcode": str(year), "bbox": f"{w},{s},{e},{n}",
             "crs": "http://www.opengis.net/def/crs/EPSG/0/28992",
             "bbox-crs": "http://www.opengis.net/def/crs/OGC/1.3/CRS84"}
        d = get(PDOK_GM + "?" + urllib.parse.urlencode(q))
        if d.get("features"):
            print("gemeenten: year", year)
            feats = [{"type": "Feature", "geometry": f["geometry"],
                      "properties": {"naam": f["properties"]["statnaam"], "jaar": year}} for f in d["features"]]
            return write("gemeenten.geojson", fc(feats))
    sys.exit("no municipality borders found")


def osm():
    w, s, e, n = BBOX_LL
    b = f"{s},{w},{n},{e}"
    q = f"""[out:json][timeout:120];
(
  way["waterway"="river"]["name"="IJssel"]({b});
  way["highway"="motorway"]["ref"~"^A ?(1|50)$"]({b});
  node["place"~"^(city|town|village)$"]["name"~"^({'|'.join(PLACES)})$"]({b});
);
out geom;"""
    body = urllib.parse.urlencode({"data": q}).encode()
    for url in OVERPASS:
        for attempt in range(3):
            try:
                d = get(url, body)
                break
            except Exception as err:   # Overpass is often busy: wait and retry, then try the next server
                print("overpass", url, err)
                time.sleep(10)
        else:
            continue
        break
    else:
        sys.exit("overpass failed")

    river, roads, places = [], [], []
    for el in d["elements"]:
        t = el["tags"]
        if el["type"] == "node":
            x, y = wgs84_to_rd(el["lat"], el["lon"])
            places.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [x, y]},
                           "properties": {"naam": t["name"], "place": t["place"]}})
            continue
        line = [list(wgs84_to_rd(p["lat"], p["lon"])) for p in el["geometry"]]
        feat = {"type": "Feature", "geometry": {"type": "LineString", "coordinates": line}, "properties": {}}
        if t.get("waterway") == "river":
            feat["properties"] = {"naam": "IJssel"}
            river.append(feat)
        else:
            feat["properties"] = {"ref": t["ref"].replace(" ", "")}
            roads.append(feat)
    write("ijssel.geojson", fc(river))
    write("snelwegen.geojson", fc(roads))
    write("plaatsen.geojson", fc(places))


def overpass(q):
    body = urllib.parse.urlencode({"data": q}).encode()
    for url in OVERPASS:
        for attempt in range(3):
            try:
                return get(url, body)
            except Exception as err:   # Overpass is often busy: wait and retry, then try the next server
                print("overpass", url, err)
                time.sleep(10)
    sys.exit("overpass failed")


def plaatsen():
    """The place nodes of Sabine's places. A name can occur more than once in the box (a hamlet and a village):
    the highest place rank wins, then the one nearest the Deventer school. Every name must be found."""
    w, s, e, n = BBOX_LL
    names = "|".join(LESPLAATSEN)
    d = overpass(f"""[out:json][timeout:120];
node["place"~"^({'|'.join(PLACE_RANK)})$"]["name"~"^({names})$"]({s},{w},{n},{e});
out;""")
    school = (208814, 474180)   # Hunneperkade 42, RD (fetch.py adressen)
    best = {}
    for el in d["elements"]:
        t = el["tags"]
        x, y = wgs84_to_rd(el["lat"], el["lon"])
        key = (PLACE_RANK.index(t["place"]), (x - school[0]) ** 2 + (y - school[1]) ** 2)
        print(f'  {t["name"]:<13} {t["place"]:<14} {round(x)} {round(y)}')
        if t["name"] not in best or key < best[t["name"]][0]:
            best[t["name"]] = (key, x, y, t["place"])
    missing = [nm for nm in LESPLAATSEN if nm not in best]
    if missing:
        sys.exit("not found: " + ", ".join(missing))
    write("lesplaatsen.geojson", fc([{"type": "Feature", "geometry": {"type": "Point", "coordinates": [best[nm][1], best[nm][2]]},
                                      "properties": {"naam": nm, "place": best[nm][3]}} for nm in LESPLAATSEN]))


def adressen():
    feats = []
    for key, q in ADDRESSES.items():
        p = {"q": q, "fq": "type:adres", "rows": "1", "fl": "weergavenaam,centroide_rd,centroide_ll"}
        doc = get(LOCATIESERVER + "?" + urllib.parse.urlencode(p))["response"]["docs"][0]
        x, y = map(float, doc["centroide_rd"][6:-1].split())
        lon, lat = map(float, doc["centroide_ll"][6:-1].split())
        print("adres", key, doc["weergavenaam"], round(x), round(y))
        feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [x, y]},
                      "properties": {"school": key, "adres": doc["weergavenaam"], "lon": lon, "lat": lat}})
    write("adressen.geojson", fc(feats))


def route():
    """The road from the Vaassen school to the Deventer school, as OSRM finds it on OpenStreetMap:
    Emsterweg, the A50 south, the A1 east, then through Deventer to the Hunneperkade."""
    ll = {f["properties"]["school"]: f["properties"] for f in
          json.loads((DATA / "adressen.geojson").read_text(encoding="utf-8"))["features"]}
    pts = ";".join(f'{ll[k]["lon"]:.6f},{ll[k]["lat"]:.6f}' for k in ("vaassen", "deventer"))
    d = get(OSRM + pts + "?overview=full&geometries=geojson&steps=false")
    r = d["routes"][0]
    print("route:", r["legs"][0].get("summary"), len(r["geometry"]["coordinates"]), "points")
    line = [list(wgs84_to_rd(lat, lon)) for lon, lat in r["geometry"]["coordinates"]]
    write("route.geojson", fc([{"type": "Feature", "geometry": {"type": "LineString", "coordinates": line},
                                "properties": {"van": "vaassen", "naar": "deventer"}}]))


STEPS = {"gemeenten": gemeenten, "osm": osm, "adressen": adressen, "route": route, "plaatsen": plaatsen}

if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    for name in sys.argv[1:] or list(STEPS):
        STEPS[name]()
