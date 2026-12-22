# TinyMaps – Rilis APK

Peta offline ringan untuk head unit mobil murah (RAM kecil). Kode sumber: privat.

Repo ini hanya berisi APK terbaru untuk head unit: `apk/TinyMaps-v0.12.28.apk` (0,9 MB), dan `latest.json` yang dibaca aplikasi untuk pembaruan otomatis. Versi lama tidak disediakan lagi.
Versi Google Play tidak diunduh dari sini.

## Cara pakai singkat
1. Pasang APK di head unit (Android 5.0 ke atas).
2. Salin file peta `.map` (format Mapsforge v5) ke folder `TinyMaps` di flashdisk USB.
3. Buka TinyMaps → Setelan → Peta & unduhan → pilih folder peta di USB.
4. Peta, data rute, dan indeks cari bisa diunduh dari menu yang sama. Data rute Jawa juga bisa disalin manual: `E105_S10.rd5` dan `E110_S10.rd5` dari brouter.de/brouter/segments4 ke folder yang sama dengan peta.

## Lisensi dan data
- Data aplikasi (indeks cari, tempat, tarif tol, Tempat bersama), paket relink LGPL Mapsforge, paket suara, dan kebijakan privasi ada di repo publik [FaraCrea/TinyMapsOffline_Data](https://github.com/FaraCrea/TinyMapsOffline_Data).
- Data peta: © OpenStreetMap contributors, ODbL 1.0. Mesin peta: Mapsforge (LGPL-3.0). Mesin rute: BRouter (MIT). Cuaca: MET Norway.
- Teks lisensi lengkap ada di dalam aplikasi (Setelan, Tentang).

## Riwayat

- v0.12.28 (23 Des 2026): rute jauh lewat Bali bisa dihitung; pengingat istirahat; peta tidak berkotak abu-abu terang saat zoom (gelap di mode malam); opsi peta buram sementara saat zoom.
- v0.12.27 (22 Des 2026): pencarian mengutamakan tempat paling cocok di dekatmu, tahan salah 1 huruf; peringatan rute memutar lewat kapal feri; unduh data rute 1 ketuk; suara panduan langsung bunyi; tulisan dan tombol lebih jelas.
- v0.12.26 (22 Des 2026): satu jalur pembaruan untuk semua pengguna. Rangkuman 0.12: pilihan rute dengan biaya tol dan BBM, pencarian lebih tepat, Tempat bersama, unduhan data bisa dipilih, Setelan dirapikan.
- v0.11.2 (18 Des 2026): versi final pra-rilis, halaman Tentang & pembaruan dirombak.
- v0.11.1 (18 Des 2026): tombol peta di kiri-tengah, km/j kiri bawah, konfirmasi hapus bookmark, layar salat baru dengan hadis dan ayat harian.
- v0.11.0 (18 Des 2026): poles HUD kaca, kecepatan kiri atas, peta malam gaya Google Maps, Setelan dirapikan, hapus bookmark.
- v0.10.5 (17 Des 2026): jarak jalan dan garis lurus di kartu masjid, arah ikon posisi, pengaman gambar saat zoom.
- v0.10.4 (17 Des 2026): pencarian masjid lebih tepat, ikon masjid, nama susunan layar, pratinjau tampilan asli.
- v0.10.3 (17 Des 2026): jarak masjid lewat jalan, panah tepi layar, setelan zoom masjid, pratinjau susunan layar.
- v0.10.2 (17 Des 2026): masjid terdekat langsung di peta, layar waktu salat baru.
- v0.10.1 (17 Des 2026): tata letak Sudut dirapikan, suara English memakai klip.
- v0.10.0 (17 Des 2026): tema HUD Sudut Pro dan Panel kiri, tema Bawah dihapus.
- v0.9.2 (17 Des 2026): tombol cepat Bookmark, ikon berwarna, kolom cari pas isi, biaya BBM berkoma, slider lebih jelas.
- v0.9.1 (17 Des 2026): perbaiki aplikasi langsung tertutup saat dibuka.
- v0.9.0 (17 Des 2026): riwayat perjalanan + GPX, biaya BBM dan tol, cadangan, Plus Code, cari alamat online dan cuaca saat diketuk.
- v0.8.0 (17 Des 2026): bookmark alamat, pengingat servis, suara panduan English, tampilan lebih rapi.- v0.7.2: ukuran tombol peta per elemen (cari, kompas, GPS, slider lebih kecil), menu dan huruf lebih kecil, posisi pengaturan tetap setelah ganti ukuran, info suara baru, layar tes suara baru, atribusi peta di pojok, tujuan hilang setelah navigasi berhenti.
- v0.7.1: folder suara bisa dipilih di mana saja (flashdisk atau internal). Catatan syarat: suara gratis adalah unduhan terpisah dan tanggung jawab pemakai.
- v0.7.0: aplikasi tidak lagi mengunduh suara. Ada layar info suara gratis non-komersial (tautan, lisensi, cara memasang).
- v0.6.9: paket suara kini memakai suara Piper (gratis, non-komersial) dengan layar lisensi sebelum unduh. Suara rekaman lama dibuang.
- v0.6.8: suara panduan kini paket terpisah yang diunduh sendiri (tidak ikut di aplikasi, APK jadi lebih kecil). Pilihan suara: Mati, Paket suara, atau Mesin suara (TTS).
- v0.6.7: pilihan Cara menggambar layar (Normal atau Aman) di Setelan untuk mengatasi kotak putih berkedip.
- v0.6.6: ukuran tombol peta, menu, dan huruf bisa diatur terpisah; kartu masjid tidak terpotong; warna peta siang mirip Google Maps.
- v0.6.5: suara panduan memakai rekaman suara Fara Creative, peringatan jarak jauh di 1 km dan 500 m, zoom keluar dibatasi agar RAM aman.
- v0.6.4: slider zoom, alamat jalan dan wilayah di hasil cari, jumlah satelit saat mencari GPS, menu setelan dikelompokkan, kendaraan awal mobil.
- v0.6.3: folder peta tetap diingat setelah head unit dinyalakan ulang, persen saat mengunduh pembaruan, tampilan jadwal salat baru.
- v0.6.2: perjalanan jauh menampilkan pilihan lewat tol atau tanpa tol, peringatan sebelum jalan, zoom lebih hemat RAM di head unit 1 GB, catatan penutupan tidak normal di Tentang.
- v0.6.1: tombol dan menu lebih besar (bisa diatur), rute memakai tol saat diizinkan, zoom lebih ringan, teks kalkulasi rute, rekaman suara dibaca langsung dari APK.
- v0.6.0: daftar belokan, tombol jalan salah, pilihan rute, ikon posisi (titik, panah, mobil, motor), tombol cepat bisa diatur, kategori cari berikon, hapus riwayat, masjid 4 arah, garis rute hijau di malam hari.
- v0.5.3: rute tidak lagi masuk tol lewat jalan terowongan, "hindari tol" mencakup semua ruas tol, rute jauh jauh lebih cepat, pilihan utamakan jalan besar, kartu di layar tidak terpotong, tes suara menampilkan hasil.
- v0.5.2: tombol Setelan saat navigasi, layar tegak diperbaiki, pemasangan pembaruan berlanjut sendiri setelah izin, ukuran file di cek pembaruan peta.
- v0.5.1: tanggal data peta, unduh indeks cari untuk peta yang sudah terpasang, cek pembaruan peta menawarkan file yang belum ada.
- v0.5.0: tiga susunan layar, cari sambil mengetik, tema malam Senja/Malam/Pekat, gerak peta halus, panduan suara rekaman, hindari tol, bip kecepatan, unduhan lanjut di latar belakang, simpan ke flashdisk atau internal, pembaruan otomatis, layar lisensi.
- v0.4.0: tampilan kartu untuk cari dan tempat, jenis tempat jelas (Masjid, Gereja, Pura, Candi…), kompas dan putar peta dua jari, tombol Tampilan, mode malam ikut matahari, peta siang lembut, chip RAM opsional, perbaikan suara (tes suara, pilihan jalur suara), bip lewat batas kecepatan.
- v0.3.0: navigasi belok demi belok offline (motor/mobil), suara panduan, hitung ulang rute, cari tempat/jalan dan kategori terdekat offline, batas kecepatan, zoom otomatis, cek pembaruan.
- v0.2.0: peta tidak lagi putih saat RAM menipis, tema TinyMaps Lite (lebih ringan), tombol kompas untuk peta ikut arah jalan.
- v0.1.0: versi uji pertama.
