"""Fleet table: the new Table settings, row opens the card, export holds the ticked columns (Admin, stub data)."""
import asyncio, re, sys
from playwright.async_api import async_playwright
STUB = open('tests/stub_admin.js', encoding='utf8').read().replace("const T={", "const T={red_flags:[],", 1)
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1838, 'height': 850}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route(re.compile('supabase-js'), lambda r: r.fulfill(body=STUB, content_type='application/javascript'))
        await pg.route(re.compile(r'fonts\.|maps\.google'), lambda r: r.abort())
        await pg.goto('http://localhost:8123/' + sys.argv[1] + '#fleet'); await pg.wait_for_timeout(3000)
        await pg.evaluate("()=>{const c=[...document.querySelectorAll('#pgFleet [data-cls], #pgFleet .catcard, #pgFleet [data-c]')].find(x=>x.offsetParent);c&&c.click()}"); await pg.wait_for_timeout(700)
        head = lambda: pg.eval_on_selector('#fTable table.vt thead tr', 'r=>[...r.cells].map(c=>c.textContent)')
        if not await pg.is_visible('#fTable table.vt'): bad.append(('no table', await pg.evaluate("location.hash"), (await pg.inner_text('#pgFleet'))[:300]))
        else:
            h = await head()
            for c in ('Plate', 'Site', 'Papers', 'Registration', 'Masar'):
                if c not in h: bad.append(('missing', c, h))
            if await pg.query_selector('#pgFleet [data-gear]'): bad.append('old gear')
            await pg.screenshot(path='/tmp/mock/fleet.png')
            await pg.click('#fTable [data-vta="open"]'); await pg.check('#fTable input[data-vt][data-k="chassis"]')
            if (await head())[-1] != 'Chassis no': bad.append(('added', await head()))
            cols = await pg.evaluate("window.FLEETDL.table(window.FLEETDL.rows([window.FLEETDL.cur()])).map(c=>c[1])")
            if cols != (await head())[1:]: bad.append(('export columns', cols, await head()))
            await pg.click('#fTable [data-fdl]'); await pg.wait_for_timeout(300)
            if not await pg.is_visible('.fdl') or await pg.query_selector('.fdl [data-inc]'): bad.append('export window')
            async with pg.expect_download() as d: await pg.click('.fdl [data-go]')
            name = (await d.value).suggested_filename
            if not re.fullmatch(r'FFReg_Fleet_\d{6}_01\.xlsx', name): bad.append(('file', name))
            await pg.click('#fTable [data-vta="done"]'); await pg.click('#fTable table.vt tbody tr td:nth-child(3)'); await pg.wait_for_timeout(500)
            if not await pg.is_visible('#hCard') and not await pg.is_visible('#fCard'): bad.append('card did not open')
        if errs: bad.append(errs[:2])
        await b.close()
    print('OK' if not bad else 'FAIL %s' % bad); sys.exit(1 if bad else 0)
asyncio.run(main())
