"""Red flags: Add red flag is in the Action menu for the Admin only, on own vehicle, hired machine and person cards (stub data)."""
import asyncio, re, sys
from playwright.async_api import async_playwright
base = open('tests/stub_admin.js', encoding='utf8').read().replace("const T={", "const T={red_flags:[],", 1)
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for role in ('admin', 'editor'):
            stub = base.replace("role:'admin'", "role:'%s'" % role)
            for at in ('v/90001%20FF', 'h/H-1', 'p/Test%20Person%20A'):
                pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.route(re.compile('supabase-js'), (lambda body: (lambda r: r.fulfill(body=body, content_type='application/javascript')))(stub))
                await pg.route(re.compile(r'fonts\.|maps\.google'), lambda r: r.abort())
                await pg.goto(f'http://localhost:8123/{sys.argv[1]}#{at}'); await pg.wait_for_timeout(3000)
                n = await pg.locator('[data-rfadd]').count(); ok = n == (1 if role == 'admin' else 0)
                if role == 'admin' and ok:
                    await pg.locator('.rfact > button, [data-actbtn]').locator('visible=true').first.click()
                    await pg.click('[data-rfadd]'); await pg.fill('#rfT', 'Test note')
                    if len(sys.argv) > 2: await pg.screenshot(path=f'{sys.argv[2]}/flag_{at[0]}.png')
                    await pg.click('#rfOk'); await pg.wait_for_timeout(700)
                    ok = not await pg.locator('#chgDlg').count()
                print(role, at, 'ok' if ok and not errs else 'FAIL', errs[:2])
                if not ok or errs: bad.append((role, at))
                await pg.close()
        await b.close()
    print('OK' if not bad else 'FAIL'); sys.exit(1 if bad else 0)
asyncio.run(main())
