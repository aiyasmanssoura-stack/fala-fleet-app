#!/usr/bin/env python3
"""Builds next/index.html: the registry page, unchanged, fed from the database.
usage: build_next.py TEMPLATE FONTS_CSS ART_JSON [--test TESTDATA.json]
No fleet data is ever written into the output (--test is for local screenshots only)."""
import sys, json, re, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
tpl, fonts, art = sys.argv[1:4]
test = sys.argv[sys.argv.index('--test') + 1] if '--test' in sys.argv else None
T = open(tpl, encoding='utf-8').read()
i = T.index('<script>\nconst R = '); j = T.index('</script>', i)
head, js, tail = T[:i], T[i + len('<script>\n'):j], T[j + len('</script>'):]
head = head.replace('/*__FONTS__*/', open(fonts, encoding='utf-8').read())
# the data line now reads what the database gave us
k = js.index('const el = ')
js = ('const R = APPDATA.R, M = APPDATA.M, F = APPDATA.F, ICONS = ICONS_DATA, FINES = APPDATA.FINES,\n'
      '      PPL = APPDATA.PPL, HIRE = APPDATA.HIRE, LOGO = "assets/logo.png", VERSION = "live";\n\n') + js[k:]
# diesel panel on the vehicle card (new in the app; the old registry had none)
DIESEL = r"""
  window.mmPanel = function(rows){
    rows = rows || []; if(!rows.length) return '';
    const nf = new Intl.NumberFormat('en-GB'), e = (x)=>String(x==null?'':x).replace(/[&<>"]/g,(c)=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
    const mon = (d)=>new Date(d+'T00:00:00').toLocaleDateString('en-GB',{month:'long',year:'numeric'});
    const day = (d)=>d?new Date(d+'T00:00:00').toLocaleDateString('en-GB',{day:'numeric',month:'short'}):'<span class="dash">\u2014</span>';
    const num = (n,u)=>n==null?'<span class="dash">\u2014</span>':nf.format(Math.round(n*10)/10)+(u?'<span class="sm"> '+u+'</span>':'');
    const totL = rows.reduce((a,r)=>a+(r.l||0),0), totH = rows.reduce((a,r)=>a+(r.h||0),0);
    return `<div class="panel">
      <div class="ph"><h3>Diesel and hours</h3>
        <span class="pill p-ok">${rows.length} month${rows.length>1?'s':''} on record</span>
        <span class="note">${nf.format(Math.round(totL))} L${totH?' \u00b7 '+nf.format(Math.round(totH))+' h':''} in total \u00b7 from the monthly reports</span></div>
      <div class="scroll"><table>
        <thead><tr><th>Month</th><th>Project</th><th class="n">Litres</th><th class="n">Fuel days</th><th class="n">Last fuel</th><th class="n">Hours</th><th class="n">Working days</th><th class="n">Trips</th><th class="n">L / hour</th></tr></thead>
        <tbody>${rows.map((r)=>`<tr>
          <td class="id"><b>${e(mon(r.f))}</b></td>
          <td class="sm">${r.p?e(r.p):'<span class="dash">\u2014</span>'}</td>
          <td class="n">${num(r.l,'L')}</td><td class="n">${num(r.fd)}</td><td class="n">${day(r.last)}</td>
          <td class="n">${num(r.h,'h')}</td><td class="n">${num(r.wd)}</td><td class="n">${num(r.tr)}</td>
          <td class="n">${r.h&&r.l?(r.l/r.h).toFixed(1):'<span class="dash">\u2014</span>'}</td></tr>`).join('')}
        </tbody></table></div></div>`;
  };
  function dieselPanel(v){
    if(v.mm && v.mm.length) return window.mmPanel(v.mm);
    const rows = v.diesel || [];
    if(!rows.length) return '';
    const mon = (d)=>new Date(d+'T00:00:00').toLocaleDateString('en-GB',{month:'long',year:'numeric'});
    const lit = (n)=>n===null||n===undefined?'<span class="dash">—</span>':NUM.format(Math.round(n))+'<span class="sm"> L</span>';
    const total = rows.reduce((a,r)=>a+(r.l||0),0);
    return `<div class="panel">
      <div class="ph"><h3>Diesel</h3>
        <span class="pill p-ok">${new Set(rows.map(r=>r.f)).size} month${new Set(rows.map(r=>r.f)).size>1?'s':''} on record</span>
        <span class="note">${NUM.format(Math.round(total))} L in total</span></div>
      <div class="scroll"><table>
        <thead><tr><th>Month</th><th>Project</th><th class="n">Litres</th><th class="n">Hours</th><th class="n">L / hour</th></tr></thead>
        <tbody>${rows.map(r=>`<tr>
          <td class="id"><b>${esc(mon(r.f))}</b></td>
          <td class="sm">${r.p?esc(r.p):'<span class="dash">—</span>'}</td>
          <td class="n">${lit(r.l)}</td>
          <td class="n">${r.h?NUM.format(r.h)+'<span class="sm"> h</span>':'<span class="dash">—</span>'}</td>
          <td class="n">${r.h&&r.l?(r.l/r.h).toFixed(1):'<span class="dash">—</span>'}</td></tr>`).join('')}
        </tbody></table></div></div>`;
  }

"""
a = "  function templates(v){"
assert a in js and "${servicePanel(v)}\n    ${accidentPanel(v)}" in js
EDITJS = open(os.path.join(here, "editdriver.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "editsite.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "editpaper.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "editmachine.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "editpperson.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "hiredback.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "hiredpass.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "editperson.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "edittrailer.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "addvehicle.js"), encoding="utf-8").read()
EDITJS += open(os.path.join(here, "edithist.js"), encoding="utf-8").read() + open(os.path.join(here, "back.js"), encoding="utf-8").read()
o_ix = "      pill:'Hired in' }))),\n  ];"
assert js.count(o_ix) == 1
js = js.replace(o_ix, "      pill:'Hired in' }))),\n    ...((window.APPOLDNUMS || []).map(o => ({ kind:o.kind, id:o.cur, name:o.cur, cls:o.cls, meta:'Old number ' + o.old + ', changed on ' + o.when + ' \\u00b7 now ' + o.cur, hay:norm(o.old), pill:'Old number' }))),\n  ];", 1)
o_mc = "      ${svc}\n      ${m.note&&!m.jack"
assert js.count(o_mc) == 1
js = js.replace(o_mc, "      ${window.mmPanel ? window.mmPanel(m.mm) : ''}\n" + o_mc, 1)
o_pp = '      <div class="panel">\n        <div class="ph"><h3>Papers</h3><span class="wtag">the supplier\'s responsibility</span></div>'
assert js.count(o_pp) == 1
js = js.replace(o_pp, "      ${window.mdPanelHired ? window.mdPanelHired(m) : ''}\n" + o_pp, 1)
o_fn = "  function machineCard(plate){"
assert js.count(o_fn) == 1
js = js.replace(o_fn, "  window.__machineCard = (p) => machineCard(p);\n" + o_fn, 1)
js = js.replace(a, DIESEL + EDITJS + a, 1).replace("${servicePanel(v)}\n    ${accidentPanel(v)}", "${servicePanel(v)}\n    ${dieselPanel(v)}\n    ${accidentPanel(v)}", 1)
o1 = '<span class="note">newest first &middot; the one on it today is at the top</span></div>'
assert o1 in js
js = js.replace(o1, '<span class="note">newest first &middot; the one on it today is at the top</span>${changeBtn(v)}</div>', 1)
o2 = '<span class="wtag">none on record</span></div>\n      <p class="sm" style="margin:0">No driver on the BOARD'
assert o2 in js
js = js.replace(o2, '<span class="wtag">none on record</span>${changeBtn(v)}</div>\n      <p class="sm" style="margin:0">No driver on the BOARD', 1)
o3 = "${driverLogPanel(v)}"
assert js.count(o3) == 1
js = js.replace(o3, o3 + "\n    ${sitesPanel(v)}", 1)
o4 = '<div class="d">${fmt.format(parse(d.v))}</div><div class="left">${word}</div></div>`;'
assert o4 in js
js = js.replace(o4, '<div class="d">${fmt.format(parse(d.v))}</div><div class="left">${word}</div>${renewBtn(d)}</div>`;', 1)
o5 = '<div class="d">${esc(LBL[s][0])}</div><div class="left sm">${LBL[s][1]}</div></div>`;'
assert o5 in js
js = js.replace(o5, '<div class="d">${esc(LBL[s][0])}</div><div class="left sm">${LBL[s][1]}</div>${renewBtn(d)}</div>`;', 1)
o6 = "  function renderCard(plate){\n    const v = V[plate];"
assert o6 in js
js = js.replace(o6, "  function renderCard(plate){\n    window.__curPlate = plate;\n    const v = V[plate];", 1)
o7 = '<th class="n">Time on it</th><th>Note</th></tr></thead>'
assert js.count(o7) == 1
js = js.replace(o7, '<th class="n">Time on it</th><th>Note</th>${histTh()}</tr></thead>', 1)
o8 = '<td class="sm">${r.note?esc(r.note):\'\'}</td></tr>`).join(\'\')}\n        </tbody></table></div>\n    </div>`;\n  }\n\n\n  window.mmPanel'
o8 = "<td class=\"sm\">${r.note?esc(r.note):''}</td></tr>`).join('')}\n        </tbody></table></div>\n    </div>`;\n  }\n\n\n  window.mmPanel"
assert js.count(o8) == 1, js.count(o8)
js = js.replace(o8, o8.replace("</td></tr>`", "</td>${histTd('driver', r, v.plate)}</tr>`"), 1)
o9 = "    ${tagRows.length?`<div class=\"panel\">"
assert js.count(o9) == 1
js = js.replace(o9, "    ${paperHistPanel(v)}\n" + o9, 1)
HOME = open(os.path.join(here, "home.js"), encoding="utf-8").read()
HOME += "\n" + open(os.path.join(here, "places.js"), encoding="utf-8").read() + "\n"
o10 = "/* ============================= tabs ============================= */\nel('cntRenew')"
assert js.count(o10) == 1
js = js.replace(o10, "/* ============================= tabs ============================= */\n" + HOME + "el('cntRenew')", 1)
o11 = "lists:['tabLists','pgLists']};"
assert js.count(o11) == 1
js = js.replace(o11, "lists:['tabLists','pgLists'], home:['tabHome','pgHome'], settings:['tabSettings','pgSettings']};", 1)
o12 = "  if(h === 'lists' || h.startsWith('lists/'))"
assert js.count(o12) == 1
js = js.replace(o12, "  if(h === 'settings' || h === 'places' || h.startsWith('settings/')){ show('settings', false); renderSettings(); return; }\n  if((h === '' || h === 'home') && window.MYROLE === 'admin'){ show('home', false); renderHome(); return; }\n" + o12, 1)
o13 = '<nav class="rail" role="tablist" aria-label="Sections">'
assert head.count(o13) == 1
head = head.replace(o13, o13 + '\n    <button role="tab" id="tabHome" aria-selected="false" aria-controls="pgHome" style="display:none">\n      <svg viewBox="0 0 17 17" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 8 8.5 3 14.5 8M4 7v7h9V7"/></svg>\n      Home <span class="cnt hot" id="cntHome"></span></button>', 1)
o13b = '</nav>\n\n  <main class="pages">'
assert head.count(o13b) == 1
head = head.replace(o13b, '<button role="tab" id="tabSettings" aria-selected="false" aria-controls="pgSettings" style="display:none">\n      <svg viewBox="0 0 17 17" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="8.5" cy="8.5" r="2.5"/><path d="M8.5 1.5v2M8.5 13.5v2M1.5 8.5h2M13.5 8.5h2M3.5 3.5l1.4 1.4M12.1 12.1l1.4 1.4M3.5 13.5l1.4-1.4M12.1 4.9l1.4-1.4"/></svg>\n      Settings</button>\n    ' + o13b, 1)
o14 = '<section id="pgFleet" role="tabpanel">'
assert head.count(o14) == 1
head = head.replace(o14, '<section id="pgHome" role="tabpanel" hidden><div id="homeBody"></div></section>\n<section id="pgSettings" role="tabpanel" hidden><div id="settingsBody"></div></section>\n\n' + o14, 1)
o15 = "    el('fCard').innerHTML = `\n    <div class=\"crumb\"><a data-f=\"home\">Fleet</a><span>&rsaquo;</span>\n      <a data-f=\"list\" data-cls=\"${esc(v.cls)}\">"
assert js.count(o15) == 1
js = js.replace(o15, "    el('fCard').innerHTML = `\n    <p style=\"margin:0 0 10px\"><a class=\"btn\" data-f=\"list\" data-back=\"1\" data-cls=\"${esc(v.cls)}\">&larr; Back to ${esc(v.cls)}</a></p>\n    <div class=\"crumb\"><a data-f=\"home\">Fleet</a><span>&rsaquo;</span>\n      <a data-f=\"list\" data-cls=\"${esc(v.cls)}\">", 1)
CARDJS = open(os.path.join(here, "cardlayout.js"), encoding="utf-8").read()
o16 = "  function renderCard(plate){\n    window.__curPlate = plate;"
assert js.count(o16) == 1
js = js.replace(o16, CARDJS + "  function renderCardOld(plate){\n    window.__curPlate = plate;", 1)
CARDCSS = open(os.path.join(here, "cardlayout.css"), encoding="utf-8").read()
k = head.rfind("</style>")
head = head[:k] + CARDCSS + head[k:]
# dark mode: --navy turns almost black, so text that used it vanished (Lists numbers etc.). --brand is the same navy in light mode and light blue in dark.
for o in ["#pgLists .lcard .big{font-size:27px;font-weight:700;color:var(--navy)", ".rail .hub{color:var(--navy)", "letter-spacing:-.03em;font-variant-numeric:tabular-nums;color:var(--navy)}"]:
    assert head.count(o) == 1, o
    head = head.replace(o, o.replace("color:var(--navy)", "color:var(--brand)"), 1)
o = "h2{font-size:17px;font-weight:600;margin:34px 0 8px;color:var(--navy)"
assert head.count(o) == 1
head = head.replace(o, o.replace("color:var(--navy)", "color:var(--brand)"), 1)
o17 = "<title>FALA Fleet Registry</title>"
assert head.count(o17) == 1
head = head.replace(o17, o17 + '\n<link rel="icon" type="image/png" sizes="32x32" href="icon-32.png">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="#16315c">', 1)
# Sign out button next to Dark mode (5 Nov)
o_t = '<button class="btn ghost" id="themeBtn" type="button">Dark mode</button>'
assert head.count(o_t) == 1
head = head.replace(o_t, o_t + '\n      <button class="btn ghost" id="signOutBtn" type="button">Sign out</button>', 1)
SIGNOUT = "document.getElementById('signOutBtn').addEventListener('click', async () => { try { await sb.auth.signOut(); } catch (e) {} location.reload(); });\n"
# log notes are the owner's own; they are not shown on the vehicle cards (4 Nov)
a = "${v.log && v.log.length ? `<div class=\"panel\">"
assert a in js
js = js.replace(a, "${false ? `<div class=\"panel\">", 1)
o_q1 = "      return `<div class=\"qrow${i===qAt?' on':''}\" data-i=\"${i}\" role=\"option\""
assert js.count(o_q1) == 1
js = js.replace(o_q1, "      return `<div class=\"qrow${i===qAt?' on':''}\" data-i=\"${i}\" data-hash=\"${(e.kind==='v'?'#v/':e.kind==='h'?'#h/':'#p/') + encodeURIComponent(e.id)}\" role=\"option\"", 1)
o_q2 = "    if(row) { e.preventDefault(); qOpen(qHits[+row.dataset.i]); }"
assert js.count(o_q2) == 1
js = js.replace(o_q2, "    if(row) { e.preventDefault(); if(e.button !== 0 || e.ctrlKey || e.metaKey) return; qOpen(qHits[+row.dataset.i]); }", 1)
js += open(os.path.join(here, "newtab.js"), encoding="utf-8").read()
o_r1 = '''  <h2>Renewal runs</h2>
  <p class="cap">Dates where three or more fall due together, over the next twelve months.</p>
  <div class="scroll"><table>
    <thead><tr><th>Date</th><th>In</th><th>Items</th><th>What</th><th>Which</th></tr></thead>
    <tbody id="runsBody"></tbody></table></div>

'''
assert head.count(o_r1) == 1
head = head.replace(o_r1, "", 1)
o_r2 = "  el('runsBody').innerHTML = D.runs.map(r=>{"
assert js.count(o_r2) == 1
i0 = js.index(o_r2); i1 = js.index("}).join('');", i0) + len("}).join('');")
js = js[:i0] + js[i1:]
o_r3 = "        <td class=\"id\">${esc(i.s)}${i.who?`<div class=\"sm\">${esc(i.who)}</div>`:''}</td>"
assert js.count(o_r3) == 1
js = js.replace(o_r3, "        <td class=\"id\"><a class=\"rlink\" data-f=\"${i.k==='v'?'card':'person'}\" ${i.k==='v'?'data-plate':'data-name'}=\"${esc(i.s)}\">${esc(i.s)}</a>${i.who?`<div class=\"sm\">${i.wk?`<a class=\"rlink\" data-f=\"person\" data-name=\"${esc(i.who)}\">${esc(i.who)}</a>`:esc(i.who)}</div>`:''}</td>", 1)
head = head[:head.rfind("</style>")] + "#pgRenew a.rlink{color:inherit;text-decoration:none;cursor:pointer}#pgRenew a.rlink:hover{text-decoration:underline}\n" + head[head.rfind("</style>"):]
js += "\ndocument.addEventListener('click', e => { const a = e.target.closest && e.target.closest('#pgRenew a.rlink'); if(!a || e.ctrlKey || e.metaKey || e.button !== 0) return; e.preventDefault(); location.hash = a.dataset.plate ? '#v/' + encodeURIComponent(a.dataset.plate) : '#p/' + encodeURIComponent(a.dataset.name); scrollTo({top:0}); });\n"
o_p1 = '<div class="d">${esc(v)}</div><div class="left sm">noted</div></div>`);'
assert js.count(o_p1) == 1
js = js.replace(o_p1, '<div class="d">${esc(v)}</div><div class="left sm">noted</div>${window.prenewBtn ? window.prenewBtn(p, k) : ""}</div>`);', 1)
o_p2 = '<div class="d">${fmt.format(parse(v))}</div><div class="left">${word}</div></div>`);'
assert js.count(o_p2) == 1
js = js.replace(o_p2, '<div class="d">${fmt.format(parse(v))}</div><div class="left">${word}</div>${window.prenewBtn ? window.prenewBtn(p, k) : ""}</div>`);', 1)
o_hb = "      the rest.</p></div>` : '';\n  }"
assert js.count(o_hb) == 1
js = js.replace(o_hb, "      the rest.</p></div>` : '';\n    if(window.hiredBack) window.hiredBack(HR);\n  }", 1)
o_pe = "          ${p.Site?`<span class=\"pill p-gap\">${esc(p.Site)}</span>`:''}\n"
assert js.count(o_pe) == 1
js = js.replace(o_pe, o_pe + "          ${window.pedBtn ? window.pedBtn(name) : ''}\n", 1)
# 17 Nov 2026: History of changes on the driver card (Admin only; built in home.js as window.chgHistory)
o_ph = "    <div class=\"linkrow\"><a class=\"btn\" data-f=\"home\">Fleet home</a></div>`;\n  }\n\n  /* ================= SEARCH"
assert js.count(o_ph) == 1
js = js.replace(o_ph, "    ${window.chgHistory && p._id ? window.chgHistory({person: p._id}) : ''}\n" + o_ph, 1)
o_na = "        ${na.map(esc).join(' \u00b7 ')}.</p>`:''}"
assert js.count(o_na) == 1
js = js.replace(o_na, o_na + "\n      ${window.paddBtns ? window.paddBtns(name, na) : ''}", 1)
o_ua = '<h2>The team by what they run</h2>'
assert head.count(o_ua) == 1
head = head.replace(o_ua, '<div id="uAdd"></div>' + o_ua, 1)
o_va = '<h2>The fleet by category</h2>'
assert head.count(o_va) == 1
head = head.replace(o_va, '<div id="vAdd"></div>' + o_va, 1)
assert '</script' not in js
# GPS list: Status column for editors/admins only (guests never see it)
g_old = "      cols:['Plate','Type','Driver','Site'],\n      secs:()=>[\n        ...groups(OURS.filter(v=>v.gps==='Active'),'GPS active'),"
assert g_old in js
js = js.replace(g_old, "      get cols(){ return ['Plate','Type','Driver','Site'].concat(['admin','editor'].includes(window.MYROLE||'') ? ['Status'] : []); },\n      secs:()=>[\n        ...groups(OURS.filter(v=>v.gps==='Active'),'GPS active'),", 1)
g_old2 = "...groups(OURS.filter(v=>v.gps==='UD Active'),'UD GPS (factory-fitted)')],\n      row:v=>[plate(v),esc(v.type),txt(v.driver),txt(v.site)] },"
assert g_old2 in js
js = js.replace(g_old2, "...groups(OURS.filter(v=>v.gps==='UD Active'),'UD GPS (factory-fitted)')],\n      row:v=>{ const r=[plate(v),esc(v.type),txt(v.driver),txt(v.site)]; if(['admin','editor'].includes(window.MYROLE||'')){ const g=(window.APPGPS||{})[v._id]; r.push(g ? '<span class=\"pill '+(g.status==='online'?'p-ok':'p-gap')+'\">'+(g.status==='online'?'Online':'Offline')+' &middot; '+(g.parking?'parked':(g.speed_kmh>0?'moving':'stopped'))+'</span>' : '<span class=\"dash\">&mdash;</span>'); } return r; } },", 1)

boot = open(os.path.join(here, 'boot.js'), encoding='utf-8').read()
gate = open(os.path.join(here, 'gate.html'), encoding='utf-8').read()
os.makedirs(os.path.join(root, 'next'), exist_ok=True)
open(os.path.join(root, 'next', 'icons.js'), 'w').write('window.ICONS_DATA=' + open(art).read().strip() + ';')
out = head + gate + '\n<script type="text/plain" id="pagejs">\n' + js + '\n</script>\n'
out += '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.min.js"></script>\n'
os.system(f'cp {here}/geo.js {root}/next/geo.js')
os.system(f'cp {here}/icons/*.png {root}/next/')
open(os.path.join(root, 'next', 'manifest.webmanifest'), 'w').write(json.dumps({'name': 'FALA Fleet Registry', 'short_name': 'Fala Fleet', 'start_url': './', 'display': 'standalone', 'background_color': '#16315c', 'theme_color': '#16315c', 'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}))
os.system(f'cp {here}/xlsx.js {root}/next/xlsx.js')
os.system(f'cp {here}/xlexport.js {root}/next/xlexport.js')
out += ('<script src="testdata.js"></script>\n' if test else '') + '<script src="geo.js"></script>\n' + '<script src="icons.js"></script>\n<script src="appdata.js"></script>\n<script>\n' + boot + '\n' + SIGNOUT + '</script>\n' + tail
open(os.path.join(root, 'next', 'index.html'), 'w', encoding='utf-8').write(out)
open(os.path.join(root, 'next', 'appdata.js'), 'w').write(open(os.path.join(here, 'appdata.js')).read())
os.makedirs(os.path.join(root, 'next', 'assets'), exist_ok=True)
os.system(f'cp {root}/assets/logo.png {root}/next/assets/logo.png')
if test:
    open(os.path.join(root, 'next', 'testdata.js'), 'w').write('window.TESTDATA=' + open(test).read() + ';')
print('next/index.html', len(out) // 1024, 'KB')
# --live: also publish the same files at the main address (go-live 5 Nov)
if '--live' in sys.argv:
    os.system(f'cp -r {root}/next/. {root}/')
    print('also copied to main address')
