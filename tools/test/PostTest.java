import java.io.*;
import java.net.*;

/** Same request as the app's upload, with a row the receiver rejects (0,0 is outside Indonesia), so nothing is written. */
public class PostTest {
    public static void main(String[] a) throws Exception {
        byte[] body = "Uji TinyMaps\t\t0\t0\n".getBytes("UTF-8");
        HttpURLConnection con = (HttpURLConnection) new URL(a[0]).openConnection();
        con.setInstanceFollowRedirects(false);
        con.setDoOutput(true);
        con.setRequestMethod("POST");
        con.setRequestProperty("Content-Type", "text/plain; charset=utf-8");
        con.setFixedLengthStreamingMode(body.length);
        try (OutputStream o = con.getOutputStream()) { o.write(body); }
        int code = con.getResponseCode();
        String loc = con.getHeaderField("Location");
        System.out.println("POST " + code + " location=" + (loc == null ? "-" : loc.substring(0, Math.min(60, loc.length()))));
        if ((code == 301 || code == 302 || code == 303) && loc != null) {
            con.disconnect();
            con = (HttpURLConnection) new URL(loc).openConnection();
            code = con.getResponseCode();
        }
        System.out.println("GET " + code);
        InputStream in = code == 200 ? con.getInputStream() : con.getErrorStream();
        if (in != null) try (BufferedReader r = new BufferedReader(new InputStreamReader(in, "UTF-8"))) {
            String s; int n = 0;
            while ((s = r.readLine()) != null && n++ < 5) System.out.println("> " + s.substring(0, Math.min(200, s.length())));
        }
    }
}
