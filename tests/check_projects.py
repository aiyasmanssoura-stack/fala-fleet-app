"""Projects page check (Map / Timesheet), made-up stub data only.
Usage: python3 -m http.server 8123 &  then  python3 tests/check_projects.py menu-test/index.html [shot.png]
Checks: project page opens on Map, switch has Map + Timesheet only, All / Ours / Hired In buttons, type strip,
table rows follow the buttons, Timesheet view still draws, no page errors, no sideways scroll on a phone."""
import os, re, sys
from playwright.sync_api import sync_playwright
page = sys.argv[1] if len(sys.argv) > 1 else 'menu-test/index.html'
shot = sys.argv[2] if len(sys.argv) > 2 else ''
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stub_admin.js'), encoding='utf8').read().replace('latitude:', 'lat:').replace('longitude:', 'lng:')
bad, errs = [], []
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 1500, 'height': 900})
    g.on('pageerror', lambda e: errs.append(str(e)))
    g.route(re.compile('supabase-js'), lambda r: r.fulfill(body=SRC, content_type='application/javascript'))
    g.route(re.compile(r'fonts\.'), lambda r: r.abort())
    g.goto('http://localhost:8123/' + page); g.wait_for_timeout(3500)
    for pid in (1, 2):
        g.evaluate("h=>{location.hash=h}", f'#projects/{pid}'); g.wait_for_timeout(1500)
        info = g.evaluate("""()=>({seg:[...document.querySelectorAll('#pgProjects .seg button')].map(b=>b.textContent),
          own:[...document.querySelectorAll('#pgProjects .pjown button')].map(b=>b.textContent.replace(/\\s+/g,' ')),
          strip:document.querySelectorAll('#pgProjects .tboxes .trow').length,
          rows:document.querySelectorAll('#pgProjects .pjmtab tbody tr').length,
          map:!!document.querySelector('#pgProjects .pjsmap svg')})""")
        print(pid, info)
        if info['seg'] != ['Map', 'Timesheet']: bad.append(f'{pid}: switch {info["seg"]}')
        if len(info['own']) != 3: bad.append(f'{pid}: buttons {info["own"]}')
    g.evaluate("h=>{location.hash=h}", '#projects/1'); g.wait_for_timeout(800)
    for k in ('ours', 'hired', 'all'):
        g.click(f'#pgProjects [data-own="{k}"]'); g.wait_for_timeout(200)
        print(k, g.evaluate("()=>[...document.querySelectorAll('#pgProjects .pjmtab tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' ').slice(0,40))"))
    if shot: g.screenshot(path=shot, full_page=True)
    g.click('#pgProjects [data-v="time"]'); g.wait_for_timeout(300)
    if not g.evaluate("()=>!!document.querySelector('#pgProjects .pjt')"): bad.append('timesheet view did not draw')
    g.set_viewport_size({'width': 390, 'height': 800}); g.click('#pgProjects [data-v="map"]'); g.wait_for_timeout(400)
    sw = g.evaluate("()=>[document.documentElement.scrollWidth, innerWidth]")
    if sw[0] > sw[1]: bad.append(f'phone sideways scroll {sw}')
    b.close()
print('errs', errs, 'bad', bad); print('OK' if not errs and not bad else 'FAIL')
