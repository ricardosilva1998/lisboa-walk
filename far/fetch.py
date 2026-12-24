# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Downloads the raw map data into far/cache/ (not in git), piece by piece; pieces already there are kept.   python3 far/fetch.py [own | coast]     osm-*: the first area, west-*: Belém, north-*: Marquês, coast-*: Algés to Guia
OpenStreetMap through the public Overpass service (ODbL) and the city of Lisbon's open layers (CC0)."""

import json, pathlib, sys, time, urllib.error, urllib.parse, urllib.request

OUT = pathlib.Path(__file__).parent / "cache"
S, N, W, E = 38.695, 38.7245, -9.185, -9.125  # the area of far/
MORE = {"west": (38.683, 38.712, -9.232, -9.185, 3, 2), "north": (38.7245, 38.731, -9.160, -9.140, 1, 1), "east": (38.708, 38.720, -9.125, -9.112, 1, 1)}  # Belém; Marquês and the park above it; Santa Apolónia
COAST = [  # Algés to Guia, west of "west": strips from east to west, about 1 km to each side of the shore (docs/briefs/coast.md)
    (38.690, 38.711, -9.252, -9.232),
    (38.690, 38.710, -9.272, -9.252),
    (38.685, 38.708, -9.292, -9.272),
    (38.680, 38.703, -9.312, -9.292),
    (38.668, 38.697, -9.332, -9.312),
    (38.671, 38.696, -9.352, -9.332),
    (38.678, 38.702, -9.372, -9.352),
    (38.684, 38.707, -9.392, -9.372),
    (38.690, 38.713, -9.412, -9.392),
    (38.684, 38.711, -9.432, -9.412),
    (38.684, 38.705, -9.458, -9.432),
    (38.703, 38.711, -9.312, -9.292),  # the rest of Parque dos Poetas, further inland
    (38.658, 38.663, -9.303, -9.295),  # Bugio lighthouse, on its sandbank
]
CITY = "https://services.arcgis.com/1dSrzEWVQn5kHHyK/arcgis/rest/services/"
LAYERS = {
    "levels": "Mob_declives/FeatureServer/0",
    "blocks": "Cartografia_Base/FeatureServer/5",
    "green": "Ambiente_DMEVAE/FeatureServer/4",
    "trees": "Ambiente_DMEVAE/FeatureServer/0",
    "houses": "Edificado_e_Vias/FeatureServer/0",
}
KEYS = (
    "highway|railway|building|building:part|landuse|leisure|natural|man_made|barrier|area:highway|place|waterway|amenity|tourism|historic|embankment"
)


def get(url, data=None, waits=(15, 45, 90, 180, 300, 300, 600, 600, 0)):
    for wait in waits:
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data, {"User-Agent": "street-study/1.0"}), timeout=180).read()
        except (urllib.error.URLError, TimeoutError) as e:
            if not wait:
                raise
            print("waiting", wait, "s:", e, flush=True)
            time.sleep(wait)


def osm(name="osm", S=S, N=N, W=W, E=E, n=4, m=2, **how):
    for i in range(n):
        for j in range(m):
            f = OUT / f"{name}-{i}{j}.json"
            if f.exists():
                continue
            box = f"{S + (N - S) * j / m:.5f},{W + (E - W) * i / n:.5f},{S + (N - S) * (j + 1) / m:.5f},{W + (E - W) * (i + 1) / n:.5f}"
            q = f'[out:json][timeout:170][bbox:{box}];(way[~"^({KEYS})$"~"."];rel[type=multipolygon][~"^({KEYS})$"~"."];node[natural=tree];);out body;>;out skel qt;'
            raw = get("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode(), **how)
            d = json.loads(raw)
            assert d["elements"] and "remark" not in d, d.get("remark")  # a remark means the answer was cut short
            f.write_bytes(raw)
            print(f.name, len(raw) >> 20, "MB", flush=True)
            time.sleep(8)


def own(
    pieces=("30", "31", "20", "21"), n=4, m=2
):  # the same data from OpenStreetMap's own server, for when Overpass is down: whole pieces, one at a time; stops at once if the server says no
    import re

    def ask(w, s, e, n_, name):
        f = OUT / f"own-{name}.json"
        if not f.exists():
            try:
                f.write_bytes(
                    urllib.request.urlopen(
                        urllib.request.Request(
                            f"https://api.openstreetmap.org/api/0.6/map.json?bbox={w:.6f},{s:.6f},{e:.6f},{n_:.6f}",
                            None,
                            {"User-Agent": "street-study/1.0"},
                        ),
                        timeout=120,
                    ).read()
                )
            except urllib.error.HTTPError as err:
                if err.code != 400:
                    raise  # 400: more than 50000 points in one answer, so in four parts
                time.sleep(5)
                x, y = (w + e) / 2, (s + n_) / 2
                return [q for k, b in enumerate(((w, s, x, y), (x, s, e, y), (w, y, x, n_), (x, y, e, n_))) for q in ask(*b, f"{name}-{k}")]
            print(f.name, f.stat().st_size >> 10, "KB", flush=True)
            time.sleep(5)
        return json.loads(f.read_text())["elements"]

    good = lambda q: any(re.fullmatch(KEYS, k) for k in q.get("tags", {}))
    for p in pieces:
        f = OUT / f"osm-{p}.json"
        if f.exists():
            continue
        i, j = map(int, p)
        every = {
            (q["type"], q["id"]): q for q in ask(W + (E - W) * i / n, S + (N - S) * j / m, W + (E - W) * (i + 1) / n, S + (N - S) * (j + 1) / m, p)
        }
        keep = {}
        for k, q in every.items():
            if (
                k[0] == "node"
                and q.get("tags", {}).get("natural") == "tree"
                or k[0] == "way"
                and good(q)
                or k[0] == "relation"
                and q.get("tags", {}).get("type") == "multipolygon"
                and good(q)
            ):
                keep[k] = q
        for q in list(keep.values()):
            keep.update({(r["type"], r["ref"]): every[r["type"], r["ref"]] for r in q.get("members", []) if (r["type"], r["ref"]) in every})
        for q in list(keep.values()):
            keep.update({("node", r): every["node", r] for r in q.get("nodes", []) if ("node", r) in every})
        f.write_text(
            json.dumps(
                {"elements": [{k: v for k, v in q.items() if k not in ("user", "uid", "changeset", "version", "timestamp")} for q in keep.values()]}
            )
        )
        print(f.name, len(keep), "elements", flush=True)


def city(more="", S=S, N=N, W=W, E=E, *_):
    for name, layer in LAYERS.items():
        f = OUT / f"city-{name}{more}.json"
        if f.exists():
            continue
        out, box = [], f"{W - 0.004},{S - 0.004},{E + 0.004},{N + 0.004}"
        while True:
            q = {
                "where": "1=1",
                "geometry": box,
                "geometryType": "esriGeometryEnvelope",
                "inSR": 4326,
                "outSR": 4326,
                "outFields": "*",
                "returnZ": "true",
                "resultOffset": len(out),
                "resultRecordCount": 1000,
                "f": "json",
            }
            d = json.loads(get(CITY + layer + "/query?" + urllib.parse.urlencode(q)))
            assert "features" in d, d
            out += d["features"]
            if not d.get("exceededTransferLimit"):
                break
            time.sleep(1)
        f.write_text(json.dumps(out))
        print(f.name, len(out), flush=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if "coast" in sys.argv:  # only the coast to Cascais, only OpenStreetMap; stops at once if the server says no
        for k, box in enumerate(COAST):
            osm(f"coast-{k:02}", *box, 1, 1, waits=(0,))
        sys.exit()
    city()
    own() if "own" in sys.argv else osm()
    for name, box in MORE.items():
        osm(name, *box)
        city("-" + name, *box)
