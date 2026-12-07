"""Builds the TEST copy of the app with the Daily locations page: daily-test/index.html (+ the files it needs).
Run from the repo root:  python3 tools/daily/build_daily_test.py
Does not touch index.html or next/index.html."""
import os, re, shutil, sys
root = os.getcwd(); out = os.path.join(root, 'daily-test')
src = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
js = open(os.path.join(root, 'tools/daily/daily.js'), encoding='utf-8').read()
assert '</script' not in js

CSS = """
#dayBar1,#dayBar2{margin:0 0 10px}
#pgMap .mapbox{max-width:none}
.dl-tool{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:8px 10px;background:var(--surface);border:1px solid var(--ring);border-radius:12px;position:relative}
.dl-tool .dl-gap{width:6px}.dl-tool .dl-sp{flex:1}
.dl-tool .dl-date{font:inherit;font-size:13px;font-weight:700;border:1px solid var(--ring);background:var(--surface);color:var(--ink);border-radius:8px;padding:5px 12px;cursor:pointer}
.dl-tool .dl-date:hover{border-color:var(--brand)}
.dl-p,.dl-b{font:inherit;font-size:12.5px;font-weight:600;border:1px solid var(--ring);background:var(--surface);color:var(--ink);border-radius:99px;padding:4px 12px;cursor:pointer}
.dl-b{border-radius:8px;padding:5px 12px}
.dl-p:hover,.dl-b:hover{border-color:var(--brand)}
.dl-p[disabled],.dl-b[disabled]{opacity:.45;cursor:default}
.dl-p.on{background:var(--ink);color:var(--surface);border-color:var(--ink)}
.dl-tool .dl-p.on[data-a=save]{background:var(--brand);border-color:var(--brand);color:#fff;border-radius:8px}
.dl-pop{position:absolute;top:100%;left:8px;margin-top:6px;z-index:30;width:236px;background:var(--surface);border:1px solid var(--ring);border-radius:12px;padding:10px;box-shadow:0 8px 24px rgba(0,0,0,.14)}
.dl-pop .dh{display:flex;justify-content:space-between;align-items:center;font-size:13px;margin-bottom:6px}
.dl-pop .dn{font:inherit;font-size:16px;border:0;background:transparent;color:var(--ink);cursor:pointer;padding:0 8px;border-radius:6px}
.dl-pop .dn:hover{background:var(--panel-2,#eef0f4)}
.dl-pop .dg{display:grid;grid-template-columns:repeat(7,1fr);gap:2px;text-align:center}
.dl-pop .dg em{font-style:normal;font-size:10.5px;color:var(--muted);padding:2px 0}
.dl-pop .dc{position:relative;font:inherit;font-size:11.5px;border:0;background:transparent;color:var(--ink);border-radius:7px;padding:6px 0;cursor:pointer}
.dl-pop .dc:hover:not([disabled]){background:var(--panel-2,#eef0f4)}
.dl-pop .dc.fut{color:var(--muted);opacity:.45;cursor:default}
.dl-pop .dc.today{background:#F8C712;color:#253A89;font-weight:700}
.dl-pop .dc.pick{outline:2px solid var(--brand);outline-offset:-2px}
.dl-pop .dc i{position:absolute;left:50%;bottom:1px;width:5px;height:5px;margin-left:-2.5px;border-radius:50%}
.dl-pop .dc i.sv{background:#1D9E75}.dl-pop .dc i.dr{background:#EF9F27}
.dl-testline{font-size:11.5px;color:var(--muted);margin:6px 4px 0;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.dl-sm{font-size:11.5px;color:var(--muted);font-weight:400}
.dl-tag{font-size:12px;font-weight:600;padding:3px 10px;border-radius:99px;background:var(--panel-2,#eef0f4);color:var(--ink2)}
.dl-tag.ok{background:#e6f4ec;color:#1d6b3f}.dl-tag.warn{background:#fff3cd;color:#664d03}
#dayBoard .dl-sum{font-size:12.5px;color:var(--ink2);margin:0 4px 10px}
#dayBoard .dl-msg{border-radius:10px;padding:9px 14px;font-size:13px;margin:0 0 10px}
#dayBoard .dl-msg.ok{background:#e6f4ec;color:#1d6b3f;border:1px solid #b9dfc8}
#dayBoard .dl-msg.bad{background:#fdecea;color:#8a1c14;border:1px solid #f3c1bc}
#dayBoard .dl-note{display:flex;gap:10px;align-items:center;flex-wrap:wrap;background:#fff3cd;color:#664d03;border-radius:10px;padding:9px 14px;font-size:13px;margin:0 0 10px}
#dayBoard .dl-note input{flex:1;min-width:220px}
#dayBoard .dl-add input,#dayBoard .dl-add select,#dayBoard .dl-note input{font:inherit;font-size:12.5px;border:1px solid var(--ring);background:var(--surface);color:var(--ink);border-radius:8px;padding:5px 9px}
#dayBoard .dl-hd{font-size:12px;color:var(--muted);margin:14px 4px 6px}
#dayBoard .dl-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px}
#dayBoard .dl-box{background:var(--surface);border:1px solid var(--ring);border-radius:12px;padding:9px 10px;min-height:70px}
#dayBoard .dl-box.pool{margin-bottom:6px;border-style:dashed}
#dayBoard .dl-box.tk{background:var(--panel-2,#f6f7f9)}
#dayBoard .dl-box.over{outline:2px dashed var(--brand);background:rgba(37,58,137,.06)}
#dayBoard .dl-box .bt{display:flex;justify-content:space-between;align-items:flex-start;font-size:13px;font-weight:600;margin-bottom:6px;gap:6px}
#dayBoard .dl-box .bt small{display:block;font-weight:400;font-size:11px;color:var(--muted);line-height:1.3}
#dayBoard .dl-box .bt>div{line-height:1.25}
#dayBoard .dl-box .bt b{font-weight:600;font-size:12px;border-radius:10px;padding:1px 8px;color:#fff;flex:none}
#dayBoard .dl-box .bc{display:flex;flex-wrap:wrap;gap:4px}
#dayBoard .dl-card{font-size:11px;line-height:1.25;font-weight:600;padding:3px 7px;border:1px solid var(--ring);border-left:4px solid #888;border-radius:6px;background:var(--surface);cursor:grab;user-select:none}
#dayBoard .dl-card i{font-style:normal;font-weight:400;color:var(--muted);display:block;white-space:nowrap}
#dayBoard .dl-card.pick{outline:2px solid var(--brand)}
#dayBoard .dl-card.dirty{background:rgba(248,199,18,.18)}
#dayBoard .dl-add{display:flex;gap:8px;align-items:center;margin:12px 4px 0;font-size:12.5px;flex-wrap:wrap}
"""

TAB = """
    <button role="tab" id="tabDaily" aria-selected="false" aria-controls="pgDaily">
      <svg viewBox="0 0 17 17" fill="none" stroke="currentColor" stroke-width="1.5"
        stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="13" height="12" rx="2"/><path d="M2 7h13M6 1.5v3M11 1.5v3M5.5 10h2M9.5 10h2"/></svg>
      Daily setup <span class="cnt">TEST</span></button>"""
SECTION = '<section id="pgDaily" role="tabpanel" hidden><h2>Daily setup</h2><div id="dayBar2"></div><div id="dayBoard"></div></section>\n\n'

MAPDAY = """  /* TEST: the real map follows the daily boxes. map = { plate: place name }. Hired machines and anything not in the map stay where the board has them. */
  const MD = {};
  window.MAPDAY = { set(map){
    if(!MD.orig){
      MD.orig = D.sites.map(s => ({ s, own: s.v.filter(v => !v.hired), hired: s.v.filter(v => v.hired) }));
      MD.un = (D.unplaced || []).slice();
    }
    const byName = new Map(D.sites.map(s => [s.name, s]));
    D.sites.forEach(s => { const o = MD.orig.find(x => x.s === s); s.v = o.hired.slice(); });
    D.unplaced = [];
    const put = (v, home) => {
      const nm = map[v.plate]; let t = nm ? byName.get(nm) : null;
      if(!t || t.kind === 'archive') t = home;
      if(t) t.v.push(v); else D.unplaced.push(v);
    };
    MD.orig.forEach(o => o.own.forEach(v => put(v, o.s)));
    MD.un.forEach(v => put(v, null));
    D.sites.forEach(s => { s.n = flat(s.v).length; });
    placedSites = D.sites.filter(s2 => s2.lat != null && s2.n > 0);
    emptySites = [];
    cluster = placedSites.filter(inInset); far = placedSites.filter(s => !inInset(s));
    buildEmpty();
    apply();
  },
  filter(classes){ FILT.clear(); classes.forEach(c => FILT.add(c)); OWN = classes.length ? 'ours' : 'all'; apply(); } };
"""

def rep(s, a, b, count=1):
    n = s.count(a)
    if n != count: sys.exit('anchor found %d times (wanted %d): %s' % (n, count, a[:70]))
    return s.replace(a, b)

s = src
s = rep(s, '<title>FALA Fleet Registry</title>', '<title>FALA Fleet Registry (TEST: daily locations)</title>')
s = rep(s, '#pgRenew a.rlink:hover{text-decoration:underline}\n</style>', '#pgRenew a.rlink:hover{text-decoration:underline}\n' + CSS + '</style>')
s = rep(s, '  <h2>Where everything is</h2>', '  <div id="dayBar1"></div>\n  <div id="dayBoard" hidden></div>\n  <h2>Where everything is</h2>')
s = rep(s, "const cluster = placedSites.filter(inInset), far = placedSites.filter(s=>!inInset(s));", "let cluster = placedSites.filter(inInset), far = placedSites.filter(s=>!inInset(s));")
s = rep(s, "const emptySites = D.sites.filter(s=>s.lat!=null && !s.n && s.kind!=='archive');", "let emptySites = [];")
s = rep(s, "  let emptyG = '';\n  for(const s of emptySites){", "  let emptyG = '';\n  function buildEmpty(){ emptyG = '';\n  for(const s of emptySites){")
s = rep(s, "  }\n  /* The coastline, the inset and the empty pins never change", "  } }\n  buildEmpty();\n  /* The coastline, the inset and the empty pins never change")
s = rep(s, "  apply();\n\n  el('peopleBox').innerHTML", MAPDAY + "  apply();\n\n  el('peopleBox').innerHTML")
s = rep(s, "el('cntRenew').textContent = renewFlagged;", js + "\nel('cntRenew').textContent = renewFlagged;")
s = rep(s, "if(name==='map') requestAnimationFrame(drawLeads);", "if(name==='map'){ requestAnimationFrame(drawLeads); if(window.openDaily) openDaily(); }")

s = rep(s, "  g += `<image href=\"${D.art.truck}\" x=\"20\" y=\"${H-236}\" width=\"200\" class=\"art\"/>`;\n", "")
s = rep(s, "  g += `<image href=\"${D.art.equip}\" x=\"243\" y=\"${H-176}\" width=\"146\" class=\"art\"/>`;\n", "")
s = rep(s, "stroke-width=\"${(isUAE?lw:lw*0.55)/sx}\" stroke-linejoin=\"round\"/></g>`;", "stroke-width=\"${(isUAE?lw:lw*0.55)/sx}\" stroke-linejoin=\"round\"/>${isUAE&&window.GEO.emirates?`<path d=\"${window.GEO.emirates}\" fill=\"none\" stroke=\"var(--uae-line)\" stroke-width=\"${lw*0.4/sx}\" opacity=\".55\"/>`:''}</g>`;")
s = rep(s, "const TRK = ['3XL Truck','Six Wheel','Trailer'].filter(c=>CLS.includes(c));", "const TRK = ['3XL Truck','Six Wheel'].filter(c=>CLS.includes(c));")
s = rep(s, "  const MD = {};", "  FILT.add('3XL Truck'); FILT.add('Six Wheel'); OWN = 'ours';\n  const MD = {};")
s = rep(s, "pn.setAttribute('opacity', on.has(pn.dataset.site) ? '1' : '.22');", "pn.setAttribute('opacity', '1'); pn.style.display = on.has(pn.dataset.site) ? '' : 'none';")
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
for f in ['geo.js', 'icons.js', 'appdata.js', 'xlexport.js', 'xlsx.js', 'icon-32.png', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png', 'manifest.webmanifest']:
    shutil.copy(os.path.join(root, f), os.path.join(out, f))
shutil.copy(os.path.join(root, 'tools/daily/xlloc.js'), os.path.join(out, 'xlloc.js'))
em = open(os.path.join(root, 'tools/daily/emirates_d.txt')).read().strip()
open(os.path.join(out, 'geo.js'), 'a').write('\nwindow.GEO.emirates=' + __import__('json').dumps(em) + ';\n')
shutil.copytree(os.path.join(root, 'assets'), os.path.join(out, 'assets'), dirs_exist_ok=True)
print('built', out, len(s))
