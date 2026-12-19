"""Builds tempat-bersama.tmix from every .tsv in tempat-bersama/ (lists exported by TinyMaps,
Pengaturan > Tempat dari internet > Ekspor). Lines are only added, never replaced: the same place
(same name within about 60 m) is kept once, the copy from the newest file wins. Same .tmix format as
the app's own internet-places index, so search finds them offline. Data: Nominatim, (c) OpenStreetMap
contributors, ODbL 1.0.
"""
import glob, os, re, struct, sys, unicodedata

src = sys.argv[1] if len(sys.argv) > 1 else "tempat-bersama"
out = sys.argv[2] if len(sys.argv) > 2 else "tempat-bersama.tmix"
BUCKETS = 37 * 37
T_PLACE = 9

def norm(s):
    n = unicodedata.normalize("NFD", s)
    n = "".join(ch for ch in n if unicodedata.category(ch) != "Mn")
    n = re.sub(r"[^a-z0-9]+", " ", n.lower()).strip()
    return (" " + n + " ").replace(" jl ", " jalan ").replace(" jln ", " jalan ").replace(" gg ", " gang ").strip()

def code(c):
    if "a" <= c <= "z":
        return ord(c) - 96
    if "0" <= c <= "9":
        return ord(c) - 48 + 27
    return 0

places = {}
files = sorted(glob.glob(os.path.join(src, "*.tsv")), key=os.path.getmtime)
for f in files:
    for line in open(f, encoding="utf-8", errors="replace"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 4:
            continue
        try:
            lat, lon = float(p[2]), float(p[3])
        except ValueError:
            continue
        if not (-12 < lat < 7 and 94 < lon < 142):
            continue
        name = p[0].strip()[:120]
        detail = p[1].strip()[:300]
        if len(norm(name)) < 2:
            continue
        key = (norm(name), round(lat * 1500), round(lon * 1500))
        places[key] = (name, detail, lat, lon)

bk = [[] for _ in range(BUCKETS)]
for (n, _, _), (name, detail, lat, lon) in places.items():
    full = norm(name + " " + detail)
    kind = detail
    if kind.lower().startswith(name.lower()):
        kind = re.sub(r"^[,\s]+", "", kind[len(name):])
    kind = (kind or "Dari pengguna TinyMaps")[:70]
    line = f"{full}\t{name}\t{kind}\t{T_PLACE}\t{round(lat * 1e5)}\t{round(lon * 1e5)}\n".encode("utf-8")
    into = set()
    for w in n.split(" "):
        if len(n.split(" ")) > 1 and w in ("jalan", "gang"):
            continue
        if len(w) >= 2:
            into.add(code(w[0]) * 37 + code(w[1]))
    for b in into:
        bk[b].append(line)

with open(out, "wb") as f:
    f.write(b"TMIX1")
    at = 5 + 8 * (BUCKETS + 1)
    for b in bk:
        f.write(struct.pack(">q", at))
        at += sum(len(x) for x in b)
    f.write(struct.pack(">q", at))
    for b in bk:
        for x in b:
            f.write(x)
print(len(files), "file,", len(places), "tempat,", os.path.getsize(out), "byte")
