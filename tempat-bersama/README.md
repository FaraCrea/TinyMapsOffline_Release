# Tempat bersama

Daftar tempat dari pencarian internet yang dibagikan untuk semua pengguna TinyMaps.

## Cara utama: tombol Unggah di aplikasi (Google Sheet)

Aplikasi mengirim file ekspor ke Google Sheet milik pemilik TinyMaps, tanpa login. Tiap malam
workflow `shared-places` membaca sheet itu, menggabungkannya dengan file di folder ini, lalu
menerbitkan `tempat-bersama.tmix`.

Memasang penerimanya (sekali saja, oleh pemilik aplikasi):
1. Buka sheets.new, beri nama misalnya "TinyMaps Tempat bersama".
2. Ekstensi > Apps Script. Hapus isi editor, tempel isi `tools/bersama/apps-script.gs`, simpan.
3. Terapkan > Deployment baru > pilih jenis "Aplikasi web".
   Jalankan sebagai: Saya. Yang memiliki akses: Siapa saja. Tekan Terapkan dan izinkan aksesnya
   (kalau muncul "Google belum memverifikasi aplikasi ini": Lanjutan > Buka ...).
4. Salin URL aplikasi web (berakhiran `/exec`). URL ini dipakai aplikasi untuk mengirim dan dibaca
   workflow `shared-places`.

Memantau: tab pertama spreadsheet berisi semua kiriman (baris 1 judul kolom). Link `/exec?info=1`
menampilkan nama dan link spreadsheet, jumlah kiriman, dan waktu kiriman terakhir.

Memperbarui skrip tanpa mengganti URL: tempel kode baru di Apps Script, simpan, lalu Terapkan >
Kelola deployment > ikon pensil > Versi: Versi baru > Terapkan.

Siapa pun yang punya aplikasi bisa mengirim, jadi skrip hanya menerima baris berformat benar dengan
koordinat di sekitar Indonesia. Baris yang salah bisa dihapus langsung di sheet.

## Cara lain: unggah file ke folder ini

1. Di TinyMaps: Pengaturan > Perjalanan & data > Bagikan dan gabungkan > Simpan sekarang.
2. Di GitHub, buka folder ini lalu Add file > Upload files, pilih file .tsv tadi, lalu Commit.
3. Server menggabungkan semua file (hanya menambah, tempat yang sama tidak dobel) dan menerbitkan
   `tempat-bersama.tmix` di rilis `data`.

Pengguna mengunduhnya di Pengaturan > Perjalanan & data > Tempat bersama.

Data berasal dari layanan pencarian berbasis OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0.
