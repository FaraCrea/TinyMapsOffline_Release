// TinyMaps: penerima kiriman "Tempat bersama" di Google Sheet milik pemilik aplikasi.
// Cara pasang: lihat tempat-bersama/README.md, bagian "Google Sheet".
// doPost menerima isi file ekspor TinyMaps (nama<TAB>alamat<TAB>lat<TAB>lon per baris) lalu menambah baris ke sheet "kiriman".
// doGet mengembalikan semua kiriman dalam format yang sama, dibaca oleh workflow shared-places.

const SHEET = 'kiriman';
const MAX_BYTES = 20 * 1024 * 1024;
const MAX_ROWS = 100000;

function sheet_() {
  const ss = SpreadsheetApp.getActive();
  return ss.getSheetByName(SHEET) || ss.insertSheet(SHEET);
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
    const sh = sheet_();
    sh.getRange(sh.getLastRow() + 1, 1, rows.length, 5).setValues(rows);
  } finally {
    lock.releaseLock();
  }
  return text_('ok ' + rows.length);
}

function doGet() {
  const values = sheet_().getDataRange().getValues();
  const out = [];
  for (const r of values) {
    if (r.length < 5 || !r[1]) continue;
    out.push([r[1], r[2], r[3], r[4]].map(String).map(s => s.replace(/[\t\n]/g, ' ')).join('\t'));
  }
  return text_(out.join('\n'));
}

function text_(s) {
  return ContentService.createTextOutput(s).setMimeType(ContentService.MimeType.TEXT);
}
