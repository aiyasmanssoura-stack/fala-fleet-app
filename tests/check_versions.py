"""Every local script is loaded with the page's version, so a new page never runs with an old file. Run with the local server on 8123."""
import asyncio, re, sys
from playwright.async_api import async_playwright
stub = open('tests/stub_admin.js', encoding='utf8').read()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); seen, errs = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('request', lambda r: seen.append(r.url) if 'localhost' in r.url and '.js' in r.url else None)
        await pg.route(re.compile('supabase-js'), lambda r: r.fulfill(body=stub, content_type='application/javascript'))
        await pg.route(re.compile(r'fonts\.'), lambda r: r.abort())
        await pg.goto('http://localhost:8123/' + sys.argv[1]); await pg.wait_for_timeout(3000)
        plain = [u for u in seen if '?v=' not in u]
        print(len(seen), 'local scripts; without version:', plain, errs); await b.close()
    ok = seen and not plain and not errs
    print('OK' if ok else 'FAIL'); sys.exit(0 if ok else 1)
asyncio.run(main())
