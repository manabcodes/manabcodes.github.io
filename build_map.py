#!/usr/bin/env python3
"""
Build the data files for the PhD travel globe (Cesium).

Writes, into ./site/:
  stays.json         every stay + funder palette (single source of truth for the page)
  stays.czml         the same stays as Cesium CZML (billboards + labels)
  countries.geojson  vector basemap, decoded from the world-atlas TopoJSON

Run:  python3 build_map.py
View: python3 -m http.server -d site   ->  http://localhost:8000
(index.html and the cesium/ folder in site/ are the viewer itself.)
"""
import json, math, os, sys, urllib.parse
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "site")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- funders
# Colours validated with the dataviz palette checker (all-pairs CVD, lightness band,
# contrast) for each theme. Light surface #fbfbf8, dark surface #262e39.
FUNDERS = OrderedDict(
    self=dict(label="Self-paid",
              light="#bd1f36", dark="#d2404a"),
    external=dict(label="Paid by external bodies",
                  light="#2f6fde", dark="#4b88f0"),
    harness=dict(label="Paid by HARNESS",
                 light="#45c08a", dark="#2cae72"),
)
RING = dict(light="#ffffff", dark="#14181e")  # separates overlapping marks

# ---------------------------------------------------------------- stays
# kind: "long" -> circle sized by months (area proportional); "short" -> square.
# slot: horizontal pixel offset for two marks at one place (Venice).
# label: where the name goes (r/u/d), label_max: camera distance (m) below which it shows.
STAYS = [
    # ---- long stays (circles)
    dict(id="madrid", place="Madrid", country="Spain", lat=40.4168, lon=-3.7038,
         kind="long", months=12, funder="harness", status="past",
         when="2025 to present", what="PhD base, Ontology Engineering Group, Universidad Politécnica de Madrid",
         funder_note="HARNESS Doctoral Network (Marie Skłodowska-Curie)", zoom=450_000, label="r"),
    dict(id="ghent", place="Ghent", country="Belgium", lat=51.0543, lon=3.7174,
         kind="long", months=2.5, funder="external", status="past",
         when="Summer 2026", what="Visiting researcher, KNoWS, IDLab, Ghent University and imec",
         funder_note="Short-Term Scientific Mission grant, GOBLIN COST Action (CA23147)", zoom=450_000, label="r"),
    dict(id="bologna", place="Bologna", country="Italy", lat=44.4949, lon=11.3426,
         kind="long", months=6, funder="harness", status="planned",
         when="Nov 2026 to Apr 2027", what="Secondment, Alma Mater Studiorum, Università di Bologna",
         funder_note="HARNESS Doctoral Network", zoom=450_000, label="r"),
    # ---- short stays (squares), chronological
    dict(id="coimbra", place="Coimbra", country="Portugal", lat=40.2033, lon=-8.4103,
         kind="short", funder="self", status="past", when="Oct 2025",
         what="Congresso Internacional de Direitos Humanos de Coimbra (talk: Siliconwashing)", zoom=600_000),
    dict(id="turin", place="Turin", country="Italy", lat=45.0703, lon=7.6869,
         kind="short", funder="harness", status="past", when="Dec 2025",
         what="JURIX 2025: Doctoral Consortium, AI4Legs-V and CLAIRvoyantS", zoom=600_000),
    dict(id="cercedilla", place="Cercedilla", country="Spain", lat=40.7433, lon=-4.0597,
         kind="short", funder="harness", status="past", when="Dec 2025",
         what="1st HARNESS Network Training Workshop", zoom=250_000, label_max=900_000),
    dict(id="venice1", place="Venice", country="Italy", lat=45.4408, lon=12.3155, slot=-1,
         kind="short", funder="self", status="past", when="Jan 2026",
         what="Winter School on Digital Rights, Venice International University, San Servolo",
         zoom=350_000, group_label="Venice (2 visits)", label="u"),
    dict(id="venice2", place="Venice", country="Italy", lat=45.4408, lon=12.3155, slot=1,
         kind="short", funder="harness", status="past", when="Apr 2026",
         what="Privacy Symposium (DPLICIT)", zoom=350_000, label=None),
    dict(id="mexico-city", place="Mexico City", country="Mexico", lat=19.4326, lon=-99.1332,
         kind="short", funder="self", status="past", when="May 2026",
         what="MILA, IVADO and CINVESTAV Summer School in Responsible AI and Human Rights", zoom=900_000),
    dict(id="avignon", place="Avignon", country="France", lat=43.9493, lon=4.8055,
         kind="short", funder="harness", status="past", when="Jun 2026",
         what="2nd HARNESS Network Training Workshop", zoom=600_000),
    dict(id="rotterdam", place="Rotterdam", country="Netherlands", lat=51.9244, lon=4.4777,
         kind="short", funder="external", status="past", when="Jun 2026",
         what="Erasmus Centre of Law and Digitalization Summer Research Camp",
         zoom=300_000, label="d", label_max=1_200_000),
    dict(id="berlin", place="Berlin", country="Germany", lat=52.5200, lon=13.4050,
         kind="short", funder="external", status="past", when="Jun 2026",
         what="Salzburg Global Seminar fellowship", funder_note="Salzburg Global Seminar", zoom=600_000),
    dict(id="geneva", place="Geneva", country="Switzerland", lat=46.2044, lon=6.1432,
         kind="short", funder="external", status="past", when="6 to 10 Jul 2026",
         what="Globethics residency and panel at the ITU AI for Good Global Summit",
         funder_note="Globethics covered accommodation and programme fees", zoom=600_000),
    dict(id="barcelona", place="Barcelona", country="Spain", lat=41.3874, lon=2.1686,
         kind="short", funder="harness", status="past", when="Sep 2026",
         what="Civic AI Workshop 3: Inclusive Finance and Banking (I-LINK project)", zoom=600_000),
    dict(id="leiden", place="Leiden", country="Netherlands", lat=52.1601, lon=4.4970,
         kind="short", funder="external", status="past", when="Oct 2026",
         what="LaborTrail, Tooling Showcase, Institute of Open Science Practices (IOSP) 2026",
         zoom=300_000, label="u", label_max=1_200_000),
    dict(id="bari", place="Bari", country="Italy", lat=41.1171, lon=16.8719, kind="short", funder="harness", status="planned", when="Oct 2026", what="Presenting at ISWC 2026", funder_note="ISWC Student Grant/HARNESS", zoom=600_000),
    dict(id="salzburg", place="Salzburg", country="Austria", lat=47.8095, lon=13.0550,
         kind="short", funder="external", status="planned", when="Nov 2026",
         what="Salzburg Global Seminar fellowship, Public Policy New Voices Europe",
         funder_note="Salzburg Global Seminar", zoom=600_000),
    dict(id="belgrade", place="Belgrade", country="Serbia", lat=44.7866, lon=20.4489,
         kind="short", funder="self", status="planned", when="Nov 2026",
         what="Details to confirm", zoom=600_000),
    dict(id="toulouse", place="Toulouse", country="France", lat=43.6047, lon=1.4442,
         kind="short", funder="harness", status="planned", when="Dec 2026",
         what="Details to confirm", zoom=600_000),
    dict(id="nairobi", place="Nairobi", country="Kenya", lat=-1.2921, lon=36.8219,
         kind="short", funder="external", status="planned", when="Dec 2026",
         what="Details to confirm", zoom=900_000),
]

CIRCLE_K = 16.0   # circle diameter in px = K * sqrt(months)  ->  area proportional to stay length
SQUARE = 15       # square side in px
PAD = 4           # svg padding so strokes are not clipped


def circle_d(months):
    return CIRCLE_K * math.sqrt(months)


def marker_svg(kind, months, color, ring, planned):
    if kind == "long":
        d = circle_d(months)
        w = d + 2 * PAD
        c = w / 2
        if planned:
            body = (f'<circle cx="{c:.1f}" cy="{c:.1f}" r="{d/2:.1f}" fill="{color}" fill-opacity="0.22" '
                    f'stroke="{color}" stroke-width="3" stroke-dasharray="6 4"/>')
        else:
            body = (f'<circle cx="{c:.1f}" cy="{c:.1f}" r="{d/2:.1f}" fill="{color}" fill-opacity="0.82" '
                    f'stroke="{ring}" stroke-width="2.5"/>')
    else:
        w = SQUARE + 2 * PAD
        if planned:
            body = (f'<rect x="{PAD}" y="{PAD}" width="{SQUARE}" height="{SQUARE}" rx="2" fill="{color}" '
                    f'fill-opacity="0.22" stroke="{color}" stroke-width="2.5" stroke-dasharray="4 3"/>')
        else:
            body = (f'<rect x="{PAD}" y="{PAD}" width="{SQUARE}" height="{SQUARE}" rx="2" fill="{color}" '
                    f'stroke="{ring}" stroke-width="2.5"/>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{w:.0f}" viewBox="0 0 {w:.0f} {w:.0f}">{body}</svg>'
    return "data:image/svg+xml;utf8," + urllib.parse.quote(svg), round(w)


def build():
    stays = []
    for s in STAYS:
        s = dict(s)
        planned = s["status"] == "planned"
        s["imgs"] = {}
        for theme in ("light", "dark"):
            img, w = marker_svg(s["kind"], s.get("months"), FUNDERS[s["funder"]][theme], RING[theme], planned)
            s["imgs"][theme] = img
        s["size"] = w
        s["funder_label"] = FUNDERS[s["funder"]]["label"]
        stays.append(s)

    # legend reference circles (same function as the map markers)
    key = []
    for m in (2.5, 6, 12):
        key.append(dict(months=m, d=round(circle_d(m), 1)))

    places = {(s["place"]) for s in stays}
    countries = {s["country"] for s in stays}
    counts = {k: sum(1 for s in stays if s["funder"] == k) for k in FUNDERS}
    meta = dict(stays=len(stays), places=len(places), countries=len(countries), counts=counts,
                square=SQUARE, circle_key=key)

    with open(os.path.join(OUT, "stays.json"), "w") as f:
        json.dump(dict(funders=FUNDERS, ring=RING, meta=meta, stays=stays), f, ensure_ascii=False, indent=1)

    # ---- CZML
    packets = [dict(id="document", name="PhD travel", version="1.0")]
    for s in stays:
        slot = s.get("slot", 0)
        px = slot * 9
        w = s["size"]
        # Markers ignore the depth buffer (so the basemap can never clip them); the page hides
        # the ones on the far side of the globe. Draw order is list order, so circles come
        # first and a short stay inside a long one stays visible on top.
        alt = 0
        p = dict(
            id=s["id"], name=f'{s["place"]} ({s["when"]})',
            description=f'<p>{s["what"]}</p><p>{s["when"]} · {s["funder_label"]}</p>',
            position=dict(cartographicDegrees=[s["lon"], s["lat"], alt]),
            billboard=dict(image=s["imgs"]["light"], width=w, height=w,
                           horizontalOrigin="CENTER", verticalOrigin="CENTER",
                           pixelOffset=dict(cartesian2=[px, 0]),
                           disableDepthTestDistance=1e10),
        )
        mode = s.get("label", "r")
        if mode:
            text = s.get("group_label", s["place"])
            half = w / 2
            if mode == "r":
                off, hor, ver = [half + 2 + abs(px), 0], "LEFT", "CENTER"
            elif mode == "u":
                off, hor, ver = [0, -(half + 1)], "CENTER", "BOTTOM"
            else:
                off, hor, ver = [0, half + 1], "CENTER", "TOP"
            p["label"] = dict(
                text=text, font="600 13px system-ui, sans-serif", style="FILL_AND_OUTLINE",
                fillColor=dict(rgba=[30, 36, 44, 255]), outlineColor=dict(rgba=[255, 255, 255, 235]),
                outlineWidth=4, horizontalOrigin=hor, verticalOrigin=ver,
                pixelOffset=dict(cartesian2=off), disableDepthTestDistance=1e10,
                distanceDisplayCondition=dict(distanceDisplayCondition=[
                    0, 30_000_000 if s["kind"] == "long" else s.get("label_max", 2_200_000)]),
            )
        packets.append(p)
    with open(os.path.join(OUT, "stays.czml"), "w") as f:
        json.dump(packets, f, ensure_ascii=False)

    # ---- basemap
    topo_path = os.path.join(HERE, "node_modules", "world-atlas", "countries-50m.json")
    if not os.path.exists(topo_path):
        print("  (world-atlas not installed: keeping the existing site/countries.geojson;"
              " run `npm install world-atlas@2.0.2` to rebuild the basemap)")
        topo_path = None
    if topo_path is None:
        return finish(stays, places, countries, counts)
    topo = json.load(open(topo_path))
    sc, tr = topo["transform"]["scale"], topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pt = [round(x * sc[0] + tr[0], 3), round(y * sc[1] + tr[1], 3)]
            if not pts or pt != pts[-1]:
                pts.append(pt)
        arcs.append(pts)

    def arc_pts(i):
        return arcs[i] if i >= 0 else arcs[~i][::-1]

    def ring(idx):
        pts = []
        for k, i in enumerate(idx):
            a = arc_pts(i)
            pts.extend(a if k == 0 else a[1:])
        # unwrap longitudes across the antimeridian (Fiji, Russia) so no edge jumps 360 degrees
        un = [pts[0][:]]
        for pt in pts[1:]:
            lon = pt[0]
            while lon - un[-1][0] > 180:
                lon -= 360
            while lon - un[-1][0] < -180:
                lon += 360
            un.append([round(lon, 3), pt[1]])
        # drop repeated vertices produced by rounding; Cesium rejects zero-length edges
        clean = [un[0]]
        for pt in un[1:]:
            if pt != clean[-1]:
                clean.append(pt)
        if clean[0] != clean[-1]:
            clean.append(clean[0])
        return clean if len(clean) >= 4 else None

    def poly(rings):
        rs = [ring(r) for r in rings]
        if not rs or rs[0] is None:
            return None
        return [r for r in rs if r is not None]

    feats = []
    for g in topo["objects"]["countries"]["geometries"]:
        name = g.get("properties", {}).get("name", "")
        if name == "Antarctica":
            continue
        if g["type"] == "Polygon":
            coords = poly(g["arcs"])
            geom = dict(type="Polygon", coordinates=coords) if coords else None
        elif g["type"] == "MultiPolygon":
            coords = [c for c in (poly(p) for p in g["arcs"]) if c]
            geom = dict(type="MultiPolygon", coordinates=coords) if coords else None
        else:
            geom = None
        if geom is None:
            continue
        feats.append(dict(type="Feature", properties=dict(name=name), geometry=geom))
    with open(os.path.join(OUT, "countries.geojson"), "w") as f:
        json.dump(dict(type="FeatureCollection", features=feats), f, separators=(",", ":"))

    finish(stays, places, countries, counts)


def finish(stays, places, countries, counts):
    print(f"{len(stays)} stays, {len(places)} places, {len(countries)} countries")
    for k, v in counts.items():
        print(f"  {FUNDERS[k]['label']}: {v}")
    for fn in ("stays.json", "stays.czml", "countries.geojson"):
        path = os.path.join(OUT, fn)
        if os.path.exists(path):
            print(f"  {fn}: {os.path.getsize(path)/1024:.0f} KB")


if __name__ == "__main__":
    build()
