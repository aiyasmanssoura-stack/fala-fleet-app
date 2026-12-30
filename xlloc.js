/* xlloc.js - the daily locations Excel, one tab per day, in the owner's own layout (30 Dec 2026).
   FalaLoc.make({ tabs:[{ name:'4 Dec', title:'FALA FLEET LOCATIONS 4th Dec 2026', rows:[{plate,type,make,driver,status,place,activity,note,accident}] }] }) -> Promise<Uint8Array>
   Values only, no formulas. Writes the Excel XML and a stored zip itself, no library. */
(function (root) {
'use strict';
const xe = t => String(t == null ? '' : t).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
const crc32 = u8 => { let c = 0xFFFFFFFF; for (let i = 0; i < u8.length; i++) c = CRC[(c ^ u8[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
function zip(files) {
  const enc = new TextEncoder(), parts = [], central = []; let off = 0;
  const u16 = n => [n & 255, (n >> 8) & 255], u32 = n => [n & 255, (n >>> 8) & 255, (n >>> 16) & 255, (n >>> 24) & 255];
  for (const f of files) {
    const name = enc.encode(f.name), data = f.data, crc = crc32(data);
    const head = new Uint8Array([0x50, 0x4B, 3, 4, ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crc), ...u32(data.length), ...u32(data.length), ...u16(name.length), ...u16(0)]);
    parts.push(head, name, data);
    central.push(new Uint8Array([0x50, 0x4B, 1, 2, ...u16(20), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crc), ...u32(data.length), ...u32(data.length), ...u16(name.length), ...u16(0), ...u16(0), ...u16(0), ...u16(0), ...u32(0), ...u32(off)]), name);
    off += head.length + name.length + data.length;
  }
  let csize = 0; central.forEach(c => { csize += c.length; });
  const end = new Uint8Array([0x50, 0x4B, 5, 6, ...u16(0), ...u16(0), ...u16(files.length), ...u16(files.length), ...u32(csize), ...u32(off), ...u16(0)]);
  const all = parts.concat(central, [end]); let n = 0; all.forEach(p => { n += p.length; });
  const out = new Uint8Array(n); let o = 0; all.forEach(p => { out.set(p, o); o += p.length; }); return out;
}

/* styles: font ids, fills, borders, then a registry of cell formats */
const FONTS = [
  '<font><sz val="8"/><color rgb="FF000000"/><name val="Segoe UI"/></font>',
  '<font><b/><sz val="8"/><color rgb="FF000000"/><name val="Segoe UI"/></font>',
  '<font><b/><sz val="8"/><color rgb="FFF2F2F2"/><name val="Segoe UI"/></font>',
  '<font><b/><sz val="20"/><color rgb="FF000000"/><name val="Calibri"/></font>',
  '<font><b/><sz val="11"/><color rgb="FF14181D"/><name val="Calibri"/></font>',
  '<font><b/><sz val="8"/><color rgb="FF0070C0"/><name val="Segoe UI"/></font>',
  '<font><b/><sz val="8"/><color rgb="FFFFE699"/><name val="Segoe UI"/></font>'];   // 0 text, 1 bold, 2 white, 3 title, 4 heading, 5 six wheel, 6 rented out
const FILLS = ['<fill><patternFill patternType="none"/></fill>', '<fill><patternFill patternType="gray125"/></fill>'];
const fillId = rgb => { const x = '<fill><patternFill patternType="solid"><fgColor rgb="FF' + rgb + '"/><bgColor indexed="64"/></patternFill></fill>'; let i = FILLS.indexOf(x); if (i < 0) { FILLS.push(x); i = FILLS.length - 1; } return i; };
const BORDERS = ['<border><left/><right/><top/><bottom/><diagonal/></border>',
  '<border><left style="thin"><color rgb="FF808080"/></left><right style="thin"><color rgb="FF808080"/></right><top style="thin"><color rgb="FF808080"/></top><bottom style="thin"><color rgb="FF808080"/></bottom><diagonal/></border>',
  '<border><left/><right/><top/><bottom style="medium"><color rgb="FFEDF0F4"/></bottom><diagonal/></border>'];
const XFS = []; const xfKey = {};
function xf(o) {   // {font, fill (rgb|null), border (0|1), h ('center'|'left')}
  const k = JSON.stringify(o); if (k in xfKey) return xfKey[k];
  const f = o.fill ? fillId(o.fill) : 0;
  XFS.push('<xf numFmtId="0" fontId="' + o.font + '" fillId="' + f + '" borderId="' + (o.border || 0) + '" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="' + (o.h || 'center') + '" vertical="center"' + (o.wrap ? ' wrapText="1"' : '') + '/></xf>');
  return (xfKey[k] = XFS.length - 1);
}
xf({ font: 0, fill: null, border: 0 });   // 0 default

const GREY = 'E7E6E6';
const STATUS = { 'Active': ['00B050', 2], 'Inactive': ['FF0000', 2], 'Day Off': ['808080', 2], 'Rented Out': ['808080', 6] };
const typeOf = t => /six/i.test(t) ? ['B4C6E7', 5] : /^3XL (trailer|truck)$/i.test(t) ? ['2F5597', 2] : ['000000', 2];   // crane, flatbed and other special trucks: black
const colL = n => String.fromCharCode(65 + n);
const WIDTHS = [2.1, 4.4, 13.2, 13.4, 10, 42.3, 12.3, 23.1, 31.4, 33.9];

function sheetXml(tab, sel) {
  const cell = (c, r, v, s) => '<c r="' + colL(c) + r + '" s="' + s + '"' + (typeof v === 'number' ? '><v>' + v + '</v></c>' : ' t="inlineStr"><is><t xml:space="preserve">' + xe(v) + '</t></is></c>');
  const blank = (c, r, s) => '<c r="' + colL(c) + r + '" s="' + s + '"/>';
  const rows = [];
  const tS = xf({ font: 3, fill: GREY, border: 0 });
  let t = '<row r="2" ht="23.4" customHeight="1">' + blank(0, 2, 0) + cell(1, 2, tab.title, tS);
  for (let c = 2; c <= 9; c++) t += blank(c, 2, tS);
  rows.push(t + '</row>');
  const hS = xf({ font: 4, fill: GREY, border: 1 }), hL = xf({ font: 4, fill: GREY, border: 1, h: 'left' });
  const heads = ['#', 'Plate No', 'Type', 'Make', 'Driver', 'STATUS', 'Location', 'Activity', 'Notes'];
  rows.push('<row r="3" ht="14.4" customHeight="1">' + blank(0, 3, 0) + heads.map((h, i) => cell(i + 1, 3, h, h === 'Driver' ? hL : hS)).join('') + '</row>');
  tab.rows.forEach((x, i) => {
    const r = 4 + i, st = STATUS[x.status] || [null, 0];
    const fill = st[0], fnt = st[1], ty = typeOf(x.type || '');
    const sCenter = xf({ font: 0, fill: null, border: 2 }), sBold = xf({ font: 1, fill: null, border: 2 }), sLeft = xf({ font: 0, fill: null, border: 2, h: 'left' }), sTy = xf({ font: ty[1], fill: ty[0], border: 2 });
    const sSt = xf({ font: fnt, fill: fill, border: 2 });
    rows.push('<row r="' + r + '" ht="12" customHeight="1">' + blank(0, r, 0) + cell(1, r, i + 1, sBold) + cell(2, r, x.plate, sBold) + cell(3, r, x.type || '', sTy) + cell(4, r, x.make || '', sCenter)
      + cell(5, r, x.driver || '', sLeft) + cell(6, r, x.status || '', sSt) + cell(7, r, x.place || '', sCenter) + cell(8, r, x.activity || '', sCenter) + cell(9, r, x.note || '', sCenter) + '</row>');
  });
  
  return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetPr><pageSetUpPr fitToPage="1"/></sheetPr><sheetViews><sheetView showGridLines="0"' + (sel ? ' tabSelected="1"' : '') + ' workbookViewId="0"/></sheetViews><sheetFormatPr defaultRowHeight="15"/><cols>'
    + WIDTHS.map((w, i) => '<col min="' + (i + 1) + '" max="' + (i + 1) + '" width="' + w + '" customWidth="1"/>').join('') + '</cols><sheetData>' + rows.join('') + '</sheetData><mergeCells count="1"><mergeCell ref="B2:J2"/></mergeCells><pageMargins left="0.5" right="0.5" top="0.5" bottom="0.5" header="0.3" footer="0.3"/><pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="1"/></worksheet>';
}

async function make(ctx) {
  const enc = new TextEncoder(), tabs = ctx.tabs, sheets = tabs.map((t, i) => sheetXml(t, i === tabs.length - 1));   // styles are registered while the sheets are written
  const styles = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="' + FONTS.length + '">' + FONTS.join('') + '</fonts><fills count="' + FILLS.length + '">' + FILLS.join('') + '</fills><borders count="' + BORDERS.length + '">' + BORDERS.join('') + '</borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="' + XFS.length + '">' + XFS.join('') + '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
  const files = [
    { name: '[Content_Types].xml', text: '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>' + tabs.map((t, i) => '<Override PartName="/xl/worksheets/sheet' + (i + 1) + '.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>').join('') + '</Types>' },
    { name: '_rels/.rels', text: '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>' },
    { name: 'xl/workbook.xml', text: '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><bookViews><workbookView firstSheet="' + Math.max(0, tabs.length - 8) + '" activeTab="' + (tabs.length - 1) + '"/></bookViews><sheets>' + tabs.map((t, i) => '<sheet name="' + xe(t.name) + '" sheetId="' + (i + 1) + '" r:id="rId' + (i + 1) + '"/>').join('') + '</sheets></workbook>' },
    { name: 'xl/_rels/workbook.xml.rels', text: '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + tabs.map((t, i) => '<Relationship Id="rId' + (i + 1) + '" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet' + (i + 1) + '.xml"/>').join('') + '<Relationship Id="rId' + (tabs.length + 1) + '" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>' },
    { name: 'xl/styles.xml', text: styles }
  ].concat(sheets.map((s, i) => ({ name: 'xl/worksheets/sheet' + (i + 1) + '.xml', text: s })));
  return zip(files.map(f => ({ name: f.name, data: enc.encode(f.text) })));
}
const api = { make };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.FalaLoc = api;
})(typeof window !== 'undefined' ? window : globalThis);
