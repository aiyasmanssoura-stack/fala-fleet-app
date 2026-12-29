"""Papers tab: one Edit window per section; Overview view only; Out of fleet / Sold not in Action (Admin, stub data)."""
import asyncio, sys
from playwright.async_api import async_playwright
from _common import open_card
stub = open('tests/stub_admin.js', encoding='utf8').read()
async def main():
    bad = []
    def check(name, ok):
        print(name, 'ok' if ok else 'FAIL')
        if not ok: bad.append(name)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg, errs = await open_card(b, stub, sys.argv[1]); q = pg.evaluate
        check('overview has no buttons', await q("()=>!document.querySelectorAll('[data-pane=ov] tbody button').length"))
        await pg.click('[data-actbtn]')
        menu = await q("()=>[...document.querySelectorAll('[role=menuitem]')].map(x=>x.textContent.trim())")
        check('action has no out/sold', not ({'Out of the fleet', 'Sold', 'Paper boxes'} & set(menu)))
        await pg.keyboard.press('Escape'); await pg.click('[data-ctab=pp]'); await pg.wait_for_timeout(300)
        await pg.click('[data-pane=pp] [data-pboxes]')
        check('expiry window: 7 choices', await q("()=>document.querySelectorAll('#chgDlg select').length") == 7)
        await pg.click('#chgX')
        await pg.locator('[data-pane=pp] [data-f=editno]:text-is("Edit")').first.click()
        check('tags window: 4 choices', await q("()=>document.querySelectorAll('#numDlg select[id^=mode]').length") == 4)
        await pg.click('#numX')
        await pg.click('[data-pane=pp] [data-f=maininfo]')
        check('main window: out and sold', await q("()=>['stOut','stSold'].every(k=>!!document.querySelector('#chgDlg [data-veh='+k+']'))"))
        check('main window: gps choice', await q("()=>[...document.querySelectorAll('#miGps option')].map(o=>o.value).join()") == 'Active,UD Active,Not installed,No')
        await q("()=>{window.CALLS=[];sb.rpc=async(n,a)=>{window.CALLS.push([n,a.p_gps]);return {error:{message:'stub'}}}}")
        await pg.select_option('#miGps', 'Not installed'); await pg.click('#chgOk'); await pg.wait_for_timeout(300)
        check('gps saved by its own call', await q("()=>JSON.stringify(window.CALLS)") == '[["set_vehicle_gps","Not installed"]]')
        check('no page errors', not errs); await b.close()
    print('OK' if not bad else 'FAIL'); sys.exit(1 if bad else 0)
asyncio.run(main())
