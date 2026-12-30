"""Checks people documents with the stub database (no real data).
 1. A person with status Left has 0 dated items and 0 missing items; as Active he has them again.
 2. Add person: the "Other documents" tick opens the Document list and Expiry date; unticked = closed.
 3. Edit details (Admin) has the same tick.
Run from the repo root:  python3 tests/check_people_docs.py menu-test/index.html
(starts no server: run  python3 -m http.server 8123 &  first)"""
import asyncio, re, sys
from playwright.async_api import async_playwright
PAGE = sys.argv[1] if len(sys.argv) > 1 else 'menu-test/index.html'
STUB = open('tests/stub_admin.js').read()
FIRST = 'Test Person A'                     # made-up stub person
LEFT = re.sub(r"(passport_name:'%s',role:'Driver',status:)'Active'" % FIRST, r"\1'Left'", STUB, count=1)
assert LEFT != STUB, 'stub person not found'

async def open_page(b, stub, hash_=''):
    pg = await (await b.new_context(viewport={'width': 1000, 'height': 1100})).new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route(re.compile(r'supabase-js'), lambda r: r.fulfill(body=stub, content_type='application/javascript'))
    await pg.route(re.compile(r'fonts\.'), lambda r: r.abort())
    await pg.goto('http://localhost:8123/' + PAGE + hash_)
    await pg.wait_for_timeout(2500)
    return pg, errs

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        out = {}
        for tag, stub in (('active', STUB), ('left', LEFT)):
            pg, errs = await open_page(b, stub)
            out[tag] = await pg.evaluate("""n=>{const R=window.APPDATA.R;
              return {items:R.items.filter(i=>i.s===n).length, open:(R.open||[]).filter(i=>i.s===n).length}}""", FIRST)
            out[tag + '_errs'] = errs
        assert out['active']['items'] + out['active']['open'] > 0, out
        assert out['left'] == {'items': 0, 'open': 0}, out
        pg, errs = await open_page(b, STUB, '#people')
        await pg.click('#uAddBtn'); await pg.wait_for_timeout(300)
        closed = await pg.evaluate("document.getElementById('paDcdBox').style.display")
        await pg.click('#paDcd'); await pg.wait_for_timeout(200)
        opened = await pg.evaluate("[document.getElementById('paDcdBox').style.display, document.getElementById('paDocT').options[0].text]")
        assert closed == 'none' and opened[0] == 'flex' and 'DCD' in opened[1], (closed, opened)
        await pg.click('#chgX')
        pg, errs2 = await open_page(b, STUB, '#p/' + FIRST.replace(' ', '%20'))
        await pg.click('#fPerson .rfact > button'); await pg.click('[data-ped]'); await pg.wait_for_timeout(300)   # Edit details is in Action
        await pg.click('#pdDcd'); await pg.wait_for_timeout(200)
        assert await pg.evaluate("document.getElementById('pdDcdBox').style.display") == 'flex'
        # Code box in Edit details (30 Dec 2026): saved with its own action; a refused code keeps the window open
        await pg.evaluate("window.__rp=[];window.__no=true;sb.rpc=async(f,a)=>{__rp.push([f,a]);return f==='set_person_code'&&__no?{data:null,error:{message:'Code S30 is already used by Test Person B'}}:{data:{ok:true},error:null}}") if await pg.evaluate("typeof sb!=='undefined'") else None
        if await pg.evaluate("!!window.__rp"):
            await pg.click('#pdDcd'); await pg.fill('#pdCode', ' S30 '); await pg.click('#chgOk'); await pg.wait_for_timeout(200)
            assert 'already used' in await pg.inner_text('#chgErr'), 'refused code not shown'
            await pg.evaluate("__no=false;__rp=[]"); await pg.click('#chgOk'); await pg.wait_for_timeout(400)
            calls = await pg.evaluate("__rp"); assert ['set_person_code', 'S30'] in [[c[0], c[1].get('p_code')] for c in calls], calls
            assert 'S30' in await pg.inner_text('#fPerson'), 'code not on the card'; print('code box OK')
        else: print('code box NOT TESTED')
        print('OK', out, 'errs', errs + errs2)
        await b.close()
asyncio.run(main())
