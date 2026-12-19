"""Builds tol.txt: toll roads of Indonesia from OpenStreetMap (Overpass) matched to the tariffs in
tarif.csv, as points every ~250 m with the ruas they belong to. The app reads it to price the toll
part of a route per ruas; toll roads not in tarif.csv fall back to the app's per-km rate.

tol.txt:
  # comment lines
  R <tab> idx <tab> nama <tab> tarif <tab> panjang_km <tab> rupiah_per_km <tab> sumber
  M <tab> nama OSM <tab> panjang_km   (tol tanpa tarif di tabel; aplikasi memakai rata-rata per km)
  P <tab> idx <tab> latE5 <tab> lonE5
"""
import json, math, re, sys, time, urllib.request, urllib.parse, datetime

here = sys.argv[1] if len(sys.argv) > 1 else "."
out = sys.argv[2] if len(sys.argv) > 2 else "tol.txt"

rows = []
for line in open(f"{here}/tarif.csv", encoding="utf-8"):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    rid, nama, pola, tarif, km, sumber = line.split(";")
    rows.append({"id": rid, "nama": nama, "re": re.compile(pola), "tarif": int(tarif), "km": float(km), "src": sumber})

q = """[out:json][timeout:600];
area["ISO3166-1"="ID"][admin_level=2]->.id;
way["highway"="motorway"](area.id);
out tags geom;"""
data = None
for url in ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]:
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "TinyMapsOffline toll-data workflow (github.com/FaraCrea/TinyMapsOffline_Release)"})
            data = json.load(urllib.request.urlopen(req, timeout=900))
            break
        except Exception as e:
            print("overpass", url, "failed:", e, flush=True)
            time.sleep(30)
    if data:
        break
if not data:
    sys.exit("Overpass not reachable")

def dist(a, b):
    k = math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * k)

pts = {i: [] for i in range(len(rows))}
osm_m = [0.0] * len(rows)
unmatched = {}
for el in data.get("elements", []):
    orig = (el.get("tags", {}).get("name") or "").strip()
    name = orig.lower().replace("\u2013", "-").replace("\u2014", "-")
    geom = [(g["lat"], g["lon"]) for g in el.get("geometry", [])]
    if len(geom) < 2:
        continue
    idx = next((i for i, r in enumerate(rows) if name and r["re"].search(name)), None)
    length = sum(dist(geom[i - 1], geom[i]) for i in range(1, len(geom)))
    if idx is None:
        key = orig or "(tanpa nama)"
        unmatched[key] = unmatched.get(key, 0) + length
        continue
    osm_m[idx] += length
    acc = 250.0
    for i in range(1, len(geom)):
        a, b = geom[i - 1], geom[i]
        d = dist(a, b)
        while acc <= d and d > 0:
            t = acc / d
            pts[idx].append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            acc += 250.0
        acc -= d

with open(out, "w", encoding="utf-8") as f:
    f.write(f"# TinyMaps data tarif tol v1, dibuat {datetime.date.today().isoformat()}\n")
    f.write("# Jalan: (c) OpenStreetMap contributors, ODbL 1.0. Tarif Golongan I: lihat kolom sumber di tarif.csv.\n")
    for i, r in enumerate(rows):
        rate = r["tarif"] / r["km"]
        f.write(f"R\t{i}\t{r['nama']}\t{r['tarif']}\t{r['km']}\t{round(rate)}\t{r['src']}\n")
        print(f"{r['nama']}: {len(pts[i])} titik, OSM {osm_m[i] / 2000:.1f} km (dua jalur dibagi 2) vs tabel {r['km']} km, Rp {rate:.0f}/km", flush=True)
    # Toll roads with no tariff yet (both carriageways summed, so halved), longest first.
    for n, m in sorted(unmatched.items(), key=lambda x: -x[1]):
        if m / 2000 >= 1 and n != "(tanpa nama)":
            f.write(f"M\t{n.replace(chr(9), ' ')}\t{m / 2000:.1f}\n")
    for i in range(len(rows)):
        seen = set()
        for la, lo in pts[i]:
            k = (round(la * 1e5), round(lo * 1e5))
            if k in seen:
                continue
            seen.add(k)
            f.write(f"P\t{i}\t{k[0]}\t{k[1]}\n")
print("Tol tanpa tarif di tabel (memakai tarif per km di aplikasi):", flush=True)
for n, m in sorted(unmatched.items(), key=lambda x: -x[1])[:60]:
    print(f"  {n}: {m / 2000:.1f} km", flush=True)
