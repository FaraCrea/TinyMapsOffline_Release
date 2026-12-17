import org.mapsforge.core.model.LatLong;
import org.mapsforge.core.model.Tag;
import org.mapsforge.core.model.Tile;
import org.mapsforge.core.util.MercatorProjection;
import org.mapsforge.map.datastore.MapDataStore;
import org.mapsforge.map.datastore.MapReadResult;
import org.mapsforge.map.datastore.PointOfInterest;
import org.mapsforge.map.datastore.Way;
import org.mapsforge.map.reader.MapFile;

import java.io.*;
import java.text.Normalizer;
import java.util.*;

/**
 * Builds a TinyMaps search index from a Mapsforge .map file. Runs on a PC or CI, never on the head unit.
 * Usage: java BuildIndex in.map out.tmix   (format: see app SearchIndex.java)
 */
public class BuildIndex {
    static final int BUCKETS = 37 * 37;

    public static void main(String[] args) throws IOException {
        MapFile map = new MapFile(new File(args[0]));
        Map<String, String> records = new LinkedHashMap<>();
        byte bz = 14, qz = 17;
        org.mapsforge.core.model.BoundingBox bb = map.boundingBox();
        int x0 = MercatorProjection.longitudeToTileX(bb.minLongitude, bz), x1 = MercatorProjection.longitudeToTileX(bb.maxLongitude, bz);
        int y0 = MercatorProjection.latitudeToTileY(bb.maxLatitude, bz), y1 = MercatorProjection.latitudeToTileY(bb.minLatitude, bz);
        int scale = 1 << (qz - bz);
        for (int x = x0; x <= x1; x++) {
            for (int y = y0; y <= y1; y++) {
                Tile ul = new Tile(x * scale, y * scale, qz, 256);
                Tile lr = new Tile(x * scale + scale - 1, y * scale + scale - 1, qz, 256);
                if (!map.supportsTile(ul) && !map.supportsTile(lr)) continue;
                MapReadResult r;
                try { r = map.readNamedItems(ul, lr); } catch (Throwable e) { continue; }
                if (r == null) continue;
                for (PointOfInterest p : r.pois) add(records, p.tags, p.position);
                for (Way w : r.ways) {
                    LatLong at = w.labelPosition;
                    if (at == null && w.latLongs.length > 0 && w.latLongs[0].length > 0) at = w.latLongs[0][w.latLongs[0].length / 2];
                    if (at != null) add(records, w.tags, at);
                }
            }
            if ((x - x0) % 50 == 0) System.out.println("column " + (x - x0) + "/" + (x1 - x0) + ", " + records.size() + " names");
        }
        map.close();

        ByteArrayOutputStream[] buckets = new ByteArrayOutputStream[BUCKETS];
        for (String line : records.values()) {
            String norm = line.substring(0, line.indexOf('\t'));
            Set<Integer> in = new HashSet<>();
            String[] words = norm.split(" ");
            for (String w : words) {
                if (words.length > 1 && (w.equals("jalan") || w.equals("gang"))) continue;
                if (w.length() >= 2) in.add(code(w.charAt(0)) * 37 + code(w.charAt(1)));
            }
            byte[] bytes = (line + "\n").getBytes("UTF-8");
            for (int b : in) {
                if (buckets[b] == null) buckets[b] = new ByteArrayOutputStream();
                buckets[b].write(bytes);
            }
        }
        try (DataOutputStream out = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(args[1])))) {
            out.writeBytes("TMIX1");
            long at = 5 + 8L * (BUCKETS + 1);
            for (int i = 0; i < BUCKETS; i++) {
                out.writeLong(at);
                if (buckets[i] != null) at += buckets[i].size();
            }
            out.writeLong(at);
            for (ByteArrayOutputStream b : buckets) if (b != null) b.writeTo(out);
        }
        System.out.println(records.size() + " names written to " + args[1]);
    }

    static int code(char c) {
        return c >= 'a' && c <= 'z' ? c - 'a' + 1 : c >= '0' && c <= '9' ? c - '0' + 27 : 0;
    }

    static String norm(String s) {
        String n = Normalizer.normalize(s, Normalizer.Form.NFD).replaceAll("\\p{M}+", "");
        n = n.toLowerCase(Locale.US).replaceAll("[^a-z0-9]+", " ").trim();
        return (" " + n + " ").replace(" jl ", " jalan ").replace(" jln ", " jalan ").replace(" gg ", " gang ").trim();
    }

    static String tag(List<Tag> tags, String key) {
        for (Tag t : tags) if (key.equals(t.key)) return t.value;
        return null;
    }

    static void add(Map<String, String> records, List<Tag> tags, LatLong p) {
        String raw = tag(tags, "name");
        if (raw == null || raw.isEmpty()) return;
        String name = MapDataStore.extract(raw, null);
        if (name == null) return;
        name = name.replace('\t', ' ').replace('\n', ' ').trim();
        String n = norm(name);
        if (n.isEmpty()) return;
        String[] kind = kind(tags, n);
        int la = (int) Math.round(p.latitude * 1e5), lo = (int) Math.round(p.longitude * 1e5);
        // One entry per name per roughly 1 km, so a long street is not listed piece by piece.
        String key = n + "|" + (la / 1000) + "|" + (lo / 1000);
        records.putIfAbsent(key, n + "\t" + name + "\t" + kind[0] + "\t" + kind[1] + "\t" + la + "\t" + lo);
    }

    // Icon groups, same numbers as the app's Ui.T_* constants.
    static String[] kind(List<Tag> tags, String n) {
        String hw = tag(tags, "highway"), am = tag(tags, "amenity"), sh = tag(tags, "shop");
        if (hw != null) return new String[]{hw.startsWith("motorway") ? "Jalan tol" : hw.startsWith("trunk") || hw.startsWith("primary") ? "Jalan utama" : "Jalan", "8"};
        if (am != null) {
            switch (am) {
                case "fuel": return new String[]{"SPBU", "0"};
                case "hospital": return new String[]{"Rumah sakit", "2"};
                case "clinic": return new String[]{"Klinik", "2"};
                case "doctors": return new String[]{"Praktik dokter", "2"};
                case "pharmacy": return new String[]{"Apotek", "7"};
                case "atm": return new String[]{"ATM", "3"};
                case "bank": return new String[]{"Bank", "3"};
                case "place_of_worship": return new String[]{worship(tag(tags, "religion"), n), "4"};
                case "restaurant": return new String[]{"Restoran", "5"};
                case "fast_food": return new String[]{"Cepat saji", "5"};
                case "cafe": return new String[]{"Kafe", "5"};
                case "parking": return new String[]{"Parkir", "6"};
                case "school": return new String[]{"Sekolah", "9"};
                case "university": case "college": return new String[]{"Kampus", "9"};
                case "police": return new String[]{"Polisi", "9"};
                case "marketplace": return new String[]{"Pasar", "9"};
                default: return new String[]{"Fasilitas umum", "9"};
            }
        }
        if (sh != null) {
            if (sh.equals("car_repair")) return new String[]{"Bengkel mobil", "1"};
            if (sh.startsWith("motorcycle")) return new String[]{"Bengkel motor", "1"};
            if (sh.equals("supermarket")) return new String[]{"Supermarket", "9"};
            if (sh.equals("convenience")) return new String[]{"Minimarket", "9"};
            return new String[]{"Toko", "9"};
        }
        if (tag(tags, "tourism") != null) return new String[]{"Wisata & penginapan", "9"};
        String pl = tag(tags, "place");
        if (pl != null) return new String[]{pl.equals("city") || pl.equals("town") ? "Kota" : pl.equals("village") ? "Desa" : "Daerah", "9"};
        if (tag(tags, "building") != null) return new String[]{"Gedung", "9"};
        return new String[]{"Tempat", "9"};
    }

    static String worship(String religion, String n) {
        if (n.startsWith("masjid")) return "Masjid";
        if (n.startsWith("mus") || n.startsWith("langgar") || n.startsWith("surau")) return "Musala";
        if (n.startsWith("gereja")) return "Gereja";
        if ("muslim".equals(religion)) return "Masjid";
        if ("christian".equals(religion)) return "Gereja";
        if ("hindu".equals(religion)) return "Pura";
        if ("buddhist".equals(religion)) return "Vihara";
        return "Tempat ibadah";
    }
}
