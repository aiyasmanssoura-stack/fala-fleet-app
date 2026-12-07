"""Builds the TEST copy of the app with the Daily locations page: daily-test/index.html (+ the files it needs).
Run from the repo root:  python3 tools/daily/build_daily_test.py
Does not touch index.html or next/index.html."""
import os, re, shutil, sys
root = os.getcwd(); out = os.path.join(root, 'daily-test')
src = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
js = open(os.path.join(root, 'tools/daily/daily.js'), encoding='utf-8').read()
assert '</script' not in js

CSS = """
#pgMap .dl-split{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:16px;align-items:start}
#pgMap .dl-right{position:sticky;top:8px;max-height:calc(100vh - 16px);overflow:auto;padding-right:2px}
#pgMap .dl-right h2{margin-top:0}
#pgMap .dl-right .mapwrap{display:flex;flex-direction:column;gap:10px}
#pgMap .dl-right .mapwrap .mapbox{order:-1}
#pgMap .dl-right .leads{display:none}
#pgMap .dl-right .rings{grid-template-columns:repeat(2,minmax(0,1fr))}
#pgMap .dl-calcol{float:left;width:224px;margin:0 14px 8px 0}
@media(max-width:1100px){#pgMap .dl-split{grid-template-columns:1fr}#pgMap .dl-right{position:static;max-height:none;overflow:visible}}
#pgMap .dl-cal2{background:var(--surface);border:1px solid var(--ring);border-radius:12px;padding:10px}
#pgMap .dl-cal2 .dh{display:flex;justify-content:space-between;align-items:center;font-size:13px;margin-bottom:6px}
#pgMap .dl-cal2 .dn{font:inherit;font-size:16px;border:0;background:transparent;color:var(--ink);cursor:pointer;padding:0 6px;border-radius:6px}
#pgMap .dl-cal2 .dn:hover{background:var(--panel-2,#eef0f4)}
#pgMap .dl-cal2 .dg{display:grid;grid-template-columns:repeat(7,1fr);gap:2px;text-align:center}
#pgMap .dl-cal2 .dg em{font-style:normal;font-size:10.5px;color:var(--muted);padding:2px 0}
#pgMap .dl-cal2 .dc{position:relative;font:inherit;font-size:11.5px;border:0;background:transparent;color:var(--ink);border-radius:7px;padding:5px 0;cursor:pointer}
#pgMap .dl-cal2 .dc:hover:not([disabled]){background:var(--panel-2,#eef0f4)}
#pgMap .dl-cal2 .dc.fut{color:var(--muted);opacity:.45;cursor:default}
#pgMap .dl-cal2 .dc.today{background:#F8C712;color:#253A89;font-weight:700}
#pgMap .dl-cal2 .dc.pick{outline:2px solid var(--brand);outline-offset:-2px}
#pgMap .dl-cal2 .dc i{position:absolute;left:50%;bottom:1px;width:5px;height:5px;margin-left:-2.5px;border-radius:50%}
#pgMap .dl-cal2 .dc i.sv{background:#1D9E75}#pgMap .dl-cal2 .dc i.dr{background:#EF9F27}
#dayBoard{margin-top:6px}
#dayBoard .dl-test{background:#fff3cd;color:#664d03;border:1px solid #f1d98b;border-radius:10px;padding:9px 14px;font-size:13px;margin:12px 0;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
#dayBoard .dl-bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:0 0 10px}
#dayBoard .dl-sp{flex:1}
#dayBoard .dl-b,#dayBoard .dl-p,#pgMap .dl-b{font:inherit;font-size:12.5px;font-weight:600;border:1px solid var(--ring);background:var(--surface);color:var(--ink);border-radius:8px;padding:5px 12px;cursor:pointer}
#dayBoard .dl-b:hover,#dayBoard .dl-p:hover,#pgMap .dl-b:hover{border-color:var(--brand)}
#dayBoard .dl-b[disabled],#dayBoard .dl-p[disabled]{opacity:.45;cursor:default}
#dayBoard .dl-p.on{background:var(--brand);color:#fff;border-color:var(--brand)}
#dayBoard .dl-add input,#dayBoard .dl-add select,#dayBoard .dl-note input{font:inherit;font-size:12.5px;border:1px solid var(--ring);background:var(--surface);color:var(--ink);border-radius:8px;padding:5px 9px}
#dayBoard .dl-tag{font-size:12px;font-weight:600;padding:3px 10px;border-radius:99px;background:var(--panel-2,#eef0f4);color:var(--ink2)}
#dayBoard .dl-tag.ok{background:#e6f4ec;color:#1d6b3f}#dayBoard .dl-tag.warn{background:#fff3cd;color:#664d03}
#pgMap .dl-sm,#dayBoard .dl-sm{font-size:11px;color:var(--muted);font-weight:400}
#dayBoard .dl-msg{border-radius:10px;padding:9px 14px;font-size:13px;margin:0 0 10px}
#dayBoard .dl-msg.ok{background:#e6f4ec;color:#1d6b3f;border:1px solid #b9dfc8}
#dayBoard .dl-msg.bad{background:#fdecea;color:#8a1c14;border:1px solid #f3c1bc}
#dayBoard .dl-note{display:flex;gap:10px;align-items:center;flex-wrap:wrap;background:#fff3cd;color:#664d03;border-radius:10px;padding:9px 14px;font-size:13px;margin:0 0 10px}
#dayBoard .dl-note input{flex:1;min-width:220px}
#dayBoard .dl-hd{font-size:12px;color:var(--muted);margin:14px 0 6px}
#dayBoard .dl-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px}
#dayBoard .dl-box{background:var(--surface);border:1px solid var(--ring);border-radius:12px;padding:8px;min-height:64px}
#dayBoard .dl-box.pool{margin-bottom:6px;border-style:dashed}
#dayBoard .dl-box.tk{background:var(--panel-2,#f6f7f9)}
#dayBoard .dl-box.over{outline:2px dashed var(--brand);background:rgba(37,58,137,.06)}
#dayBoard .dl-box .bt{display:flex;justify-content:space-between;align-items:center;font-size:13px;font-weight:600;margin-bottom:6px;gap:6px}
#dayBoard .dl-box .bt b{font-weight:600;font-size:12px;border-radius:10px;padding:1px 8px;color:#fff;flex:none}
#dayBoard .dl-box .bt small{display:block;font-weight:400;font-size:11px;color:var(--muted);line-height:1.3}
#dayBoard .dl-box .bt>div{line-height:1.25}
#dayBoard .dl-box .bc{display:flex;flex-wrap:wrap;gap:4px}
#dayBoard .dl-card{font-size:11px;line-height:1.25;font-weight:600;padding:3px 7px;border:1px solid var(--ring);border-left:4px solid #888;border-radius:6px;background:var(--surface);cursor:grab;user-select:none}
#dayBoard .dl-card i{font-style:normal;font-weight:400;color:var(--muted);display:block;white-space:nowrap}
#dayBoard .dl-card.pick{outline:2px solid var(--brand)}
#dayBoard .dl-card.dirty{background:rgba(248,199,18,.18)}
#dayBoard .dl-add{display:flex;gap:8px;align-items:center;margin:12px 0 0;font-size:12.5px}
"""

MAPWRAP_OLD = """  <h2>Where everything is</h2>
  <p class="cap">Each ring is one location: the mix of machines standing there and how many.
  Hired machines carry a grey ring.</p>

  <div class="filters" id="filters" role="group" aria-label="Show only these kinds"></div>

  <div class="mapwrap">
    <div class="rings" id="rings"></div>
    <div class="mapbox"><svg class="uae" id="uae"></svg></div>
    <svg class="leads" id="leads"></svg>
  </div>
"""
MAPWRAP_NEW = '  <div class="dl-split"><div class="dl-left"><div id="dayCal" class="dl-calcol"></div><div id="dayBoard"></div></div>\n  <div class="dl-right">\n' + MAPWRAP_OLD + '  </div></div>\n'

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
    emptySites = D.sites.filter(s => s.lat != null && !s.n && s.kind !== 'archive');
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
s = rep(s, MAPWRAP_OLD, MAPWRAP_NEW)
s = rep(s, "const cluster = placedSites.filter(inInset), far = placedSites.filter(s=>!inInset(s));", "let cluster = placedSites.filter(inInset), far = placedSites.filter(s=>!inInset(s));")
s = rep(s, "const emptySites = D.sites.filter(s=>s.lat!=null && !s.n && s.kind!=='archive');", "let emptySites = D.sites.filter(s=>s.lat!=null && !s.n && s.kind!=='archive');")
s = rep(s, "  let emptyG = '';\n  for(const s of emptySites){", "  let emptyG = '';\n  function buildEmpty(){ emptyG = '';\n  for(const s of emptySites){")
s = rep(s, "  }\n  /* The coastline, the inset and the empty pins never change", "  } }\n  buildEmpty();\n  /* The coastline, the inset and the empty pins never change")
s = rep(s, "  apply();\n\n  el('peopleBox').innerHTML", MAPDAY + "  apply();\n\n  el('peopleBox').innerHTML")
s = rep(s, "el('cntRenew').textContent = renewFlagged;", js + "\nel('cntRenew').textContent = renewFlagged;")
s = rep(s, "if(name==='map') requestAnimationFrame(drawLeads);", "if(name==='map'){ requestAnimationFrame(drawLeads); if(window.openDaily) openDaily(); }")

os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
for f in ['geo.js', 'icons.js', 'appdata.js', 'xlexport.js', 'xlsx.js', 'icon-32.png', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png', 'manifest.webmanifest']:
    shutil.copy(os.path.join(root, f), os.path.join(out, f))
shutil.copy(os.path.join(root, 'tools/daily/xlloc.js'), os.path.join(out, 'xlloc.js'))
shutil.copytree(os.path.join(root, 'assets'), os.path.join(out, 'assets'), dirs_exist_ok=True)
print('built', out, len(s))
