"""Click-through check of a page of the Fleet app, with a stub Supabase (no real data, no sign-in).

Usage (from the repo root):
    python3 -m http.server 8123 &
    python3 tests/check_page.py menu-test/index.html            # admin stub
    python3 tests/check_page.py index.html viewer               # viewer stub (live copy)
    pkill -f "http.server 8123"

What it checks, at 1300 px and 390 px wide:
  - the page loads and shows LIVE or TEST in the menu
  - every menu tab can be opened, no page errors
  - no sideways scrolling (scrollWidth equals the window width)
  - the first class on the Fleet page opens its list
Expected: 'errs []' and equal widths. It does NOT test the real database or the real Excel download.
"""
import asyncio, re, sys, os
from playwright.async_api import async_playwright

page_path = sys.argv[1] if len(sys.argv) > 1 else 'menu-test/index.html'
who = sys.argv[2] if len(sys.argv) > 2 else 'admin'
stub = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stub_viewer.js' if who == 'viewer' else 'stub_admin.js')
SRC = open(stub, encoding='utf8').read()
TABS = ['Home', 'Fleet', 'Map', 'People', 'Renewals', 'Lists', 'Hired In', 'Fines', 'Settings']

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in (1300, 390):
            ctx = await b.new_context(viewport={'width': w, 'height': 800}); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.route(re.compile(r'supabase-js'), lambda r: r.fulfill(body=SRC, content_type='application/javascript'))
            await pg.route(re.compile(r'fonts\.'), lambda r: r.abort())
            await pg.goto('http://localhost:8123/' + page_path); await pg.wait_for_timeout(2500)
            env = await pg.evaluate("()=>document.body.innerText.includes('TEST')")
            for n in TABS:
                await pg.evaluate("n=>{const e=[...document.querySelectorAll('.rail a,.rail button')].find(x=>x.textContent.trim().startsWith(n));e&&e.click()}", n)
                await pg.wait_for_timeout(400)
            await pg.evaluate("()=>{const e=[...document.querySelectorAll('.rail a,.rail button')].find(x=>x.textContent.trim().startsWith('Fleet'));e&&e.click()}")
            await pg.wait_for_timeout(500)
            await pg.evaluate("()=>{const b=document.querySelector('.shv');b&&b.click()}"); await pg.wait_for_timeout(500)
            rows = await pg.evaluate("()=>document.querySelectorAll('#fTable table.vt tbody tr').length")
            sw = await pg.evaluate("()=>[document.documentElement.scrollWidth, innerWidth]")
            print(w, 'TEST label' if env else 'LIVE label', '| list rows', rows, '| scroll/window', sw, '| errs', errs)
            await ctx.close()
        await b.close()
asyncio.run(main())
