# Suara panduan TinyMaps (gratis, non-komersial)

TinyMaps tidak membawa suara panduan dan tidak mengunduhnya sendiri. File di folder ini disediakan terpisah untuk siapa saja yang mau memakainya.

**Unduh:** https://raw.githubusercontent.com/FaraCrea/TinyMapsOffline_Release/main/suara/suara-id.zip

## Lisensi: CC BY-NC-SA 4.0
- Gratis, tetapi **hanya untuk pemakaian non-komersial**. Tidak boleh dijual atau dimasukkan ke produk berbayar.
- Wajib menyebut sumber (di bawah), dan hasil olahan memakai lisensi yang sama.
- Dengan mengunduh, kamu sendiri yang menerima lisensi itu: https://creativecommons.org/licenses/by-nc-sa/4.0/

## Sumber
Model Piper `id_ID-news_tts-medium` (rhasspy/piper-voices), dilatih dari dataset berita bahasa Indonesia
(Sakti dkk., https://github.com/s-sakti/data_indsp_news_tts), disempurnakan dari suara Hi-Fi TTS (Cori Samuel, CC BY 4.0).
Klip dibuat dengan Piper memakai `tools/voice/make_piper.sh` di repo TinyMapsOffline. Teks lengkap: `LICENSE.txt` di dalam zip.

## Memasang
Ekstrak zip, simpan semua file `.ogg` di folder mana saja (flashdisk atau memori internal). Nama file harus sama (`kiri.ogg`, `kanan.ogg`, ...).
Lalu di TinyMaps: Setelan, Suara panduan, **Folder suara** (tunjuk folder itu), lalu pilih **Klip dari folder suara**.

## Tanggung jawab
Suara ini bukan bagian dari TinyMaps. Fara Creative tidak menjual, tidak mengunduhkan, dan tidak menjamin suara ini; mengunduh dan mematuhi lisensinya adalah tanggung jawab masing-masing pemakai. Tanpa suara ini TinyMaps tetap berjalan penuh (mesin suara TTS, bip, atau suara dimatikan).

---

## Paket English (`suara-en.zip`)
Suara English dari model Kokoro-82M (hexgrad), suara `af_heart`, lisensi Apache 2.0 (gratis, boleh komersial, sebut sumbernya). Sumber model: https://huggingface.co/hexgrad/Kokoro-82M. Nama file sama dengan paket Indonesia; pasang di folder terpisah, pilih lewat **Folder suara**, lalu ganti **Bahasa suara panduan** ke English.
