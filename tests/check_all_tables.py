"""Table settings on Trucks, Fines and Records: every vehicle detail, order, export, phone (made-up stub data)."""
import asyncio, re, sys
from playwright.async_api import async_playwright
REC = ("T.tyres=[{id:1,tyre_no:'S-1',size:'315',brand:'BrandX'}];T.tyre_moves=[{id:1,vehicle_id:1,tyre_id:1,from_date:'2026-11-02',position:'1',project:'DIC'}];"
 "T.service_jobs=[{id:1,vehicle_id:1,job_date:'2026-11-05',job:'Engine oil change',service_type:'Service',done_by:'Workshop',unit:'KM',odometer:12000}];"
 "T.diesel_lines=[{id:1,vehicle_id:1,from_date:'2026-11-01',to_date:'2026-11-30',litres:500,hours:100}];"
 "T.fines=[{id:1,kind:'Ticket',vehicle_id:1,fine_date:'2026-11-03',ticket_no:'R1',amount:400,offence:'Speed',note:'Test Person A'},{id:2,kind:'Accident',vehicle_id:2,fine_date:'2026-10-03',cause:'Hit',damage:'Bumper',note:'Test Person B'}];")
STUB = open('tests/stub_admin.js', encoding='utf8').read().replace("const T={", "const T={red_flags:[],", 1).replace("function qb(t){", REC + "\nfunction qb(t){", 1)
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route(re.compile('supabase-js'), lambda r: r.fulfill(body=STUB, content_type='application/javascript'))
        await pg.route(re.compile(r'fonts\.|maps\.google'), lambda r: r.abort())
        await pg.goto('http://localhost:8123/' + sys.argv[1] + '#map'); await pg.wait_for_timeout(2500)
        go = lambda h: pg.evaluate("h=>{location.hash=h}", h)
        def head(sec): return pg.evaluate("s=>{const t=[...document.querySelectorAll(s+' table')].find(x=>x.offsetParent&&!x.classList.contains('vt')); return [...t.tHead.rows[0].cells].filter(c=>c.offsetParent).map(c=>c.textContent.replace(/[▲▼]/,'').trim())}", sec)
        def row(sec): return pg.evaluate("s=>{const t=[...document.querySelectorAll(s+' table')].find(x=>x.offsetParent&&!x.classList.contains('vt')); const r=[...t.tBodies[0].rows].find(r=>r.cells.length>2); return [...r.cells].filter(c=>c.offsetParent).map(c=>c.textContent.trim())}", sec)
        async def gear(): await pg.locator('.coltools [data-gear]:visible').first.click(); await pg.wait_for_timeout(250)
        async def tick(label): await pg.locator('.coltools .colpop:visible input[aria-label="%s"]' % label).click(no_wait_after=True); await pg.wait_for_timeout(300)
        async def done(): await pg.locator('.coltools [data-cdone]:visible').click(); await pg.wait_for_timeout(200)
        await gear(); await tick('Year'); await tick('Site'); await tick('Make')
        h = await head('#pgMap'); r = await row('#pgMap')
        if h != ['Plate', 'Type', 'Driver / operator', 'Year', 'Site']: bad.append(('trucks', h))
        if len(r) != len(h) or r[-1] != 'AMIA': bad.append(('trucks values', r))
        await pg.locator('.coltools .colpop:visible [data-cmv="-1"][aria-label="Move Site up"]').click(); await pg.wait_for_timeout(300)
        if (await head('#pgMap'))[-2:] != ['Site', 'Year']: bad.append(('order', await head('#pgMap')))
        await done()
        await go('fines'); await pg.wait_for_timeout(1200)
        await gear(); await tick('Make'); await tick('Offence'); await done()
        h = await head('#pgFines'); r = await row('#pgFines')
        if h != ['Ticket date', 'Plate', 'Driver', 'Fee', 'Make']: bad.append(('fines', h))
        if len(r) != len(h) or r[-1] != 'Sitrak': bad.append(('fines values', r))
        cols = await pg.evaluate("()=>window.TSET(window.XLREP.fines(false))[0].cols.map(c=>c[1])")
        if 'Offence' in cols or 'Make' not in cols: bad.append(('fines export', cols))
        await go('records/diesel'); await pg.wait_for_timeout(1200)
        await gear(); await tick('Litres'); await done()
        if 'Litres' in await head('#pgDsl'): bad.append(('diesel', await head('#pgDsl')))
        await pg.click('#pgDsl .xlb [data-xla]'); await pg.wait_for_timeout(300)
        async with pg.expect_download() as d: await pg.click('.dlw [data-ok]')
        await d.value
        await go('records/service'); await pg.wait_for_timeout(1200)
        await gear(); await tick('Type'); await done()
        if 'Type' in await head('#pgSvc'): bad.append(('service', await head('#pgSvc')))
        await go('map'); await pg.wait_for_timeout(900)
        if (await head('#pgMap'))[-2:] != ['Site', 'Year']: bad.append(('kept', await head('#pgMap')))
        await gear(); await pg.locator('.coltools [data-creset]:visible').click(); await pg.wait_for_timeout(300); await done()
        if await head('#pgMap') != ['Plate', 'Type', 'Make', 'Driver / operator']: bad.append(('reset', await head('#pgMap')))
        await pg.set_viewport_size({'width': 390, 'height': 800})
        for h in ('map', 'fines', 'hired', 'projects', 'records/diesel'):
            await go(h); await pg.wait_for_timeout(900)
            w = await pg.evaluate('document.documentElement.scrollWidth')
            if w > 390: bad.append(('phone', h, w))
        if errs: bad.append(errs[:2])
        await b.close()
    print('OK' if not bad else 'FAIL %s' % bad); sys.exit(1 if bad else 0)
asyncio.run(main())
