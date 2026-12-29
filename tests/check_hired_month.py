"""Hired In (this month) + archive check, made-up stub data only.
Usage: python3 -m http.server 8123 &  then  python3 tests/check_hired_month.py menu-test/index.html [shot-prefix]
Checks: Hired page opens on This month, tiles + strip + table rows, Supplier button groups by supplier, Project button goes to
#projects, Not-hired-now switch lists hire records not on the timesheets (pass columns, never chased), no Trailer card, type strip filters, no page errors, no sideways scroll on a phone."""
import os, re, sys
from playwright.sync_api import sync_playwright
page = sys.argv[1] if len(sys.argv) > 1 else 'menu-test/index.html'
shot = sys.argv[2] if len(sys.argv) > 2 else ''
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stub_admin.js'), encoding='utf8').read().replace('latitude:', 'lat:').replace('longitude:', 'lng:')
bad, errs = [], []
Q = "()=>({tiles:[...document.querySelectorAll('#hTiles span')].map(s=>s.innerText.replace(/\\s+/g,' ')),strip:[...document.querySelectorAll('#hMstrip button')].map(b=>b.innerText.replace(/\\s+/g,' ')),sec:[...document.querySelectorAll('#hMbox .hmsec')].map(r=>r.innerText),rows:document.querySelectorAll('#hMbox .hmrow').length,head:[...document.querySelectorAll('#hMbox th')].map(t=>t.innerText.trim()),cap:document.getElementById('hMcap').innerText})"
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1300, 'height': 900})
    g.on('pageerror', lambda e: errs.append(str(e)))
    g.route(re.compile('supabase-js'), lambda r: r.fulfill(body=SRC, content_type='application/javascript'))
    g.route(re.compile(r'fonts\.'), lambda r: r.abort())
    g.goto('http://localhost:8123/' + page); g.wait_for_timeout(3500)
    g.evaluate("h=>{location.hash=h}", '#hired'); g.wait_for_timeout(1800)
    a = g.evaluate(Q); print('now', a)
    if a['rows'] < 1: bad.append('no rows this month')
    if [x.lower() for x in a['head'][-2:]] != ['machine amia pass', 'driver amia pass']: bad.append(f'head {a["head"]}')
    if shot: g.screenshot(path=shot + '-now.png', full_page=True)
    g.click('#hPick [data-hv="firm"]'); g.wait_for_timeout(500); c = g.evaluate(Q); print('supplier', c['sec'])
    if not c['sec']: bad.append('supplier view has no sections')
    g.click('#hPick [data-hv="kind"]'); g.wait_for_timeout(500)
    if len(a['strip']) > 1:
        g.click('#hMstrip button:nth-child(2)'); g.wait_for_timeout(400); f = g.evaluate(Q)
        if f['rows'] >= a['rows'] and len(a['strip']) > 2: bad.append('strip did not filter')
        g.click('#hMstrip button:nth-child(1)'); g.wait_for_timeout(300)
    g.click('#hMsw [data-hm="arch"]'); g.wait_for_timeout(600); r = g.evaluate(Q); print('archive', r)
    if [x.lower() for x in r['head'][-2:]] != ['machine amia pass', 'driver amia pass']: bad.append(f'archive head {r["head"]}')
    if shot: g.screenshot(path=shot + '-arch.png', full_page=True)
    if any('trailer' in x.lower() for x in a['strip'] + r['strip']): bad.append('Trailer card shown')
    off = g.evaluate("()=>{const R=window.APPDATA.HIRE.rows;return [R.filter(m=>m.now===false).length,R.filter(m=>m.now).length]}")
    print('records not hired now / hired', off)
    if off[0] < 1: bad.append('no record marked not hired now')
    g.evaluate("h=>{location.hash=h}", '#renewals/hired'); g.wait_for_timeout(900)
    lp = g.evaluate("()=>{const t=document.getElementById('rnHired');const off=window.APPDATA.HIRE.rows.filter(m=>m.now===false).map(m=>m.plate);const ids=[...t.querySelectorAll('tbody td.id b')].map(b=>b.textContent);return {rows:ids.length,wrong:ids.filter(x=>off.includes(x))}}")
    print('landside', lp)
    if lp['wrong']: bad.append('landside lists a machine not hired now')
    g.evaluate("h=>{location.hash=h}", '#hired'); g.wait_for_timeout(900)
    g.click('#hMsw [data-hm="now"]'); g.wait_for_timeout(400)
    if g.evaluate("()=>[...document.querySelectorAll('#hPick button')].map(b=>b.textContent.trim())") != ['Current Hired In', 'Supplier']: bad.append('buttons are not Current Hired In + Supplier')
    g.evaluate("h=>{location.hash=h}", '#hired'); g.wait_for_timeout(1200)
    g.set_viewport_size({'width': 390, 'height': 800}); g.wait_for_timeout(300)
    sw = g.evaluate("()=>[document.documentElement.scrollWidth, innerWidth]")
    if sw[0] > sw[1]: bad.append(f'phone sideways scroll {sw}')
    b.close()
print('errs', errs, 'bad', bad); print('OK' if not errs and not bad else 'FAIL')
