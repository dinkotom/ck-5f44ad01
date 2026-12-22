/**
 * Co kde je? — API nad Google Tabulkou „Co kde je – data“.
 *
 * Vkládá se do tabulky přes Rozšíření → Apps Script a nasazuje jako
 * webová aplikace (Spustit jako: já, Přístup: Kdokoli).
 *
 * GET              → {ok, items:[…]}
 * POST (text/plain JSON):
 *   {action:"add",    item:{nazev, misto, detail, stitky}}
 *   {action:"update", item:{id, nazev, misto, detail, stitky}}
 *   {action:"delete", id}
 *   → {ok, items:[…]}   (vždy vrací aktuální seznam)
 *
 * Data: první list tabulky, sloupce id | nazev | misto | detail | stitky | upraveno.
 * Řádky přidané ručně v tabulce (bez id) dostanou id automaticky.
 * Smazané věci se přesouvají na list „smazane“ (nic se neztratí).
 */

var COLS = ['id', 'nazev', 'misto', 'detail', 'stitky', 'upraveno'];
var MAX = { nazev: 200, misto: 80, detail: 500, stitky: 200 };

function doGet() {
  return json_({ ok: true, items: list_() });
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var req = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    if (req.action === 'add') {
      var it = clean_(req.item);
      it.id = 'v' + Utilities.getUuid().replace(/-/g, '').slice(0, 8);
      var sh = sheet_();
      var r = sh.getLastRow() + 1;
      write_(sh, r, it);
    } else if (req.action === 'update') {
      var it2 = clean_(req.item);
      it2.id = String((req.item && req.item.id) || '');
      var row = findRow_(it2.id);
      if (!row) throw new Error('Věc nenalezena – mezitím ji asi někdo smazal.');
      write_(sheet_(), row, it2);
    } else if (req.action === 'delete') {
      var id = String(req.id || '');
      var row2 = findRow_(id);
      if (!row2) throw new Error('Věc nenalezena – mezitím ji asi někdo smazal.');
      var sh2 = sheet_();
      var vals = sh2.getRange(row2, 1, 1, COLS.length).getDisplayValues()[0];
      var trash = trash_();
      trash.appendRow(vals.concat([stamp_()]));
      sh2.deleteRow(row2);
    } else {
      throw new Error('Neznámá akce.');
    }
    return json_({ ok: true, items: list_() });
  } catch (err) {
    return json_({ ok: false, error: String(err.message || err), items: list_() });
  } finally {
    lock.releaseLock();
  }
}

// --- interní -----------------------------------------------------------------

function sheet_() {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  if (sh.getLastRow() === 0) sh.appendRow(COLS);
  return sh;
}

function trash_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName('smazane');
  if (!sh) {
    sh = ss.insertSheet('smazane');
    sh.appendRow(COLS.concat(['smazano']));
  }
  return sh;
}

function list_() {
  var sh = sheet_();
  var n = sh.getLastRow() - 1;
  if (n < 1) return [];
  var rng = sh.getRange(2, 1, n, COLS.length);
  var v = rng.getDisplayValues();
  var items = [];
  for (var i = 0; i < v.length; i++) {
    var r = v[i];
    if (!String(r[1]).trim()) continue;          // prázdný řádek
    if (!r[0]) {                                  // ručně přidaný řádek → doplnit id
      r[0] = 'v' + Utilities.getUuid().replace(/-/g, '').slice(0, 8);
      sh.getRange(i + 2, 1).setNumberFormat('@').setValue(r[0]);
    }
    items.push({ id: r[0], nazev: r[1], misto: r[2], detail: r[3], stitky: r[4], upraveno: r[5] });
  }
  return items;
}

function findRow_(id) {
  if (!id) return 0;
  var sh = sheet_();
  var n = sh.getLastRow() - 1;
  if (n < 1) return 0;
  var ids = sh.getRange(2, 1, n, 1).getDisplayValues();
  for (var i = 0; i < ids.length; i++) if (ids[i][0] === id) return i + 2;
  return 0;
}

function clean_(it) {
  it = it || {};
  var o = {};
  ['nazev', 'misto', 'detail', 'stitky'].forEach(function (k) {
    o[k] = String(it[k] == null ? '' : it[k]).replace(/\s+/g, ' ').trim().slice(0, MAX[k]);
  });
  if (!o.nazev) throw new Error('Chybí název věci.');
  if (!o.misto) o.misto = 'Nezařazeno';
  return o;
}

function write_(sh, row, it) {
  // formát „@“ = prostý text: hodnoty se nepřevádějí na čísla/data;
  // apostrof před = + - @ zabrání tomu, aby se text vyhodnotil jako vzorec
  var t = function (s) { return /^[=+\-@]/.test(s) ? "'" + s : s; };
  sh.getRange(row, 1, 1, COLS.length)
    .setNumberFormat('@')
    .setValues([[it.id, t(it.nazev), t(it.misto), t(it.detail), t(it.stitky), stamp_()]]);
}

function stamp_() {
  return Utilities.formatDate(new Date(), 'Europe/Prague', 'd. M. yyyy H:mm');
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o))
    .setMimeType(ContentService.MimeType.JSON);
}
