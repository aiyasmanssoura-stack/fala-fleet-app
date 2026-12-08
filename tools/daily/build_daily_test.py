"""Builds the TEST copy of the app with the Daily locations page: daily-test/index.html (+ the files it needs).
Run from the repo root:  python3 tools/daily/build_daily_test.py
Does not touch index.html or next/index.html."""
import os, re, shutil, sys
root = os.getcwd(); out = os.path.join(root, 'daily-test')
import subprocess
src = subprocess.check_output(['git','show','HEAD:index.html'], cwd=root).decode('utf-8') if os.environ.get('LIVE') == '1' else open(os.path.join(root, 'index.html'), encoding='utf-8').read()
LIVE = os.environ.get('LIVE') == '1'
js = open(os.path.join(root, 'tools/daily/daily.js'), encoding='utf-8').read().replace('__ENV__', 'live' if LIVE else 'test')
assert '</script' not in js

CSS = """
#dayBar1,#dayBar2{margin:0 0 10px}
#pgMap .mapzoom{position:absolute;top:10px;right:10px;display:flex;flex-direction:column;gap:4px;z-index:5}
#pgMap .mapzoom button{width:32px;height:32px;border:1px solid var(--ring);background:var(--surface);color:var(--ink);border-radius:8px;font:inherit;font-size:18px;font-weight:600;cursor:pointer;line-height:1}
#pgMap .mapzoom button:hover{border-color:var(--brand)}
#pgMap .uae{cursor:grab;touch-action:none}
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
#dayBoard .dl-box{background:var(--surface);border:1px solid var(--ring);border-top:5px solid var(--bc,var(--ring));border-radius:12px;padding:10px 11px;min-height:70px}
#dayBoard .dl-box.pool{margin-bottom:6px;border-style:dashed}
#dayBoard .dl-box.tk{background:var(--panel-2,#f6f7f9)}
#dayBoard .dl-box.over{outline:2px dashed var(--brand);background:rgba(37,58,137,.06)}
#dayBoard .dl-box .bt{display:flex;justify-content:space-between;align-items:flex-start;font-size:18px;font-weight:700;margin-bottom:8px;gap:8px}
#dayBoard .dl-box .bt small{display:block;width:fit-content;margin-top:5px;font-weight:600;font-size:13.5px;color:var(--ink);line-height:1.3;border-radius:6px;padding:2px 9px;background:color-mix(in srgb,var(--bc,#888) 18%,transparent)}
#dayBoard .dl-box .bt>div{line-height:1.25}
#dayBoard .dl-box .bt b{font-weight:700;font-size:15px;border-radius:12px;padding:1px 11px;color:#fff;flex:none}
#dayBoard .dl-mix{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12.5px;color:var(--ink2,#555);margin:0 0 8px}
#dayBoard .dl-mx{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
#dayBoard .dl-mx i{width:10px;height:10px;border-radius:3px;display:inline-block}
#dayBoard .dl-mx b{font-weight:700;color:var(--ink);background:none;padding:0;font-size:12.5px}
#dayBoard .dl-sum .dl-mx{margin:0 6px 0 2px}
#dayBoard .dl-box .bc{display:flex;flex-wrap:wrap;gap:4px}
#dayBoard .dl-card{font-size:11px;line-height:1.25;font-weight:600;padding:3px 7px;border:1px solid var(--ring);border-left:4px solid #888;border-radius:6px;background:var(--surface);cursor:grab;user-select:none}
#dayBoard .dl-card i{font-style:normal;font-weight:400;color:var(--muted);display:block;white-space:nowrap}
#dayBoard .dl-card.pick{outline:2px solid var(--brand)}
#dayBoard .dl-card.dirty{background:rgba(248,199,18,.18)}
#dayBoard .dl-r{display:flex;align-items:center;gap:6px;position:relative}
#dayBoard .dl-3{border:0;background:transparent;color:var(--ink2,#666);font-size:18px;line-height:1;cursor:pointer;padding:0 4px;border-radius:6px}
#dayBoard .dl-3:hover{background:var(--panel-2,#eef0f4)}
#dayBoard .dl-dots{position:relative}
#dayBoard .dl-menu{position:absolute;right:0;top:100%;z-index:20;background:var(--surface);border:1px solid var(--ring);border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.14);display:flex;flex-direction:column;min-width:170px;padding:4px}
#dayBoard .dl-menu button{font:inherit;font-size:12.5px;text-align:left;border:0;background:transparent;color:var(--ink);padding:7px 10px;border-radius:6px;cursor:pointer}
#dayBoard .dl-menu button:hover{background:var(--panel-2,#eef0f4)}
#dayBoard .dl-cols{display:inline-flex;gap:7px;align-items:center;padding:4px 10px}
#dayBoard .dl-note .dl-cols{padding:0 4px}
#dayBoard .dl-cols label{cursor:pointer;display:inline-flex}
#dayBoard .dl-cols input{position:absolute;opacity:0;width:0;height:0}
#dayBoard .dl-cols label i{width:20px;height:20px;border-radius:50%;display:inline-block}
#dayBoard .dl-cols input:checked+i{outline:2px solid var(--ink);outline-offset:2px}
#dayBoard .dl-cb{width:18px;height:18px;border-radius:50%;border:0;padding:0;cursor:pointer;flex:none}
#dayBoard .dl-menu .dl-cb:hover{filter:brightness(.9);background:inherit}
#dayBoard .dl-cb.on{outline:2px solid var(--ink);outline-offset:2px}
#dayBoard .bt[draggable=true]{cursor:grab}
#dayBoard .dl-ed{margin-left:6px;font-weight:400;opacity:.55;cursor:pointer}
#dayBoard .dl-card i.dl-nt{white-space:normal;font-size:10px;color:var(--ink);opacity:.8;margin-top:1px}
#dayBoard .dl-add{display:flex;gap:8px;align-items:center;margin:12px 4px 0;font-size:12.5px;flex-wrap:wrap}
"""

TAB = """
    <button role="tab" id="tabDaily" aria-selected="false" aria-controls="pgDaily">
      <svg viewBox="0 0 17 17" fill="none" stroke="currentColor" stroke-width="1.5"
        stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="13" height="12" rx="2"/><path d="M2 7h13M6 1.5v3M11 1.5v3M5.5 10h2M9.5 10h2"/></svg>
      Daily setup <span class="cnt">TEST</span></button>"""
SECTION = '<section id="pgDaily" role="tabpanel" hidden><h2>Daily setup</h2><div id="dayBar2"></div><div id="dayBoard"></div></section>\n\n'

ZOOM = r"""
  /* TEST: zoom in/out, drag to move, and the view starts on the places that hold what is shown */
  const ZM = { VB: { x: 0, y: 0, w: W, h: H } };
  const zsvg = document.getElementById('uae');
  function zset(){ zsvg.setAttribute('viewBox', ZM.VB.x + ' ' + ZM.VB.y + ' ' + ZM.VB.w + ' ' + ZM.VB.h); requestAnimationFrame(drawLeads); }
  function zfit(){
    const pins = Array.from(zsvg.querySelectorAll('.pin')).filter(pn => pn.style.display !== 'none');
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, ok = false;
    pins.forEach(pn => { try{ const bb = pn.getBBox(); if(bb.width || bb.height){ ok = true; x0 = Math.min(x0, bb.x); y0 = Math.min(y0, bb.y); x1 = Math.max(x1, bb.x + bb.width); y1 = Math.max(y1, bb.y + bb.height); } }catch(x){} });
    if(!ok){ ZM.VB = { x: 0, y: 0, w: W, h: H }; return zset(); }
    if(cluster.length){ x0 = Math.min(x0, INS.x); y0 = Math.min(y0, INS.y); x1 = Math.max(x1, INS.x + INS.w); y1 = Math.max(y1, INS.y + INS.h); }
    let w = (x1 - x0) * 1.18 + 40, h = (y1 - y0) * 1.18 + 40; const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    w = Math.min(w, W); h = Math.min(Math.max(h, w * 0.42), H);
    ZM.VB = { x: Math.max(0, Math.min(W - w, cx - w / 2)), y: Math.max(0, Math.min(H - h, cy - h / 2)), w, h }; zset();
  }
  function zoomBy(f, fx, fy){
    const V = ZM.VB, nw = Math.max(W / 12, Math.min(W, V.w * f)), nh = Math.min(H, nw * V.h / V.w);
    const px = fx == null ? V.x + V.w / 2 : fx, py = fy == null ? V.y + V.h / 2 : fy;
    const rx = (px - V.x) / V.w, ry = (py - V.y) / V.h;
    ZM.VB = { x: Math.max(0, Math.min(W - nw, px - rx * nw)), y: Math.max(0, Math.min(H - nh, py - ry * nh)), w: nw, h: nh }; zset();
  }
  (function(){
    const mb = zsvg.parentNode; const z = document.createElement('div'); z.className = 'mapzoom';
    z.innerHTML = '<button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="out" aria-label="Zoom out">&minus;</button><button type="button" data-z="fit" aria-label="Show the places with vehicles" style="font-size:12px">Fit</button>';
    z.onclick = ev => { const t = ev.target.closest('button'); if(!t) return; if(t.dataset.z === 'in') zoomBy(0.6); else if(t.dataset.z === 'out') zoomBy(1 / 0.6); else zfit(); };
    mb.appendChild(z);
    const pt = ev => { const r = zsvg.getBoundingClientRect(); return [ZM.VB.x + (ev.clientX - r.left) / r.width * ZM.VB.w, ZM.VB.y + (ev.clientY - r.top) / r.height * ZM.VB.h]; };
    zsvg.addEventListener('wheel', ev => { ev.preventDefault(); const p = pt(ev); zoomBy(ev.deltaY < 0 ? 0.8 : 1.25, p[0], p[1]); }, { passive: false });
    let drag = null;
    zsvg.addEventListener('pointerdown', ev => { drag = { cx: ev.clientX, cy: ev.clientY, vb: Object.assign({}, ZM.VB) }; zsvg.setPointerCapture(ev.pointerId); });
    zsvg.addEventListener('pointermove', ev => { if(!drag) return; const r = zsvg.getBoundingClientRect(), V = drag.vb;
      ZM.VB = { x: Math.max(0, Math.min(W - V.w, V.x - (ev.clientX - drag.cx) / r.width * V.w)), y: Math.max(0, Math.min(H - V.h, V.y - (ev.clientY - drag.cy) / r.height * V.h)), w: V.w, h: V.h }; zset(); });
    zsvg.addEventListener('pointerup', () => { drag = null; });
  })();
  const apply0 = apply; apply = function(){ apply0(); zfit(); };
  window.MAPFIT = zfit;
  zfit();
"""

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
      if(Object.prototype.hasOwnProperty.call(map, v.plate)){ const t0 = byName.get(map[v.plate]); if(t0 && t0.kind !== 'archive') t0.v.push(v); return; }
      let t = home;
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
if not LIVE: s = rep(s, '<title>FALA Fleet Registry</title>', '<title>FALA Fleet Registry (TEST: daily locations)</title>')
s = rep(s, '#pgRenew a.rlink:hover{text-decoration:underline}\n</style>', '#pgRenew a.rlink:hover{text-decoration:underline}\n' + CSS + '</style>')
s = rep(s, '  <h2>Where everything is</h2>', '  <div id="dayBar1"></div>\n  <div id="dayBoard" hidden></div>\n  <h2>Where everything is</h2>')
s = rep(s, "const cluster = placedSites.filter(inInset), far = placedSites.filter(s=>!inInset(s));", "let cluster = placedSites.filter(inInset), far = placedSites.filter(s=>!inInset(s));")
s = rep(s, "const emptySites = D.sites.filter(s=>s.lat!=null && !s.n && s.kind!=='archive');", "let emptySites = [];")
s = rep(s, "  let emptyG = '';\n  for(const s of emptySites){", "  let emptyG = '';\n  function buildEmpty(){ emptyG = '';\n  for(const s of emptySites){")
s = rep(s, "  }\n  /* The coastline, the inset and the empty pins never change", "  } }\n  buildEmpty();\n  /* The coastline, the inset and the empty pins never change")
s = rep(s, "  apply();\n\n  el('peopleBox').innerHTML", MAPDAY + ZOOM + "  apply();\n\n  el('peopleBox').innerHTML")
s = rep(s, "el('cntRenew').textContent = renewFlagged;", js + "\nel('cntRenew').textContent = renewFlagged;")
s = rep(s, "if(name==='map') requestAnimationFrame(drawLeads);", "if(name==='map'){ requestAnimationFrame(drawLeads); if(window.openDaily) openDaily(); if(window.MAPFIT) requestAnimationFrame(MAPFIT); }")

s = rep(s, "  g += `<image href=\"${D.art.truck}\" x=\"20\" y=\"${H-236}\" width=\"200\" class=\"art\"/>`;\n", "")
s = rep(s, "  g += `<image href=\"${D.art.equip}\" x=\"243\" y=\"${H-176}\" width=\"146\" class=\"art\"/>`;\n", "")
s = rep(s, "stroke-width=\"${(isUAE?lw:lw*0.55)/sx}\" stroke-linejoin=\"round\"/></g>`;", "stroke-width=\"${(isUAE?lw:lw*0.55)/sx}\" stroke-linejoin=\"round\"/>${isUAE&&window.GEO.emirates?`<path d=\"${window.GEO.emirates}\" fill=\"none\" stroke=\"var(--uae-line)\" stroke-width=\"${lw*0.4/sx}\" opacity=\".55\"/>`:''}</g>`;")
s = rep(s, "const TRK = ['3XL Truck','Six Wheel','Trailer'].filter(c=>CLS.includes(c));", "const TRK = ['3XL Truck','Six Wheel'].filter(c=>CLS.includes(c));")
s = rep(s, "  const MD = {};", "  FILT.add('3XL Truck'); FILT.add('Six Wheel'); OWN = 'ours';\n  const MD = {};")
s = rep(s, "pn.setAttribute('opacity', on.has(pn.dataset.site) ? '1' : '.22');", "pn.setAttribute('opacity', '1'); pn.style.display = on.has(pn.dataset.site) ? '' : 'none';")
if LIVE:
    import json
    em = open(os.path.join(root, 'tools/daily/emirates_d.txt')).read().strip()
    for d in ['.', 'next']:
        open(os.path.join(root, d, 'index.html'), 'w', encoding='utf-8').write(s)
        shutil.copy(os.path.join(root, 'tools/daily/xlloc.js'), os.path.join(root, d, 'xlloc.js'))
        g = subprocess.check_output(['git', 'show', 'HEAD:' + (d + '/' if d != '.' else '') + 'geo.js'], cwd=root).decode('utf-8')
        open(os.path.join(root, d, 'geo.js'), 'w', encoding='utf-8').write(g + '\nwindow.GEO.emirates=' + json.dumps(em) + ';\n')
    print('built LIVE', len(s)); sys.exit(0)
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
for f in ['geo.js', 'icons.js', 'appdata.js', 'xlexport.js', 'xlsx.js', 'icon-32.png', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png', 'manifest.webmanifest']:
    shutil.copy(os.path.join(root, f), os.path.join(out, f))
shutil.copy(os.path.join(root, 'tools/daily/xlloc.js'), os.path.join(out, 'xlloc.js'))
em = open(os.path.join(root, 'tools/daily/emirates_d.txt')).read().strip()
open(os.path.join(out, 'geo.js'), 'a').write('\nwindow.GEO.emirates=' + __import__('json').dumps(em) + ';\n')
shutil.copytree(os.path.join(root, 'assets'), os.path.join(out, 'assets'), dirs_exist_ok=True)
print('built', out, len(s))
