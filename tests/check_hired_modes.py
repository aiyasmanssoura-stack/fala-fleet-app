"""Hired machines: Chase / Show only / Not applicable; a supplier with own_papers starts as Not applicable (stub data)."""
import asyncio, re, sys
from playwright.async_api import async_playwright
STUB = open('tests/stub_admin.js', encoding='utf8').read().replace("const T={", "const T={red_flags:[],", 1)
STUB = STUB.replace("rpc:async()=>({data:null,error:null})", "rpc:async(n,a)=>{(window.RPC=window.RPC||[]).push([n,a]);return {data:null,error:null}}")
STUB = STUB.replace("const T={", "suppliers[0].own_papers=true;projects[0].name='AMIA';hire_postings[1].project_id=1;const paper_prefs=[{vehicle_id:502,item:'amia',mode:'show'}];['H-1','H-2'].forEach(x=>tsd.push({project_id:1,work_date:'2026-12-12',plate_text:x,vehicle_id:null,machine_type:'Excavator',owner_text:'x',operator_text:'',hours:10}));const T={paper_prefs,", 1)
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route(re.compile('supabase-js'), lambda r: r.fulfill(body=STUB, content_type='application/javascript'))
        await pg.route(re.compile(r'fonts\.|maps\.google'), lambda r: r.abort())
        url = 'http://localhost:8123/' + sys.argv[1]
        await pg.goto(url); await pg.wait_for_timeout(2500)
        rows = await pg.evaluate("window.APPDATA.HIRE.rows.map(r=>({plate:r.plate,vid:r.vid,sid:r.sid,mode:r.mode}))")
        for r in rows:
            want = 'hide' if r['sid'] == 1 else 'chase'
            exp = {'pass': 'show' if r['vid'] == 502 else want, 'dpass': want}   # 502 has a saved choice
            if r['mode'] != exp: bad.append(('mode', r))
        own = [r for r in rows if r['sid'] == 1][0]; other = [r for r in rows if r['sid'] == 2][0]
        async def card(r):
            await pg.goto(url + '#h/' + r['plate']); await pg.wait_for_timeout(1200); return await pg.inner_text('#hCard')
        t = await card(own)
        if 'not applicable' not in t or 'pass missing' in t: bad.append(('own card', t[:300]))
        await pg.screenshot(path='/tmp/mock/own.png')
        await pg.click('[data-hpm]'); await pg.screenshot(path='/tmp/mock/edit.png')
        await pg.select_option('#hm_pass', 'chase'); await pg.click('#chgOk'); await pg.wait_for_timeout(500)
        last = (await pg.evaluate('window.RPC'))[-1]
        if last != ['set_paper_prefs', {'p_vehicle': own['vid'], 'p_prefs': {'amia': 'chase'}}]: bad.append(('save', last))
        t = await card(other)
        if 'pass missing' not in t: bad.append(('other card not chased', t[:300]))
        await pg.screenshot(path='/tmp/mock/other.png')
        if 'not applicable' in t: bad.append('other supplier changed')
        await pg.goto(url + '#renewals/hired'); await pg.wait_for_timeout(1200)
        t = await pg.inner_text('#rnHired')
        body = await pg.inner_text('#rnHired tbody')
        # the stub does not keep saves, so H-1 is back to its default here
        if 'H-2' not in body or 'H-1' in body: bad.append(('renewals', body[:300]))
        await pg.set_viewport_size({'width': 390, 'height': 800}); await card(own)
        if await pg.evaluate('document.documentElement.scrollWidth') > 390: bad.append('phone scrolls sideways')
        if errs: bad.append(errs[:2])
        await b.close()
    print('OK' if not bad else 'FAIL %s' % bad); sys.exit(1 if bad else 0)
asyncio.run(main())
