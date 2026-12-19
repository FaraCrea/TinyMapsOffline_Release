"""Builds offline place indexes (<region>-tempat.tmix) for TinyMaps from Overture Maps Places.

Overture Places: shops, offices, businesses and services from Meta, Microsoft, Foursquare and others,
licensed CDLA Permissive 2.0 / Apache 2.0 / CC0 (see docs.overturemaps.org/attribution). No OSM data.

Output format is the app's search index (see SearchIndex.java / BuildIndex.java):
"TMIX1", 1369 bucket offsets + end offset (big-endian long), then lines
"norm \t name \t kind \t type \t latE5 \t lonE5 \n", each line in the bucket of every word's first two letters of the name (the town is matched, not bucketed).

Usage: python build.py <overture release, e.g. 2026-12-16.0> <out dir>
"""
import os
import re
import struct
import sys
import unicodedata

import duckdb

BUCKETS = 37 * 37

# Same boxes as the app's Catalog, checked in this order so each place goes into one file.
REGIONS = [
    ("nusa-tenggara", lambda la, lo: la < -7.9 and 114.43 <= lo <= 127.5),
    ("java", lambda la, lo: -8.95 <= la <= -5.0 and 105.0 <= lo <= 114.7),
    ("sumatra", lambda la, lo: -6.3 <= la <= 6.2 and 94.5 <= lo < 108.9),
    ("sulawesi", lambda la, lo: -7.0 <= la <= 5.0 and 118.75 <= lo <= 125.6),
    ("kalimantan", lambda la, lo: -4.3 <= la <= 4.6 and 108.5 <= lo < 119.3),
    ("papua", lambda la, lo: -9.6 <= la <= 1.2 and 130.9 <= lo <= 141.1),
    ("maluku", lambda la, lo: -9.0 <= la <= 3.0 and 124.0 <= lo < 135.0),
]

# Icon groups: the app's Ui.T_* numbers.
FUEL, REPAIR, HEALTH, BANK, WORSHIP, FOOD, PARKING, PHARMACY, ROAD, PLACE = range(10)

RULES = [  # (words in the Overture category, Indonesian name, icon group); first match wins
    (("gas_station", "fuel"), "SPBU", FUEL),
    (("mosque",), "Masjid", WORSHIP),
    (("church", "cathedral", "chapel"), "Gereja", WORSHIP),
    (("hindu",), "Pura", WORSHIP),
    (("buddhist",), "Vihara", WORSHIP),
    (("temple", "place_of_worship", "religious"), "Tempat ibadah", WORSHIP),
    (("hospital",), "Rumah sakit", HEALTH),
    (("dentist", "dental"), "Dokter gigi", HEALTH),
    (("doctor", "physician"), "Praktik dokter", HEALTH),
    (("clinic", "medical", "health"), "Klinik", HEALTH),
    (("pharmacy", "drugstore"), "Apotek", PHARMACY),
    (("atm",), "ATM", BANK),
    (("bank", "credit_union"), "Bank", BANK),
    (("parking",), "Parkir", PARKING),
    (("motorcycle_repair", "motorcycle_dealer", "motorcycle"), "Bengkel/dealer motor", REPAIR),
    (("auto", "car_repair", "car_dealer", "tire", "tires", "automotive", "vehicle", "car"), "Bengkel/dealer mobil", REPAIR),
    (("coffee", "cafe"), "Kafe", FOOD),
    (("bakery",), "Toko roti", FOOD),
    (("fast_food",), "Cepat saji", FOOD),
    (("restaurant", "food", "eat", "bar", "diner", "noodle", "seafood"), "Restoran", FOOD),
    (("hotel", "lodging", "motel", "hostel", "guest_house", "resort"), "Penginapan", PLACE),
    (("university", "college"), "Kampus", PLACE),
    (("school", "education"), "Sekolah", PLACE),
    (("supermarket", "grocery"), "Supermarket", PLACE),
    (("convenience",), "Minimarket", PLACE),
    (("market",), "Pasar", PLACE),
    (("police",), "Polisi", PLACE),
    (("government", "public_service", "office_of"), "Kantor pemerintah", PLACE),
    (("store", "shop", "retail", "boutique", "outlet", "dealer"), "Toko", PLACE),
    (("office", "company", "agency", "service"), "Usaha / kantor", PLACE),
]


def norm(s):
    n = unicodedata.normalize("NFD", s)
    n = "".join(ch for ch in n if unicodedata.category(ch) != "Mn")
    n = re.sub(r"[^a-z0-9]+", " ", n.lower()).strip()
    return (" " + n + " ").replace(" jl ", " jalan ").replace(" jln ", " jalan ").replace(" gg ", " gang ").strip()


def code(c):
    if "a" <= c <= "z":
        return ord(c) - ord("a") + 1
    if "0" <= c <= "9":
        return ord(c) - ord("0") + 27
    return 0


def kind(cat):
    c = (cat or "").lower()
    parts = set(c.split("_"))
    for words, label, group in RULES:
        # Whole words only ("bar" must not match "barber_shop"); rules with "_" match as a phrase.
        if any((w in c) if "_" in w else (w in parts) for w in words):
            if label == "Toko" and c:
                rest = re.sub(r"_?(store|shop|retail)$", "", c).replace("_", " ").strip()
                return ("Toko " + rest if rest and rest != "store" else "Toko"), group
            return label, group
    return (c.replace("_", " ").capitalize() if c else "Tempat"), PLACE


def main():
    rel, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs; SET s3_region='us-west-2';")
    src = f"s3://overturemaps-us-west-2/release/{rel}/theme=places/type=place/*"
    cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{src}', hive_partitioning=1)").fetchall()]
    # "categories" was removed in 2026; basic_category is the plain one, taxonomy.primary the detailed one.
    if "basic_category" in cols and "taxonomy" in cols:
        cat = "coalesce(taxonomy.primary, basic_category)"
    elif "basic_category" in cols:
        cat = "basic_category"
    elif "taxonomy" in cols:
        cat = "taxonomy.primary"
    else:
        cat = "categories.primary"
    print("release", rel, "category column:", cat, flush=True)
    q = f"""
        SELECT names.primary, {cat}, addresses[1].locality, bbox.ymin, bbox.xmin
        FROM read_parquet('{src}', hive_partitioning=1)
        WHERE bbox.xmin BETWEEN 94.5 AND 141.5 AND bbox.ymin BETWEEN -11.5 AND 6.5
          AND names.primary IS NOT NULL
          AND (confidence IS NULL OR confidence >= 0.5)
          AND (addresses IS NULL OR len(addresses) = 0 OR addresses[1].country IS NULL OR addresses[1].country = 'ID')
    """
    buckets = {r: [[] for _ in range(BUCKETS)] for r, _ in REGIONS}
    counts = {r: 0 for r, _ in REGIONS}
    seen = set()
    cur = con.execute(q)
    total = 0
    while True:
        rows = cur.fetchmany(200000)
        if not rows:
            break
        for name, c, loc, lat, lon in rows:
            total += 1
            name = (name or "").replace("\t", " ").replace("\n", " ").strip()
            n = norm(name)
            if len(n) < 2:
                continue
            region = next((r for r, inside in REGIONS if inside(lat, lon)), None)
            if region is None:
                continue
            key = (n, round(lat, 3), round(lon, 3))
            if key in seen:
                continue
            seen.add(key)
            label, group = kind(c)
            loc = (loc or "").replace("\t", " ").strip()
            k = (label + (" \u00b7 " + loc if loc else ""))[:70]
            full = norm(name + " " + loc) if loc else n
            line = f"{full}\t{name}\t{k}\t{group}\t{round(lat * 1e5)}\t{round(lon * 1e5)}\n".encode("utf-8")
            # Only the name's words pick buckets; the town is still matched inside the line.
            # Bucketing by town too would put every place of a city in that city's bucket.
            words = n.split(" ")
            into = set()
            for w in words:
                if len(words) > 1 and w in ("jalan", "gang"):
                    continue
                if len(w) >= 2:
                    into.add(code(w[0]) * 37 + code(w[1]))
            for b in into:
                buckets[region][b].append(line)
            counts[region] += 1
        print("read", total, "kept", sum(counts.values()), flush=True)
    for region, bks in buckets.items():
        if counts[region] == 0:
            continue
        path = os.path.join(out, region + "-tempat.tmix")
        with open(path, "wb") as f:
            f.write(b"TMIX1")
            at = 5 + 8 * (BUCKETS + 1)
            sizes = [sum(len(x) for x in b) for b in bks]
            for s in sizes:
                f.write(struct.pack(">q", at))
                at += s
            f.write(struct.pack(">q", at))
            for b in bks:
                for x in b:
                    f.write(x)
        print(region, counts[region], "places,", os.path.getsize(path) // (1 << 20), "MB", flush=True)


if __name__ == "__main__":
    main()
