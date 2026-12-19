// TinyMaps: penerima kiriman "Tempat bersama", versi 2.
// Kiriman dari aplikasi masuk ke tab PERTAMA spreadsheet ini (biasanya Sheet1), satu baris per tempat,
// dengan judul kolom di baris 1. Baris lama dari tab "kiriman" (versi 1) tetap dibaca.
//
// Memantau:
//   - Buka spreadsheet ini: tab pertama berisi semua kiriman, terbaru di bawah.
//   - Atau buka link /exec ditambah ?info=1 : nama dan link spreadsheet, jumlah kiriman, kiriman terakhir.
//   - Link /exec tanpa tambahan: semua tempat sebagai teks (dibaca server TinyMaps tiap malam).
// Baris yang salah boleh dihapus langsung di sheet; malam berikutnya ikut hilang dari Tempat bersama.

const HEADER = ['Waktu kirim', 'Nama tempat', 'Alamat', 'Lintang', 'Bujur'];
const MAX_BYTES = 20 * 1024 * 1024;
const MAX_ROWS = 100000;

function main_() {
  const sh = SpreadsheetApp.getActive().getSheets()[0];
  if (sh.getLastRow() === 0) {
    sh.appendRow(HEADER);
    sh.getRange(1, 1, 1, HEADER.length).setFontWeight('bold');
    sh.setFrozenRows(1);
  }
  return sh;
}

function doPost(e) {
  const body = e && e.postData ? e.postData.contents : '';
  if (!body) return text_('kosong');
  if (body.length > MAX_BYTES) return text_('terlalu besar');
  const rows = [];
  const now = new Date();
  for (const line of body.split('\n')) {
    const p = line.split('\t');
    if (p.length < 4) continue;
    const name = String(p[0]).trim().slice(0, 120);
    const addr = String(p[1]).trim().slice(0, 200);
    const lat = Number(p[2]), lon = Number(p[3]);
    // Hanya tempat di sekitar Indonesia, nama tidak kosong.
    if (!name || !isFinite(lat) || !isFinite(lon) || lat < -12 || lat > 8 || lon < 94 || lon > 142) continue;
    rows.push([now, name, addr, lat, lon]);
    if (rows.length >= MAX_ROWS) break;
  }
  if (!rows.length) return text_('tidak ada baris yang sah');
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const sh = main_();
    sh.getRange(sh.getLastRow() + 1, 1, rows.length, 5).setValues(rows);
  } finally {
    lock.releaseLock();
  }
  return text_('ok ' + rows.length);
}

// Every place row in every tab: name in column B, latitude and longitude numbers in D and E.
function allRows_() {
  const out = [];
  for (const sh of SpreadsheetApp.getActive().getSheets()) {
    if (sh.getLastRow() === 0) continue;
    for (const r of sh.getDataRange().getValues()) {
      if (r.length < 5 || !r[1] || typeof r[3] !== 'number' || typeof r[4] !== 'number') continue;
      out.push(r);
    }
  }
  return out;
}

function doGet(e) {
  const rows = allRows_();
  if (e && e.parameter && e.parameter.info) {
    const ss = SpreadsheetApp.getActive();
    let last = null;
    for (const r of rows) if (r[0] instanceof Date && (!last || r[0] > last)) last = r[0];
    return text_([
      'Penerima Tempat bersama TinyMaps (versi 2)',
      'Spreadsheet: ' + ss.getName(),
      'Link: ' + ss.getUrl(),
      'Kiriman tersimpan: ' + rows.length + ' tempat',
      'Kiriman terakhir: ' + (last ? Utilities.formatDate(last, 'Asia/Jakarta', 'd MMM yyyy HH.mm') + ' WIB' : 'belum ada'),
    ].join('\n'));
  }
  return text_(rows.map(r => [r[1], r[2], r[3], r[4]].map(String).map(s => s.replace(/[\t\n]/g, ' ')).join('\t')).join('\n'));
}

function text_(s) {
  return ContentService.createTextOutput(s).setMimeType(ContentService.MimeType.TEXT);
}
