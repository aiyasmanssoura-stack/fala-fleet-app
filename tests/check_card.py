"""Card redesign check (stub database). Run from the repo root with the http.server on 8123:
    python3 tests/check_card.py menu-test/index.html [shots_dir]"""
import asyncio, re, sys, os, json
from playwright.async_api import async_playwright
page_path = sys.argv[1] if len(sys.argv) > 1 else 'menu-test/index.html'
shots = sys.argv[2] if len(sys.argv) > 2 else None
here = os.path.dirname(os.path.abspath(__file__))
def src(name):
    s = open(os.path.join(here, name), encoding='utf8').read()
    s = s.replace("rpc:async()=>({data:null,error:null})", "rpc:async(n,a)=>{(window.__rpc=window.__rpc||[]).push([n,a]);return {data:{ok:true,sold:['x'],trailer_freed:[]},error:null}}")
    s = s.replace("V(6,'T-100','Trailer','Trailer','Schmitz',null,null)", "Object.assign(V(6,'T-100','Trailer','Trailer','Schmitz',null,null),{pulled_by_id:1,pulled_since:'2026-01-01'})")
    return s
async def run(who):
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 1400, 'height': 1000}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        S = src('stub_viewer.js' if who == 'viewer' else 'stub_admin.js')
        await pg.route(re.compile(r'supabase-js'), lambda r: r.fulfill(body=S, content_type='application/javascript'))
        await pg.route(re.compile(r'fonts\.'), lambda r: r.abort())
        await pg.goto('http://localhost:8123/' + page_path + '#v/21759%20FF'); await pg.wait_for_timeout(3000)
        q = lambda js: pg.evaluate(js)
        out = {'who': who, 'errs': errs}
        out['tabs'] = await q("()=>[...document.querySelectorAll('#fCard [data-ctab]')].map(x=>x.textContent.trim())")
        out['action_btn'] = await q("()=>!!document.querySelector('#fCard [data-actbtn]')")
        out['boxes'] = await q("()=>[...document.querySelectorAll('#fCard .vbox h4')].map(x=>x.textContent)")
        out['no_old'] = await q("()=>['Needs attention','Drivers on this truck','Assignment'].filter(t=>document.querySelector('[data-pane=ov]').innerText.includes(t))")
        out['ov_has'] = await q("()=>['Details','Compliance'].filter(t=>document.querySelector('[data-pane=ov]').innerText.includes(t))")
        if shots: await pg.screenshot(path=f'{shots}/{who}_overview.png')
        if who == 'admin':
            await pg.click('[data-actbtn]'); out['menu'] = await q("()=>[...document.querySelectorAll('#fCard .actmenu button')].map(x=>x.textContent.trim())")
            if shots: await pg.screenshot(path=f'{shots}/admin_menu.png')
            await pg.click('#fCard .vtitle')
            out['menu_closed'] = await q("()=>document.querySelector('#fCard .actmenu').hidden")
        await pg.click('[data-ctab=pp]'); await pg.wait_for_timeout(200)
        out['edit_btns'] = await q("()=>document.querySelectorAll('[data-pane=pp] [data-f=editno]').length")
        out['main_info'] = await q("()=>document.querySelector('[data-pane=pp]').innerText.includes('Main information')")
        out['settings_btn'] = await q("()=>!!document.querySelector('[data-pane=pp] [data-f=maininfo]')")
        if shots: await pg.screenshot(path=f'{shots}/{who}_papers.png', full_page=True)
        if who == 'admin':
            await pg.click('[data-f=maininfo]'); await pg.wait_for_timeout(200)
            out['main_fields'] = await q("()=>[...document.querySelectorAll('#chgDlg input, #chgDlg select')].map(x=>x.id)")
            if shots: await pg.screenshot(path=f'{shots}/admin_settings.png')
            await pg.click('#chgX')
            await pg.click('[data-ctab=ov]'); await pg.click('[data-actbtn]'); await pg.click('[data-veh=stSold]'); await pg.wait_for_timeout(200)
            out['sold_dialog'] = await q("()=>!!document.getElementById('sdBuy')")
            await pg.click('#chgX')
        await pg.click('[data-ctab=ty]'); await pg.wait_for_timeout(200)
        out['tycols'] = await q("()=>[...document.querySelectorAll('[data-pane=ty] .tycol h3')].map(x=>x.textContent)")
        if shots: await pg.screenshot(path=f'{shots}/{who}_tyres.png', full_page=True)
        print(json.dumps(out, indent=1)); await b.close()
asyncio.run(run('admin')); asyncio.run(run('viewer'))
