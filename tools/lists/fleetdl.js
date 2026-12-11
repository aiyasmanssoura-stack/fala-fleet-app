/* Fleet list: Download (PDF or Excel) with a choice of vehicles and details, and the Site column that follows the daily map.
   Needs window.FLEETDL (rows, classes, cur) which the page code sets up beside the list. Values only, no formulas, no library. */
(function(){
'use strict';
const ENV = '__ENV__';
const NAVY = '#16305C';
const TODAY = new Date(Date.now() + 4*3600e3);
const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const dLong = TODAY.getUTCDate() + ' ' + MON[TODAY.getUTCMonth()] + ' ' + TODAY.getUTCFullYear();
const dIso = TODAY.toISOString().slice(0,10);
const esc = s => String(s==null?'':s).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

/* ---------- the Site column follows the daily map (trucks only) ---------- */
function loadDaily(n){
  if(!window.APPDATA || typeof sb === 'undefined' || window.MYROLE === undefined){ if(n < 80) setTimeout(()=>loadDaily(n+1), 500); return; }
  const from = new Date(Date.now() + 4*3600e3 - 60*86400e3).toISOString().slice(0,10);
  (async ()=>{
    try{
      let all = [], f = 0;
      for(;;){
        const r = await sb.from('loc_days').select('vehicle_id,day,status,place,activity').eq('env', ENV).gte('day', from).lte('day', dIso).order('day', {ascending:false}).range(f, f+999);
        if(r.error) throw r.error; all = all.concat(r.data); if(r.data.length < 1000) break; f += 1000;
      }
      const m = {}; all.forEach(r=>{ if(!m[r.vehicle_id]) m[r.vehicle_id] = r; });
      window.DAYSITE = m;
      try{
        const NM = ['Equipment Pass','Airside Vehicle Pass','Registered Trailer'];
        const pt = await sb.from('paper_types').select('id,name').in('name', NM); if(pt.error) throw pt.error;
        const nameOf = {}; pt.data.forEach(t=>{ nameOf[t.id] = t.name; });
        const ids = Object.keys(nameOf).map(Number), ex = {}; let g = 0;
        for(;;){
          const r = await sb.from('papers').select('vehicle_id,paper_type_id,state,expiry,note').eq('is_current', true).in('paper_type_id', ids).not('vehicle_id','is',null).range(g, g+999);
          if(r.error) throw r.error;
          r.data.forEach(p=>{ const nm = nameOf[p.paper_type_id]; if(!nm) return;
            const note = String(p.note==null?'':p.note).replace(/\s+/g,' ').trim();
            const d = (p.state==='Date' && p.expiry) ? {st:'date', v:String(p.expiry).slice(0,10)} : p.state==='NA' ? {st:'na', v:'NA'} : p.state==='TASK' ? {st:'task', v:note||'TASK'} : (p.state==='Note' && note) ? {st:'note', v:note} : {st:'blank', v:''};
            d.k = nm; d.thr = 30; (ex[p.vehicle_id] = ex[p.vehicle_id] || {})[nm] = d; });
          if(r.data.length < 1000) break; g += 1000;
        }
        window.EXTRAP = ex;
      }catch(x){ console.warn('extra papers', x); }
      if(window.FLEETDL && window.FLEETDL.repaint) window.FLEETDL.repaint();
    }catch(x){ console.warn('daily site', x); }
  })();
}
loadDaily(0);

/* ---------- styles ---------- */
const st = document.createElement('style');
st.textContent = `
.coltools{gap:8px;align-items:center}
.coltools .dlbtn{font:inherit;font-size:13px;font-weight:600;border:1px solid var(--ring);background:var(--surface);color:var(--ink);border-radius:8px;padding:6px 12px;cursor:pointer}
.coltools .dlbtn:hover{border-color:var(--brand)}
.colpop .cview{display:flex;gap:2px;background:var(--soft,#f1efe8);border-radius:8px;padding:2px;margin:2px 0 8px}
.colpop .cview button{flex:1;font:inherit;font-size:12px;border:0;background:transparent;color:inherit;border-radius:6px;padding:5px 8px;cursor:pointer}
.colpop .cview button.on{background:var(--surface);box-shadow:0 0 0 1px var(--ring);font-weight:600}
.fdl-ov{position:fixed;inset:0;background:rgba(10,20,40,.45);z-index:90;display:flex;align-items:center;justify-content:center;padding:16px}
.fdl{background:var(--surface);color:var(--ink);border:1px solid var(--ring);border-radius:14px;width:min(400px,100%);max-height:calc(100vh - 32px);overflow:auto;padding:16px 18px;font-size:13px}
.fdl h3{margin:0;font-size:15px}
.fdl .fh{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}
.fdl .fx{border:0;background:transparent;color:var(--muted);font-size:18px;cursor:pointer;line-height:1}
.fdl .fl{font-size:11.5px;color:var(--muted);margin:12px 0 6px}
.fdl .seg{display:flex;gap:2px;background:var(--soft,#f1efe8);border-radius:8px;padding:2px}
.fdl .seg button{flex:1;font:inherit;font-size:12.5px;border:0;background:transparent;color:inherit;border-radius:6px;padding:6px 8px;cursor:pointer}
.fdl .seg button.on{background:var(--surface);box-shadow:0 0 0 1px var(--ring);font-weight:600}
.fdl label.r{display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--ring);cursor:pointer}
.fdl label.r .n{flex:1}
.fdl label.r .c{color:var(--muted);font-size:12px}
.fdl .cls{padding:4px 0 6px 24px;display:flex;flex-wrap:wrap;gap:4px 14px}
.fdl .cls label{display:flex;align-items:center;gap:6px;cursor:pointer;font-size:12.5px}
.fdl .go{display:block;width:100%;margin-top:14px;border:0;border-radius:8px;padding:9px;background:${NAVY};color:#fff;font:inherit;font-weight:600;cursor:pointer}
.fdl .go[disabled]{opacity:.5;cursor:default}
.fdl .er{color:var(--crit,#c0392b);font-size:12px;margin-top:8px}
`;
document.head.appendChild(st);

/* ---------- what can be included ---------- */
const INC = [
  ['type',  'Type, make',   [['type','Type'],['make','Make']]],
  ['where', 'Site, driver', [['site','Site'],['driver','Driver / operator']]],
  ['reg',   'Registration', [['reg','Registration expiry']]],
  ['ins',   'Insurance',    [['ins','Insurance expiry']]],
  ['fnrc',  'FNRC',         [['fnrc','FNRC expiry'],['fnrcno','FNRC tag no.']]],
  ['masar', 'Masar',        [['masar','Masar no.']]],
  ['amia',  'AMIA pass',    [['amia','AMIA pass expiry']]],
  ['fuj',   'Fujairah permit', [['fuj','Fujairah permit expiry']]],
  ['equip', 'Equipment pass', [['equip','Equipment pass expiry']]],
  ['airside','Airside pass',  [['airside','Airside pass expiry']]],
  ['aber',  'Aber',         [['aber','Aber registered']]],
  ['tahseel','Tahseel',     [['tahseel','Tahseel Sharjah']]],
  ['rta',   'RTA Sharjah',  [['rta','Sharjah RTA reg']]],
  ['trailer','Coupled trailer', [['trplate','Trailer plate'],['trreg','Trailer registration expiry'],['trins','Trailer insurance expiry'],['trfuj','Trailer Fujairah permit expiry'],['trother','Trailer other papers']]],
];

/* ---------- small helpers ---------- */
function dateSerial(iso){ const p = iso.split('-'); return Math.round((Date.UTC(+p[0], +p[1]-1, +p[2]) - Date.UTC(1899,11,30)) / 86400000); }
const dFmt = iso => { const p = iso.split('-'); return (+p[2]) + ' ' + MON[+p[1]-1] + ' ' + p[0].slice(2); };
function cellOf(c){   // {t:text, iso:'2027-03-12'|null, s:'ok'|'so'|'ex'|''}
  if(!c) return {t:'', iso:null, s:''};
  return c;
}
function colsFor(inc){ const out = []; INC.forEach(g=>{ if(inc.includes(g[0])) g[2].forEach(c=>{ if(g[0]!=='trailer' || S.tsub.has(c[0])) out.push(c); }); }); return out; }
function textOf(r, k){ const v = r[k]; return v && typeof v === 'object' ? v.t : (v || ''); }

/* ---------- Excel ---------- */
const CRC = (()=>{ const t = new Uint32Array(256); for(let n=0;n<256;n++){ let c=n; for(let k=0;k<8;k++) c = c&1 ? 0xEDB88320 ^ (c>>>1) : c>>>1; t[n]=c>>>0; } return t; })();
const crc32 = u8 => { let c = 0xFFFFFFFF; for(let i=0;i<u8.length;i++) c = CRC[(c^u8[i])&255] ^ (c>>>8); return (c^0xFFFFFFFF)>>>0; };
function zip(files){
  const enc = new TextEncoder(), parts = [], central = []; let off = 0;
  const u16 = n=>[n&255,(n>>8)&255], u32 = n=>[n&255,(n>>>8)&255,(n>>>16)&255,(n>>>24)&255];
  for(const f of files){
    const name = enc.encode(f.name), data = f.data, crc = crc32(data);
    const head = new Uint8Array([0x50,0x4B,3,4,...u16(20),...u16(0x0800),...u16(0),...u16(0),...u16(0x21),...u32(crc),...u32(data.length),...u32(data.length),...u16(name.length),...u16(0)]);
    parts.push(head, name, data);
    central.push(new Uint8Array([0x50,0x4B,1,2,...u16(20),...u16(20),...u16(0x0800),...u16(0),...u16(0),...u16(0x21),...u32(crc),...u32(data.length),...u32(data.length),...u16(name.length),...u16(0),...u16(0),...u16(0),...u16(0),...u32(0),...u32(off)]), name);
    off += head.length + name.length + data.length;
  }
  let cs = 0; central.forEach(c=>{ cs += c.length; });
  const end = new Uint8Array([0x50,0x4B,5,6,...u16(0),...u16(0),...u16(files.length),...u16(files.length),...u32(cs),...u32(off),...u16(0)]);
  const all = parts.concat(central, [end]); let n = 0; all.forEach(p=>{ n += p.length; });
  const out = new Uint8Array(n); let o = 0; all.forEach(p=>{ out.set(p,o); o += p.length; }); return out;
}
const xe = t => String(t==null?'':t).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g,'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const colL = i => { let s = ''; i++; while(i>0){ const m = (i-1)%26; s = String.fromCharCode(65+m)+s; i = Math.floor((i-1)/26); } return s; };

async function makeXlsx(o){   // o: {title, sub, cols:[[key,label]], rows:[row], logo:Uint8Array|null}
  const enc = new TextEncoder(), cols = o.cols;
  // style ids: 0 normal, 1 title, 2 sub, 3 header, 4 body, 5 body red, 6 body amber, 7 date, 8 date red, 9 date amber, 10 body shaded? (not used)
  const styles = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    + '<numFmts count="1"><numFmt numFmtId="164" formatCode="dd\\ mmm\\ yyyy"/></numFmts>'
    + '<fonts count="6">'
    + '<font><sz val="10"/><color rgb="FF14181D"/><name val="Calibri"/></font>'
    + '<font><b/><sz val="20"/><color rgb="FF16305C"/><name val="Calibri"/></font>'
    + '<font><sz val="10"/><color rgb="FF5F5E5A"/><name val="Calibri"/></font>'
    + '<font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>'
    + '<font><b/><sz val="10"/><color rgb="FFC0392B"/><name val="Calibri"/></font>'
    + '<font><b/><sz val="10"/><color rgb="FF7A5A06"/><name val="Calibri"/></font></fonts>'
    + '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF16305C"/><bgColor indexed="64"/></patternFill></fill></fills>'
    + '<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border><border><left/><right/><top/><bottom style="thin"><color rgb="FFE1E6EC"/></bottom><diagonal/></border></borders>'
    + '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
    + '<cellXfs count="10">'
    + '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
    + '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment vertical="center"/></xf>'
    + '<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment vertical="center"/></xf>'
    + '<xf numFmtId="0" fontId="3" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="center"/></xf>'
    + '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1"/>'
    + '<xf numFmtId="0" fontId="4" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1"/>'
    + '<xf numFmtId="0" fontId="5" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1"/>'
    + '<xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left"/></xf>'
    + '<xf numFmtId="164" fontId="4" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left"/></xf>'
    + '<xf numFmtId="164" fontId="5" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left"/></xf>'
    + '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>';
  const strCell = (ref, s, t) => '<c r="'+ref+'" s="'+s+'" t="inlineStr"><is><t xml:space="preserve">'+xe(t)+'</t></is></c>';
  const HR = 4;   // header row
  let rowsX = '';
  rowsX += '<row r="1" ht="42" customHeight="1">' + strCell('B1', 1, o.title) + '</row>';
  rowsX += '<row r="2" ht="16" customHeight="1">' + strCell('B2', 2, o.sub) + '</row>';
  rowsX += '<row r="'+HR+'" ht="20" customHeight="1">' + cols.map((c,i)=>strCell(colL(i)+HR, 3, c[1])).join('') + '</row>';
  o.rows.forEach((r,ri)=>{
    const rn = HR + 1 + ri;
    rowsX += '<row r="'+rn+'">' + cols.map((c,i)=>{
      const ref = colL(i)+rn, v = r[c[0]];
      if(v && typeof v === 'object'){
        if(v.iso) return '<c r="'+ref+'" s="'+(v.s==='ex'?8:v.s==='so'?9:7)+'"><v>'+dateSerial(v.iso)+'</v></c>';
        return strCell(ref, v.s==='ex'?5:v.s==='so'?6:4, v.t);
      }
      return v ? strCell(ref, 4, v) : '<c r="'+ref+'" s="4"/>';
    }).join('') + '</row>';
  });
  const widths = cols.map((c,i)=>{ let m = c[1].length; o.rows.forEach(r=>{ m = Math.max(m, textOf(r,c[0]).length + 2); }); return Math.min(Math.max(m+2, 11), 38); });
  const lastRef = colL(cols.length-1) + (HR + o.rows.length);
  const sheet = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
    + '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>'
    + '<sheetViews><sheetView workbookViewId="0" showGridLines="0"><pane ySplit="'+HR+'" topLeftCell="A'+(HR+1)+'" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
    + '<sheetFormatPr defaultRowHeight="15"/>'
    + '<cols>' + widths.map((w,i)=>'<col min="'+(i+1)+'" max="'+(i+1)+'" width="'+w+'" customWidth="1"/>').join('') + '</cols>'
    + '<sheetData>' + rowsX + '</sheetData>'
    + '<autoFilter ref="A'+HR+':'+lastRef+'"/>'
    + '<pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.3" footer="0.3"/><pageSetup paperSize="8" orientation="landscape" fitToWidth="1" fitToHeight="0"/>'
    + (o.logo ? '<drawing r:id="rId1"/>' : '') + '</worksheet>';
  const files = [
    {name:'[Content_Types].xml', data: enc.encode('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>' + (o.logo ? '<Override PartName="/xl/drawings/drawing1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>' : '') + '</Types>')},
    {name:'_rels/.rels', data: enc.encode('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')},
    {name:'xl/workbook.xml', data: enc.encode('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Fleet Registry" sheetId="1" r:id="rId1"/></sheets><definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="0" hidden="1">\'Fleet Registry\'!$A$'+HR+':$'+lastRef.replace(/(\d+)$/,'$$$1')+'</definedName></definedNames></workbook>')},
    {name:'xl/_rels/workbook.xml.rels', data: enc.encode('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')},
    {name:'xl/styles.xml', data: enc.encode(styles)},
    {name:'xl/worksheets/sheet1.xml', data: enc.encode(sheet)},
  ];
  if(o.logo){
    files.push({name:'xl/worksheets/_rels/sheet1.xml.rels', data: enc.encode('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>')});
    files.push({name:'xl/drawings/drawing1.xml', data: enc.encode('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><xdr:oneCellAnchor><xdr:from><xdr:col>0</xdr:col><xdr:colOff>60000</xdr:colOff><xdr:row>0</xdr:row><xdr:rowOff>40000</xdr:rowOff></xdr:from><xdr:ext cx="480000" cy="480000"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="App logo" descr="Fleet Registry"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr><xdr:blipFill><a:blip xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:embed="rId1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill><xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="480000" cy="480000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>')});
    files.push({name:'xl/drawings/_rels/drawing1.xml.rels', data: enc.encode('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image1.png"/></Relationships>')});
    files.push({name:'xl/media/image1.png', data: o.logo});
  }
  return zip(files);
}

/* ---------- PDF (A4 landscape, Helvetica, the logo as a JPEG) ---------- */
function makePdf(o, jpeg){   // jpeg: {w,h,bytes}|null
  const W = 842, H = 595, M = 28, FS = 8, RH = 15, HEADH = 50;
  const cv = document.createElement('canvas').getContext('2d');
  const meas = (s, bold) => { cv.font = (bold?'bold ':'') + FS + 'px Helvetica, Arial, sans-serif'; return cv.measureText(s).width; };
  const avail = W - 2*M, LFS = 6.5, CH = 23;
  const lmeas = s => { cv.font = 'bold ' + LFS + 'px Helvetica, Arial, sans-serif'; return cv.measureText(s).width; };
  const nat = c => { let m = lmeas(c[1]); o.rows.forEach(r=>{ m = Math.max(m, meas(textOf(r,c[0]))); }); return Math.min(m + 14, 200); };
  // all the details of one vehicle stay together in one block: the plate at the left, the other details in rows right under each other,
  // every value with its small heading above it
  const first = o.cols[0], rest = o.cols.slice(1), fw = Math.max(nat(first), 52);
  const lines = []; { let cur0 = [], sum = fw;
    rest.forEach(c=>{ const w = nat(c); if(cur0.length && sum + w > avail){ lines.push(cur0); cur0 = []; sum = fw; } cur0.push([c, w]); sum += w; });
    if(cur0.length) lines.push(cur0); }
  lines.forEach(ln=>{ const tw = ln.reduce((a,x)=>a+x[1],0), k = (avail - fw) / tw; ln.forEach(x=>{ x[1] *= k; }); });
  const R = lines.length, BH = R * CH + 4;
  const fit = (s, w, bold) => { s = String(s); if(meas(s,bold) <= w-8) return s; while(s.length > 1 && meas(s+'...',bold) > w-8) s = s.slice(0,-1); return s + '...'; };
  const lat = s => { let t = ''; for(const ch of String(s)){ const c = ch.charCodeAt(0); t += c < 256 ? ch : '?'; } return t.replace(/\\/g,'\\\\').replace(/\(/g,'\\(').replace(/\)/g,'\\)'); };
  const f2 = n => (Math.round(n*100)/100).toString();
  const pages = []; let cur = null, y = 0;
  const newPage = isFirst => { cur = []; pages.push(cur); y = H - M;
    if(isFirst){
      if(jpeg) cur.push('q 36 0 0 36 '+M+' '+f2(y-36)+' cm /Im1 Do Q');
      cur.push('BT /F2 18 Tf 0.086 0.188 0.361 rg '+(M+46)+' '+f2(y-17)+' Td ('+lat(o.title)+') Tj ET');
      cur.push('BT /F1 9 Tf 0.37 0.37 0.35 rg '+(M+46)+' '+f2(y-32)+' Td ('+lat(o.sub)+') Tj ET');
      y -= HEADH;
    }
  };
  newPage(true);
  const colOf = s => s==='ex' ? '0.753 0.224 0.169' : s==='so' ? '0.478 0.353 0.024' : (s==='na'||s==='blank'||s==='task'||s==='note') ? '0.37 0.37 0.35' : '0.078 0.094 0.114';
  o.rows.forEach((r,ri)=>{
    if(y - BH < M + 14) newPage(false);
    cur.push(ri % 2 ? '0.965 0.973 0.984 rg '+M+' '+f2(y-BH)+' '+f2(avail)+' '+BH+' re f' : '1 1 1 rg');
    cur.push('0.086 0.188 0.361 rg '+M+' '+f2(y-BH)+' 3 '+BH+' re f');   // navy edge marks where one vehicle starts
    cur.push('BT /F2 9 Tf 0.078 0.094 0.114 rg '+f2(M+8)+' '+f2(y-CH+6)+' Td ('+lat(fit(textOf(r,first[0]),fw,true))+') Tj ET');
    lines.forEach((ln,k)=>{
      let x = M + fw; const top = y - 2 - k*CH;
      ln.forEach(([c,w])=>{
        const v = r[c[0]], t = textOf(r,c[0]), s = v && typeof v === 'object' ? v.s : '', hot = s==='ex' || s==='so';
        cur.push('BT /F1 '+LFS+' Tf 0.5 0.5 0.48 rg '+f2(x+4)+' '+f2(top-8)+' Td ('+lat(fit(c[1],w,false))+') Tj ET');
        if(t) cur.push('BT /F'+(hot?'2':'1')+' '+FS+' Tf '+colOf(s)+' rg '+f2(x+4)+' '+f2(top-18)+' Td ('+lat(fit(t,w,hot))+') Tj ET');
        x += w;
      });
    });
    cur.push('0.882 0.902 0.925 RG 0.4 w '+M+' '+f2(y-BH)+' m '+f2(M+avail)+' '+f2(y-BH)+' l S');
    y -= BH;
  });
  const objs = []; const add = s => { objs.push(s); return objs.length; };
  const enc = new TextEncoder();
  const fontReg = add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>');
  const fontBold = add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>');
  let imgObj = 0;
  if(jpeg){ imgObj = objs.length + 1; objs.push({img:jpeg}); }
  const pageIds = [], pagesId = objs.length + 1 + pages.length * 2 + 0;   // reserved: pages object is added last
  const np = pages.length;
  pages.forEach((p,i)=>{
    const body = p.join('\n') + '\nBT /F1 7 Tf 0.37 0.37 0.35 rg '+M+' 16 Td (Fleet Registry - '+lat(dLong)+') Tj ET\nBT /F1 7 Tf 0.37 0.37 0.35 rg '+(W-M-50)+' 16 Td (Page '+(i+1)+' of '+np+') Tj ET';
    const cid = add({stream: body});
    pageIds.push(add('<< /Type /Page /Parent '+pagesId+' 0 R /MediaBox [0 0 '+W+' '+H+'] /Contents '+cid+' 0 R /Resources << /Font << /F1 '+fontReg+' 0 R /F2 '+fontBold+' 0 R >>'+(imgObj?' /XObject << /Im1 '+imgObj+' 0 R >>':'')+' >> >>'));
  });
  const pg = add('<< /Type /Pages /Kids [' + pageIds.map(i=>i+' 0 R').join(' ') + '] /Count ' + np + ' >>');
  if(pg !== pagesId) throw new Error('pdf ids');
  const cat = add('<< /Type /Catalog /Pages ' + pg + ' 0 R >>');
  const info = add('<< /Title (' + lat(o.title) + ') /Producer (Fleet Registry app) >>');
  const chunks = []; let len = 0; const offs = [];
  const push = u8 => { chunks.push(u8); len += u8.length; };
  const lt = s => { const u = new Uint8Array(s.length); for(let i=0;i<s.length;i++) u[i] = s.charCodeAt(i) & 255; return u; };
  push(lt('%PDF-1.4\n%\xE2\xE3\xCF\xD3\n'));
  objs.forEach((ob,i)=>{
    offs.push(len); push(lt((i+1)+' 0 obj\n'));
    if(typeof ob === 'string') push(lt(ob));
    else if(ob.stream != null){ const b = lt(ob.stream); push(lt('<< /Length '+b.length+' >>\nstream\n')); push(b); push(lt('\nendstream')); }
    else { push(lt('<< /Type /XObject /Subtype /Image /Width '+ob.img.w+' /Height '+ob.img.h+' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length '+ob.img.bytes.length+' >>\nstream\n')); push(ob.img.bytes); push(lt('\nendstream')); }
    push(lt('\nendobj\n'));
  });
  const xr = len;
  push(lt('xref\n0 '+(objs.length+1)+'\n0000000000 65535 f \n' + offs.map(o2=>String(o2).padStart(10,'0')+' 00000 n \n').join('')));
  push(lt('trailer\n<< /Size '+(objs.length+1)+' /Root '+cat+' 0 R /Info '+info+' 0 R >>\nstartxref\n'+xr+'\n%%EOF'));
  const out = new Uint8Array(len); let p = 0; chunks.forEach(c=>{ out.set(c,p); p += c.length; }); return out;
}

/* ---------- the logo ---------- */
async function logoBytes(){
  try{ const r = await fetch('icon-192.png'); if(!r.ok) return null; return new Uint8Array(await r.arrayBuffer()); }catch(x){ return null; }
}
async function logoJpeg(){
  try{
    const r = await fetch('icon-192.png'); if(!r.ok) return null;
    const bmp = await createImageBitmap(await r.blob());
    const c = document.createElement('canvas'); c.width = bmp.width; c.height = bmp.height;
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0,0,c.width,c.height); g.drawImage(bmp,0,0);
    const b64 = c.toDataURL('image/jpeg', 0.92).split(',')[1], bin = atob(b64), u = new Uint8Array(bin.length);
    for(let i=0;i<bin.length;i++) u[i] = bin.charCodeAt(i);
    return {w:c.width, h:c.height, bytes:u};
  }catch(x){ return null; }
}

/* ---------- the dialog ---------- */
const S = {fmt:'pdf', scope:'list', classes:new Set(), tsub:new Set(['trplate','trreg','trins','trfuj']), inc:INC.map(g=>g[0]), err:'', busy:false};
let ov = null;
function close(){ if(ov){ ov.remove(); ov = null; } }
function paintDlg(){
  const F = window.FLEETDL; if(!F || !ov) return;
  const cls = F.classes(), cur = F.cur();
  const nList = F.rows([cur]).length, nAll = F.rows(cls.map(c=>c[0])).length;
  const nSel = S.scope==='list' ? nList : S.scope==='all' ? nAll : F.rows([...S.classes]).length;
  ov.querySelector('.fdl').innerHTML = `
    <div class="fh"><h3>Download</h3><button class="fx" type="button" data-x aria-label="Close">&times;</button></div>
    <div class="fl">Format</div>
    <div class="seg"><button type="button" data-fmt="pdf" class="${S.fmt==='pdf'?'on':''}">PDF</button><button type="button" data-fmt="xlsx" class="${S.fmt==='xlsx'?'on':''}">Excel</button></div>
    <div class="fl">Which vehicles</div>
    <label class="r"><input type="radio" name="sc" value="list" ${S.scope==='list'?'checked':''}><span class="n">This list: ${esc(cur)}</span><span class="c">${nList}</span></label>
    <label class="r"><input type="radio" name="sc" value="all" ${S.scope==='all'?'checked':''}><span class="n">Whole fleet</span><span class="c">${nAll}</span></label>
    <label class="r"><input type="radio" name="sc" value="pick" ${S.scope==='pick'?'checked':''}><span class="n">Choose classes</span><span class="c">${S.scope==='pick'?nSel:''}</span></label>
    ${S.scope==='pick' ? '<div class="cls">'+cls.map(c=>'<label><input type="checkbox" data-cl="'+esc(c[0])+'" '+(S.classes.has(c[0])?'checked':'')+'>'+esc(c[0])+' <span class="c">'+c[1]+'</span></label>').join('')+'</div>' : ''}
    <div class="fl">Include (plate is always there)</div>
    ${INC.map(g=>'<label class="r"><input type="checkbox" data-inc="'+g[0]+'" '+(S.inc.includes(g[0])?'checked':'')+'><span class="n">'+esc(g[1])+'</span></label>'
      + (g[0]==='trailer' && S.inc.includes('trailer') ? '<div class="cls">'+g[2].map(c=>'<label><input type="checkbox" data-tsub="'+c[0]+'" '+(S.tsub.has(c[0])?'checked':'')+'>'+esc(c[1].replace(' expiry',''))+'</label>').join('')+'</div>' : '')).join('')}
    ${S.err ? '<div class="er">'+esc(S.err)+'</div>' : ''}
    <button class="go" type="button" data-go ${S.busy?'disabled':''}>${S.busy?'Preparing…':'Download '+(S.fmt==='pdf'?'PDF':'Excel')}</button><div class="fl" style="text-align:center;margin:8px 0 0">version 4 · coupled trailer</div>`;
}
function open(){
  if(ov) return; S.err = ''; S.busy = false; S.classes = new Set([window.FLEETDL.cur()]);
  ov = document.createElement('div'); ov.className = 'fdl-ov'; ov.innerHTML = '<div class="fdl" role="dialog" aria-modal="true" aria-label="Download"></div>';
  document.body.appendChild(ov); paintDlg();
  ov.addEventListener('click', e=>{
    if(e.target === ov || e.target.closest('[data-x]')){ close(); return; }
    const f = e.target.closest('[data-fmt]'); if(f){ S.fmt = f.dataset.fmt; paintDlg(); return; }
    if(e.target.closest('[data-go]')) go();
  });
  ov.addEventListener('change', e=>{
    const r = e.target.closest('input[name=sc]'); if(r){ S.scope = r.value; S.err = ''; paintDlg(); return; }
    const c = e.target.closest('[data-cl]'); if(c){ c.checked ? S.classes.add(c.dataset.cl) : S.classes.delete(c.dataset.cl); S.err = ''; paintDlg(); return; }
    const ts = e.target.closest('[data-tsub]'); if(ts){ if(ts.checked) S.tsub.add(ts.dataset.tsub); else S.tsub.delete(ts.dataset.tsub); return; }
    const i = e.target.closest('[data-inc]'); if(i){ const k = i.dataset.inc; S.inc = i.checked ? INC.map(g=>g[0]).filter(x=>S.inc.includes(x)||x===k) : S.inc.filter(x=>x!==k); paintDlg(); }
  });
  document.addEventListener('keydown', function esc1(e){ if(!ov){ document.removeEventListener('keydown', esc1); return; } if(e.key==='Escape'){ close(); document.removeEventListener('keydown', esc1); } });
}
function save(bytes, name, mime){
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([bytes], {type:mime})); a.download = name;
  document.body.appendChild(a); a.click(); setTimeout(()=>{ URL.revokeObjectURL(a.href); a.remove(); }, 1500);
}
async function go(){
  const F = window.FLEETDL; let names;
  if(S.scope==='list') names = [F.cur()]; else if(S.scope==='all') names = F.classes().map(c=>c[0]); else names = F.classes().map(c=>c[0]).filter(c=>S.classes.has(c));
  if(!names.length){ S.err = 'Choose at least one class.'; paintDlg(); return; }
  const rows = F.rows(names);
  if(!rows.length){ S.err = 'No vehicles in that choice.'; paintDlg(); return; }
  S.busy = true; S.err = ''; paintDlg();
  try{
    const cols = [['plate','Plate']]; if(names.length > 1) cols.push(['cls','Class']);
    colsFor(S.inc).forEach(c=>cols.push(c));
    const scopeName = S.scope==='all' ? 'Whole fleet' : names.length===1 ? names[0] : names.length + ' classes';
    const o = {title:'Fleet Registry', sub: scopeName + ' · ' + rows.length + ' vehicle' + (rows.length===1?'':'s') + ' · ' + dLong, cols, rows};
    const base = 'Fleet Registry ' + scopeName.replace(/[^A-Za-z0-9 ._-]/g,'') + ' ' + dIso;
    if(S.fmt==='pdf'){ const j = await logoJpeg(); save(makePdf(o, j), base + '.pdf', 'application/pdf'); }
    else { o.logo = await logoBytes(); save(await makeXlsx(o), base + '.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'); }
    close();
  }catch(x){ console.error(x); S.busy = false; S.err = 'Could not make the file. Try again.'; paintDlg(); }
}
document.addEventListener('click', e=>{ const b = e.target.closest('[data-fdl]'); if(b && window.FLEETDL){ e.preventDefault(); open(); } });
window.FLEETDL_TEST = {makePdf, makeXlsx};
})();
