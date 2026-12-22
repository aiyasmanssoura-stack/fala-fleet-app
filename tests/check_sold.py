"""Sold button check (stub database, no real data). Run from the repo root with the http.server on 8123:
    python3 tests/check_sold.py menu-test/index.html
Opens the card of a truck with a coupled trailer, checks the Sold button (admin) and the window, the trailer question,
the validation messages, and the exact mark_vehicle_sold call. Also checks a viewer sees no Sold button."""
import asyncio, re, sys, os, json
from playwright.async_api import async_playwright
page_path = sys.argv[1] if len(sys.argv) > 1 else 'menu-test/index.html'
here = os.path.dirname(os.path.abspath(__file__))
def src(name):
    s = open(os.path.join(here, name), encoding='utf8').read()
    s = s.replace("rpc:async()=>({data:null,error:null})", "rpc:async(n,a)=>{(window.__rpc=window.__rpc||[]).push([n,a]);return {data:{ok:true,sold:[a.p_number||'x'],trailer_freed:[]},error:null}}")
    s = s.replace("V(6,'T-100','Trailer','Trailer','Schmitz',null,null)", "Object.assign(V(6,'T-100','Trailer','Trailer','Schmitz',null,null),{pulled_by_id:1,pulled_since:'2026-01-01'})")
    return s
async def run(who):
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 1300, 'height': 900}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        S = src('stub_viewer.js' if who == 'viewer' else 'stub_admin.js')
        await pg.route(re.compile(r'supabase-js'), lambda r: r.fulfill(body=S, content_type='application/javascript'))
        await pg.route(re.compile(r'fonts\.'), lambda r: r.abort())
        await pg.goto('http://localhost:8123/' + page_path + '#v/90001%20FF'); await pg.wait_for_timeout(3000)
        await pg.click('[data-ctab=pp]') if who == 'admin' else None
        if who == 'admin': await pg.click('[data-ctab=pp]'); await pg.click('[data-f="maininfo"]'); await pg.wait_for_timeout(200)
        has = await pg.evaluate("()=>!!document.querySelector('#chgDlg [data-veh=stSold]')")
        out = {'who': who, 'sold_button': has, 'errs': errs}
        if who == 'admin' and has:
            await pg.click('#chgDlg [data-veh=stSold]'); await pg.wait_for_timeout(300)
            out['dialog'] = await pg.evaluate("()=>!!document.getElementById('sdBuy') && !!document.getElementById('sdTy')")
            await pg.click('#chgOk'); out['err1'] = await pg.inner_text('#chgErr')
            await pg.fill('#sdBuy', 'Test Buyer LLC'); await pg.click('#chgOk'); out['err2'] = await pg.inner_text('#chgErr')
            await pg.fill('#sdDate', '2026-12-18'); await pg.click('#chgOk'); out['err3'] = await pg.inner_text('#chgErr')
            await pg.click('#sdTy'); await pg.select_option('#sdEm', 'Sharjah'); await pg.fill('#sdNo', 'S 12345')
            await pg.click('#chgOk'); await pg.wait_for_timeout(400)
            out['call'] = await pg.evaluate("()=>window.__rpc")
            out['done'] = await pg.evaluate("()=>document.body.innerText.includes('Out of the fleet now')")
        print(json.dumps(out, indent=1)); await b.close()
asyncio.run(run('admin')); asyncio.run(run('viewer'))
