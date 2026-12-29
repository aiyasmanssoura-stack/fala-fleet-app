"""Lists > GPS: every detail offered, one tick per column (shown and exported), order, sort, export columns (stub data)."""
import asyncio, re, sys
from playwright.async_api import async_playwright
STUB = open('tests/stub_admin.js', encoding='utf8').read().replace("const T={", "const T={red_flags:[],", 1)
STUB = STUB.replace("const T={", "vehicles.slice(0,6).forEach(v=>{v.gps='Active'});vehicles[9].gps='Not installed';vehicles[10].fleet_status='Out of fleet';vehicles[10].gps='Active';vehicles[11].sold_on='2026-12-15';vehicles[11].fleet_status='Out of fleet';vehicles[11].gps='Active';const gps_positions=[{vehicle_id:vehicles[9].id,status:'offline',parking:true}];const T={gps_positions,", 1)
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route(re.compile('supabase-js'), lambda r: r.fulfill(body=STUB, content_type='application/javascript'))
        await pg.route(re.compile(r'fonts\.|maps\.google'), lambda r: r.abort())
        await pg.goto('http://localhost:8123/' + sys.argv[1] + '#lists/gps'); await pg.wait_for_timeout(2500)
        head = lambda: pg.eval_on_selector('#lBody table.vt thead tr', 'r=>[...r.cells].map(c=>c.textContent)')
        h = await head()
        if h != ['#', 'Plate', 'Type', 'Make', 'Fleet status', 'Driver', 'Site', 'GPS status']: bad.append(('default', h))
        await pg.screenshot(path='/tmp/mock/gps.png', full_page=True)
        body = await pg.inner_text('#lBody')
        for w in ('GPS not installed', 'Out of fleet and sold', 'Sold 15 Dec'):
            if w.lower() not in body.lower(): bad.append(('section', w))
        n = await pg.inner_text('#lBody .pbl .pbt b')
        if n != '6': bad.append(('count', n))
        await pg.click('[data-vta="open"]')
        await pg.check('input[data-vt][data-k="year"]'); await pg.check('input[data-vt][data-k="chassis"]'); await pg.uncheck('input[data-vt][data-k="make"]')
        want = ['#', 'Plate', 'Type', 'Fleet status', 'Driver', 'Site', 'GPS status', 'Year', 'Chassis no']
        if await head() != want: bad.append(('tick', await head()))
        await pg.click('[data-vmv="-1"][data-k="year"]'); await pg.drag_and_drop('.vtsel[data-vtk="driver"]', '.vtsel[data-vtk="type"]')
        want = ['#', 'Plate', 'Driver', 'Type', 'Fleet status', 'Site', 'Year', 'GPS status', 'Chassis no']
        if await head() != want: bad.append(('order', await head()))
        ex = await pg.evaluate("window.VT.xl().sheets()[0].cols.map(c=>c[1])")
        if ex[:-1] != want[1:]: bad.append(('export', ex))
        await pg.screenshot(path='/tmp/mock/settings.png')
        for k in await pg.eval_on_selector_all('.vtoff input', 'a=>a.map(x=>x.dataset.k)'):
            await pg.check('input[data-vt][data-k="%s"]' % k)
        if len(await head()) != 30: bad.append(('all columns', await head()))
        await pg.click('[data-vta="done"]')
        await pg.click('th[data-vtk="plate"]')
        if '▲' not in (await head())[1]: bad.append('sort')
        await pg.click('#pgLists .xlb [data-xla]'); await pg.wait_for_timeout(300)
        if not await pg.is_visible('.dlw'): bad.append('no export window')
        await pg.keyboard.press('Escape')
        await pg.click('[data-vta="open"]'); await pg.click('[data-vta="reset"]')
        if len(await head()) != 8: bad.append(('reset', await head()))
        await pg.set_viewport_size({'width': 390, 'height': 800}); await pg.wait_for_timeout(500)
        if await pg.evaluate('document.documentElement.scrollWidth') > 390: bad.append('phone scrolls sideways')
        await pg.goto('http://localhost:8123/' + sys.argv[1] + '#lists/tahseel'); await pg.wait_for_timeout(800)
        if await pg.query_selector('#lBody table.vt') or (await pg.query_selector('#lBody .scroll table') and not await pg.query_selector('#lBody [data-gear]')): bad.append('other list changed')
        print('other list tables', len(await pg.query_selector_all('#lBody table')), 'gears', len(await pg.query_selector_all('#lBody [data-gear]')))
        if errs: bad.append(errs[:2])
        await b.close()
    print('OK' if not bad else 'FAIL %s' % bad); sys.exit(1 if bad else 0)
asyncio.run(main())
