"""Editor sees the Admin's vehicle card; only Main information waits for approval (stub data)."""
import asyncio, sys
from playwright.async_api import async_playwright
from _common import open_card
base = open('tests/stub_admin.js', encoding='utf8').read()
stub = base.replace("role:'admin'", "role:'editor'").replace("rpc:async()=>", "rpc:async(n,a)=>(window.RPC=(window.RPC||[]),window.RPC.push(n),")
stub = stub.replace("window.RPC.push(n),({data:null,error:null})", "window.RPC.push(n),{data:null,error:null})")
async def main():
    bad = []
    def check(name, ok):
        print(name, 'ok' if ok else 'FAIL')
        if not ok: bad.append(name)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg, errs = await open_card(b, stub, sys.argv[1]); q = pg.evaluate
        check('signed in as editor', await q("()=>window.MYROLE") == 'editor')
        await pg.click('[data-ctab=pp]'); await pg.wait_for_timeout(300)
        if len(sys.argv) > 2: await pg.screenshot(path=sys.argv[2] + '/editor_papers.png')
        await pg.click('[data-pane=pp] [data-pboxes]')
        check('expiry window: 7 choices', await q("()=>document.querySelectorAll('#chgDlg select').length") == 7)
        await pg.click('#chgX')
        await pg.locator('[data-pane=pp] [data-f=editno]:text-is("Edit")').first.click()
        check('tags window: 4 choices', await q("()=>document.querySelectorAll('#numDlg select[id^=mode]').length") == 4)
        check('tags window: Save', await pg.inner_text('#numOk') == 'Save')
        await pg.click('#numX')
        await pg.click('[data-pane=pp] [data-f=maininfo]')
        check('main window: send for approval', await pg.inner_text('#chgOk') == 'Send for approval')
        check('main window: no out / sold', not await q("()=>document.querySelectorAll('#chgDlg [data-veh]').length"))
        if len(sys.argv) > 2: await pg.screenshot(path=sys.argv[2] + '/editor_main.png')
        await pg.fill('#miMo', 'Test Bank'); await pg.click('#chgOk'); await pg.wait_for_timeout(600)
        check('main change sent', 'edit_vehicle_main' in (await q("()=>window.RPC||[]")))
        check('notice shown', await q("()=>document.body.innerText.includes('Sent to the Admin for approval')"))
        check('no page errors', not errs); print(errs[:3]); await b.close()
    print('OK' if not bad else 'FAIL'); sys.exit(1 if bad else 0)
asyncio.run(main())
