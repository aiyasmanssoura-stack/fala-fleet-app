"""Page-by-page check of the newer screens (Map, Renewals, sub pages), with the made-up stub fleet.

Usage (from the repo root):
    python3 -m http.server 8123 &
    python3 tests/check_pages.py menu-test/index.html     # or index.html
    pkill -f "http.server 8123"

Checks: each Renewals / Lists / Records sub page shows its "group > name" line, the
"Our fleet / Hired in" switch is only on the two landside pages and the hired list,
the Renewals page and Map load, one Renewals Excel download works, no page errors,
no sideways scrolling on a phone. Good result: the last line says OK.
"""
import os, re, sys
from playwright.sync_api import sync_playwright

page_path = sys.argv[1] if len(sys.argv) > 1 else 'menu-test/index.html'
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stub_admin.js'), encoding='utf8').read()
# the stub's sites use long key names, the map reads lat / lng
SRC = SRC.replace('latitude:', 'lat:').replace('longitude:', 'lng:')

SUBS = {
    'renewals/reg': 'Renewals', 'renewals/ins': 'Renewals', 'renewals/landside': 'Renewals', 'renewals/fuj': 'Renewals',
    'renewals/fnrc': 'Renewals', 'renewals/lic': 'Renewals', 'renewals/dland': 'Renewals', 'renewals/airside': 'Renewals',
    'renewals/dcd': 'Renewals', 'renewals/hired': 'Renewals', 'lists/gps': 'Lists', 'lists/diesel': 'Lists',
    'lists/tahseel': 'Lists', 'records/diesel': 'Records', 'fines': 'Records', 'records/accidents': 'Records',
    'records/service': 'Records', 'records/tyres': 'Records'}
SWITCH = {'renewals/landside', 'renewals/dland', 'renewals/hired'}
SEEN = """()=>{const v=e=>e&&e.offsetParent?e.innerText.replace(/\\s+/g,' ').trim():'';
  return {crumb:v(document.getElementById('subCrumb')), sw:[...document.querySelectorAll('.rnsw')].filter(e=>e.offsetParent).length}}"""

bad, errs = [], []
with sync_playwright() as p:
    b = p.chromium.launch()
    g = b.new_page(viewport={'width': 1300, 'height': 800})
    g.on('pageerror', lambda e: errs.append(str(e)))
    g.route(re.compile('supabase-js'), lambda r: r.fulfill(body=SRC, content_type='application/javascript'))
    g.route(re.compile(r'fonts\.'), lambda r: r.abort())
    g.goto('http://localhost:8123/' + page_path); g.wait_for_timeout(3500)

    def go(h):
        g.evaluate("h=>{location.hash=h}", '#' + h); g.wait_for_timeout(500)

    for h, group in SUBS.items():
        go(h)
        s = g.evaluate(SEEN)
        if not s['crumb'].startswith(group + ' '): bad.append(f'{h}: crumb {s["crumb"]!r}')
        if s['sw'] != (1 if h in SWITCH else 0): bad.append(f'{h}: switch shown {s["sw"]} times')

    go('map')
    if not g.evaluate("()=>document.querySelectorAll('#rings > *').length"): bad.append('map: no places listed')
    go('renewals')
    n = g.evaluate("()=>[document.querySelectorAll('#donuts .dcard').length, document.querySelectorAll('#months .mo').length]")
    if n[0] < 9 or n[1] != 12: bad.append(f'renewals: {n[0]} circles, {n[1]} months')
    if g.evaluate(SEEN) != {'crumb': '', 'sw': 0}: bad.append('renewals: crumb or switch on the main page')
    g.locator('#rnFacts .xlb button').click(); g.wait_for_timeout(300)
    with g.expect_download(timeout=20000) as d:
        g.get_by_role('button', name='Download', exact=True).last.click()
    if not d.value.suggested_filename.endswith('.xlsx'): bad.append('renewals: no Excel file')

    g.set_viewport_size({'width': 390, 'height': 800}); go('renewals/landside')
    wide = g.evaluate("()=>document.documentElement.scrollWidth")
    if wide != 390: bad.append(f'phone: page is {wide} px wide')
    b.close()

print('errs', errs)
print('OK' if not bad and not errs else 'PROBLEMS: ' + '; '.join(bad))
