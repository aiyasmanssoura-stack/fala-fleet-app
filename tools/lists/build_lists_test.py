"""Builds the TEST copy with: fleet list settings (Default view / All details with Registration, Insurance, FNRC, Masar),
Download (PDF / Excel), and the Site column of 3XL Truck and Six Wheel following the daily map.
Run from the repo root:  python3 tools/lists/build_lists_test.py [SOURCE_DIR]   (default source = daily-test, which has the daily map)
Writes lists-test/. Does not touch index.html or next/ or daily-test/."""
import os, sys, shutil
root = os.getcwd(); srcdir = sys.argv[1] if len(sys.argv) > 1 else 'daily-test'; out = os.path.join(root, 'lists-test')
LIVE = os.environ.get('LIVE') == '1'
s = open(os.path.join(root, srcdir, 'index.html'), encoding='utf-8').read()
def rep(s, a, b, count=1):
    n = s.count(a)
    if n != count: sys.exit('anchor found %d times (wanted %d): %s' % (n, count, a[:80]))
    return s.replace(a, b)

s = s.replace('<title>FALA Fleet Registry (TEST: daily locations)</title>', '<title>FALA Fleet Registry (TEST: list details and download)</title>').replace('<title>FALA Fleet Registry</title>', '<title>FALA Fleet Registry (TEST: list details and download)</title>')

# 0. To chase = marked TASK only; a Noted item needs no action (his words, 9 Dec)
s = rep(s, "el('kC').textContent = cats.reduce((s,c)=>s+c.task+c.note,0);", "el('kC').textContent = cats.reduce((s,c)=>s+c.task,0);")
s = rep(s, "chase: {lab:'To chase',      pick:i=>i.st==='task'||i.st==='note'},", "chase: {lab:'To chase',      pick:i=>i.st==='task'},")
s = rep(s, '<div class="note">marked TASK or carrying a note</div>', '<div class="note">marked TASK</div>')

# 0c. our two yards (DIC Yard, Fala Yard Jabel Ali) get a GOLD RING on the map pin and on their card (his word, 10 Dec: only the gold ring, nothing else)
s = rep(s, """    <circle class="halo" cx="${x}" cy="${y}" r="9" fill="var(--brand)" opacity=".15"/>""", """    <circle class="halo" cx="${x}" cy="${y}" r="9" fill="var(--brand)" opacity=".15"/>${/^(DIC Yard|Fala Yard Jabel Ali)$/.test(s.name)?`<circle cx="${x}" cy="${y}" r="10" fill="none" stroke="#d9a400" stroke-width="2.5"/>`:''}""")
s = rep(s, """<div class="rc" data-site="${esc(s.name)}" title=""", """<div class="rc${/^(DIC Yard|Fala Yard Jabel Ali)$/.test(s.name)?' yard':''}" data-site="${esc(s.name)}" title=""")
s = rep(s, "#pgMap .rc svg{flex:none}", "#pgMap .rc svg{flex:none}\n#pgMap .rc.yard{border-color:#d9a400;box-shadow:0 0 0 2px #d9a400}")

# 0b. map: places typed in the daily entry are matched to the Places list (his words, 9 Dec): DIC Yard and Fala Yard Jabel Ali are our yards,
# Expo = Expo Dubai (several projects), RMC = The Valley, Agency / Sajaa are not on the map; a place the map does not know leaves the truck at its board site.
s = rep(s, """      if(Object.prototype.hasOwnProperty.call(map, v.plate)){ const t0 = byName.get(map[v.plate]); if(t0 && t0.kind !== 'archive') t0.v.push(v); return; }
      let t = home;""", """      if(Object.prototype.hasOwnProperty.call(map, v.plate)){
        const nm = String(map[v.plate] || '').trim();
        if(!nm) return;                                    // no place (Day OFF and the like): not on the map
        let t0 = byName.get(nm);
        if(!t0){
          /* several places in one entry ("DIC / Expo / RMC"): only the FIRST is on the map, the others are secondary */
          const first = nm.split('/')[0].trim();
          const AL = [[/^dic\\b/i, 'DIC Yard'], [/^(jabel|jebel) ali/i, 'Fala Yard Jabel Ali'], [/^expo\\b/i, 'Expo Dubai'], [/^oasis/i, 'Oasis Emaar'], [/^amia\\b/i, 'AMIA'], [/^(rmc|ru[ck]e?n\\s*mira)/i, 'The Valley'], [/^(agency|sajaa)/i, null]];
          const a = AL.find(x => x[0].test(first));
          if(a){ if(a[1] === null) return; t0 = byName.get(a[1]); }
          else t0 = byName.get(first) || D.sites.find(s2 => first.toLowerCase().indexOf(s2.name.toLowerCase()) === 0);
        }
        if(t0){ if(t0.kind !== 'archive') t0.v.push(v); return; }
      }
      let t = home;""")

# 1. the list: four new columns after Papers
s = rep(s, '<th>Driver / operator</th><th>Papers</th><th>Updated</th></tr></thead>\n      <tbody id="fListBody">',
           '<th>Driver / operator</th><th>Papers</th><th>Registration</th><th>Insurance</th><th>FNRC</th><th>Masar</th><th>AMIA pass</th><th>Fujairah permit</th><th>Equipment pass</th><th>Airside pass</th><th>Aber</th><th>Tahseel</th><th>RTA Sharjah</th><th>Trailer</th><th>Trailer reg.</th><th>Trailer insurance</th><th>Trailer Fuj. permit</th><th>Trailer other papers</th><th>Updated</th></tr></thead>\n      <tbody id="fListBody">')
s = rep(s, '''        <td><span class="pill ${pc}">${txt}</span></td>
        <td class="sm">${uk==='none'?'<span class="dash">never</span>':esc(uw)}</td></tr>`;
    }).join('') : `<tr><td colspan="8" ''', '''        <td><span class="pill ${pc}">${txt}</span></td>
        ${papCells(v)}
        <td class="sm">${uk==='none'?'<span class="dash">never</span>':esc(uw)}</td></tr>`;
    }).join('') : `<tr><td colspan="24" ''')
s = rep(s, "<td>${v.site?esc(v.site):'<span class=\"dash\">not set</span>'}</td>\n        <td>${v.driver?esc(v.driver):(v.trailer", "<td>${siteCell(v)}</td>\n        <td>${v.driver?esc(v.driver):(v.trailer")
s = rep(s, "${v.site?esc(v.site):'<span class=\"dash\">no site</span>'}${\n            v.driver", "${siteOf(v)?esc(siteOf(v)):'<span class=\"dash\">no site</span>'}${\n            v.driver")

HELP = r"""  /* ---- list details: the Site that follows the daily map (3XL and Six Wheel), and the four paper columns ---- */
  const DS_STATUS = ['Maintenance','Service','Day OFF','Transportation Only','Rented Out','Driver Issue'];
  const dsStatus = r => { const t = String(r.activity||'').trim().toLowerCase().replace(/\s+/g,' '); return DS_STATUS.find(w=>w.toLowerCase()===t) || r.status; };
  function siteOf(v){
    const r = window.DAYSITE && (v.cls==='3XL Truck' || v.cls==='Six Wheel') ? window.DAYSITE[v._id] : null;
    if(r){ const st = dsStatus(r); if(st && st!=='Active') return st; if(r.place) return r.place; }
    return v.site || '';
  }
  const siteCell = v => { const t = siteOf(v); return t ? esc(t) : '<span class="dash">not set</span>'; };
  const tagOf = (v,k)=>{ const t=(v.tags||[]).find(x=>x.k===k); return t ? String(t.v==null?'':t.v).trim() : ''; };
  const realTag = s => !!s && !['NA','N/A','NO','NONE','-','—'].includes(s.toUpperCase());
  function pcell(v, key, d0){   // {t, iso, s}
    const d = d0 || (v.dates||[]).find(x=>x.k===key);
    if(!d) return {t:'', iso:null, s:''};
    if(d.st==='date' && !d.v) return {t:'not recorded', iso:null, s:'blank'};
    const s = state(d);
    if(d.st==='date') return {t:fmt.format(parse(d.v)), iso:d.v, s: s==='ex'?'ex':s==='so'?'so':'ok'};
    if(s==='na') return {t:'NA', iso:null, s:'na'};
    if(s==='blank') return {t:'not recorded', iso:null, s:'blank'};
    if(s==='task') return {t:'to fill', iso:null, s:'task'};
    return {t:String(d.v||'noted'), iso:null, s:'note'};
  }
  const dHtml = c => !c.t ? '<span class="dash">—</span>' : c.s==='ex' ? `<span class="pill p-crit">${esc(c.t)}</span>` : c.s==='so' ? `<span class="pill p-warn">${esc(c.t)}</span>`
    : (c.s==='na'||c.s==='blank'||c.s==='task'||c.s==='note') ? `<span class="dash">${esc(c.t)}</span>` : esc(c.t);
  const XC = [['AMIA pass','d','AMIA landside pass','amia'],['Fujairah permit','d','Fujaira permit','fuj'],
    ['Equipment pass','x','Equipment Pass','equip'],['Airside pass','x','Airside Vehicle Pass','airside'],
    ['Aber','t','Aber Registered','aber'],['Tahseel','t','Tahseel Sharjah','tahseel'],['RTA Sharjah','t','Sharjah RTA Reg','rta'],
    ['Trailer','tr','plate','trplate'],['Trailer reg.','tr','Registration','trreg'],['Trailer insurance','tr','Insurance','trins'],
    ['Trailer Fuj. permit','tr','Fujaira permit','trfuj'],['Trailer other papers','tro','','trother']];
  const xdoc = (v,name) => { const e = window.EXTRAP && window.EXTRAP[v._id]; return e ? e[name] : null; };
  function xval(v,c){
    if(c[1]==='d') return pcell(v,c[2]);
    if(c[1]==='x') return pcell(v,c[2],xdoc(v,c[2]));
    if(c[1]==='t') return tagOf(v,c[2]);
    const kp = (v.kids||[])[0] || v.trailer;   // the coupled trailer: its own record, with its own papers
    if(!kp) return '';
    const k = typeof kp === 'object' ? kp : V[kp];
    if(!k) return c[2]==='plate' ? String(kp) : '';
    if(c[1]==='tr') return c[2]==='plate' ? String(k.plate||'') : pcell(k, c[2]);
    const bits = [];
    [['FNRC','FNRC WB tag'],['AMIA','AMIA landside pass']].forEach(a=>{ const q = pcell(k,a[1]); if(q.t && q.t!=='NA' && q.t!=='not recorded') bits.push(a[0]+' '+q.t); });
    [['Equipment','Equipment Pass'],['Airside','Airside Vehicle Pass']].forEach(a=>{ const q = pcell(k,a[1],xdoc(k,a[1])); if(q.t && q.t!=='NA' && q.t!=='not recorded') bits.push(a[0]+' '+q.t); });
    return bits.join(' · ');
  }
  const xHtml = x => typeof x==='object' ? `<td class="sm">${dHtml(x)}</td>` : `<td class="sm">${realTag(x)?esc(x):'<span class="dash">—</span>'}</td>`;
  function papCells(v){
    const f = pcell(v,'FNRC WB tag'), no = tagOf(v,'FNRC Tag No.'), mz = tagOf(v,'Masar Sharjah');
    return `<td class="sm">${dHtml(pcell(v,'Registration'))}</td><td class="sm">${dHtml(pcell(v,'Insurance'))}</td>`
      + `<td class="sm">${dHtml(f)}${realTag(no)?' <span class="sm">'+esc(no)+'</span>':''}</td>`
      + `<td class="sm">${realTag(mz)?esc(mz):'<span class="dash">—</span>'}</td>`
      + XC.map(c=>xHtml(xval(v,c))).join('');
  }
  const DL_ORDER = () => D.cats.map(c=>c.name);
  window.FLEETDL = {
    cur: () => listCls,
    classes: () => D.cats.map(c=>[c.name, D.order.map(p=>V[p]).filter(v=>v.cls===c.name && v.fleet!=='Out of fleet').length]).filter(c=>c[1]),
    rows: names => { const set = new Set(names), ord = DL_ORDER();
      return D.order.map(p=>V[p]).filter(v=>set.has(v.cls) && v.fleet!=='Out of fleet')
        .sort((a,b)=>ord.indexOf(a.cls)-ord.indexOf(b.cls)).map(v=>{
          const f = pcell(v,'FNRC WB tag'), no = tagOf(v,'FNRC Tag No.'), mz = tagOf(v,'Masar Sharjah');
          const wrap = c => c.t ? c : {t:'', iso:null, s:''};
          const o = {cls:v.cls, plate:v.plate, type:v.type||'', make:(window.makeOf?window.makeOf(v.model):'')||'', site:siteOf(v),
            driver: v.driver || (v.trailer ? 'pulled by '+v.trailer : ''),
            reg: wrap(pcell(v,'Registration')), ins: wrap(pcell(v,'Insurance')), fnrc: wrap(f), fnrcno: realTag(no)?no:'', masar: realTag(mz)?mz:''};
          XC.forEach(c=>{ const x = xval(v,c); o[c[3]] = typeof x==='object' ? wrap(x) : (realTag(x)?x:''); });
          return o;
        }); },
    repaint: () => { if(listCls) paint(el('fFind').value.trim().toLowerCase()); }
  };

  function paint(q){"""
s = rep(s, "\n  function paint(q){\n    const mine", "\n" + HELP + "\n    const mine")

# 2. the settings panel: Default view / All details, Reset = Default view, Download button next to the gear
s = rep(s, """  const getHidden = k => { try{ let raw = localStorage.getItem('fala.cols.'+k);
      if(raw == null && k.includes('¦Make')) raw = localStorage.getItem('fala.cols.'+k.replace('¦Make',''));
      const a = JSON.parse(raw); return Array.isArray(a)?a:[]; }catch(e){ return []; } };""",
"""  const XH = ['AMIA pass', 'Fujairah permit', 'Equipment pass', 'Airside pass', 'Aber', 'Tahseel', 'RTA Sharjah', 'Trailer', 'Trailer reg.', 'Trailer insurance', 'Trailer Fuj. permit', 'Trailer other papers'], NEWC = ['Registration','Insurance','FNRC','Masar'].concat(XH), DEFOFF = ['Code','Updated'].concat(NEWC);
  const isFleetKey = k => k.indexOf('pgFleet|') === 0 && k.indexOf('¦Registration¦Insurance¦FNRC¦Masar¦') > 0;
  const getHidden = k => { try{ let raw = localStorage.getItem('fala.cols.'+k);
      if(raw == null && isFleetKey(k)){ const kPrev = k.replace('¦Trailer¦Trailer reg.¦Trailer insurance¦Trailer Fuj. permit¦Trailer other papers','¦Reg. trailer'), rPrev = localStorage.getItem('fala.cols.'+kPrev);
        if(rPrev != null){ const a2 = JSON.parse(rPrev); return (Array.isArray(a2)?a2:[]).concat(['Trailer','Trailer reg.','Trailer insurance','Trailer Fuj. permit','Trailer other papers'].filter(x=>!(Array.isArray(a2)&&a2.includes(x)))); }
        const k12 = XH.reduce((a,h)=>a.split('¦'+h).join(''),k), r12 = localStorage.getItem('fala.cols.'+k12);
        if(r12 != null){ const a1 = JSON.parse(r12); return (Array.isArray(a1)?a1:[]).concat(XH.filter(x=>!(Array.isArray(a1)&&a1.includes(x)))); }
        const old = localStorage.getItem('fala.cols.'+k12.replace('¦Registration¦Insurance¦FNRC¦Masar','')); if(old == null) return DEFOFF.slice();
        const a0 = JSON.parse(old); return (Array.isArray(a0)?a0:[]).concat(NEWC.filter(x=>!(Array.isArray(a0)&&a0.includes(x)))); }
      if(raw == null && k.includes('¦Make')) raw = localStorage.getItem('fala.cols.'+k.replace('¦Make',''));
      const a = JSON.parse(raw); return Array.isArray(a)?a:[]; }catch(e){ return []; } };""")
s = rep(s, """            bar.innerHTML = '<button type="button" class="btn iconbtn" data-gear aria-expanded="false" title="Choose columns" aria-label="Choose columns">'+IC.gear+'</button><div class="colpop" hidden></div>';""",
"""            bar.innerHTML = (isFleetKey(key) ? '<button type="button" class="dlbtn" data-fdl>Download</button>' : '') + '<button type="button" class="btn iconbtn" data-gear aria-expanded="false" title="Choose columns" aria-label="Choose columns">'+IC.gear+'</button><div class="colpop" hidden></div>';""")
s = rep(s, """            pop.innerHTML = '<div class="cofix">'+(orig[fx-1]||'')+' stays first. Tick to show, drag or use the arrows to move.</div>'""",
"""            pop.innerHTML = (isFleetKey(key) ? '<div class="cview"><button type="button" data-cview="def">Default view</button><button type="button" data-cview="all">All details</button></div>' : '') + '<div class="cofix">'+(orig[fx-1]||'')+' stays first. Tick to show, drag or use the arrows to move.</div>'""")
s = rep(s, """          bar.querySelectorAll('input[data-cc]').forEach(cb=>{ cb.checked = !hid.includes(orig[+cb.dataset.cc]); });""",
"""          bar.querySelectorAll('input[data-cc]').forEach(cb=>{ cb.checked = !hid.includes(orig[+cb.dataset.cc]); });
          if(isFleetKey(key)){ const isDef = DEFOFF.length === hid.length && DEFOFF.every(x=>hid.includes(x)), isAll = !hid.length;
            bar.querySelectorAll('[data-cview]').forEach(b=>b.classList.toggle('on', b.dataset.cview==='all' ? isAll : isDef)); }""")
s = rep(s, """    if(rs){ const bar = rs.closest('.coltools'), k = bar.dataset.ck; setHidden(k, []); setOrder(k, null);""",
"""    const cv = e.target.closest('[data-cview]');
    if(cv){ const bar = cv.closest('.coltools'), k = bar.dataset.ck; setHidden(k, cv.dataset.cview==='all' ? [] : DEFOFF.slice()); delete sorts[k]; pass(); bar.querySelector('.colpop').hidden = false; return; }
    if(rs){ const bar = rs.closest('.coltools'), k = bar.dataset.ck; setHidden(k, isFleetKey(k) ? DEFOFF.slice() : []); setOrder(k, null);""")

# 3. the download module
js = open(os.path.join(root, 'tools/lists/fleetdl.js'), encoding='utf-8').read().replace('__ENV__', 'live' if LIVE else 'test')
assert '</script' not in js
s = s.rstrip() + '\n<script>\n' + js + '\n</script>\n'

os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
for f in ['geo.js','icons.js','appdata.js','xlexport.js','xlsx.js','xlloc.js','icon-32.png','icon-180.png','icon-192.png','icon-512.png','apple-touch-icon.png','manifest.webmanifest']:
    shutil.copy(os.path.join(root, srcdir, f), os.path.join(out, f))
shutil.copytree(os.path.join(root, srcdir, 'assets'), os.path.join(out, 'assets'), dirs_exist_ok=True)
print('built', out, len(s))
