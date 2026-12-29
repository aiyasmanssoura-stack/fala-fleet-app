"""Settings > Export file names: the page saves the parts of the name and every download uses them (Admin, stub data)."""
import asyncio, re, sys
from playwright.async_api import async_playwright
STUB = open('tests/stub_admin.js', encoding='utf8').read().replace("const T={", "const T={red_flags:[],app_settings:[{key:'export_names',value:{start:'ABC',date:'dmy',end:'-',cats:{'GPS':'Sat'}}}],", 1)
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route(re.compile('supabase-js'), lambda r: r.fulfill(body=STUB, content_type='application/javascript'))
        await pg.route(re.compile(r'fonts\.|maps\.google'), lambda r: r.abort())
        await pg.goto('http://localhost:8123/' + sys.argv[1] + '#settings/names'); await pg.wait_for_timeout(3000)
        q = pg.evaluate
        n = await q("window.ffName('gps')")
        if not re.fullmatch(r'ABC_Sat_\d\d-\d\d-\d{4}-01', n): bad.append(('saved name used', n))
        if not await pg.is_visible('#fnStart'): bad.append('no page')
        else:
            await pg.fill('#fnStart', 'FFReg'); await pg.click('input[name=fnDate][value=ymd6] + span'); await pg.click('input[name=fnEnd][value="_"] + span')
            ex = await pg.get_attribute('#fnEx', 'data-name')
            parts = await q("[...document.querySelectorAll('.fnpart b')].map(x=>x.textContent)")
            if parts[0] != 'FFReg' or parts[1] != 'Truck-Tracker' or not re.fullmatch(r'\d{6}', parts[2]) or parts[3] != '_01': bad.append(('parts', parts))
            if not re.fullmatch(r'FFReg_Truck-Tracker_\d{6}_01', ex): bad.append(('example', ex))
            await q("()=>{window.CALLS=[];sb.rpc=async(n,a)=>{window.CALLS.push([n,a.p_value]);return {error:null}}}")
            await pg.click('#fnSave'); await pg.wait_for_timeout(300)
            c = await q("window.CALLS")
            if c != [['set_export_names', {'start': 'FFReg', 'date': 'ymd6', 'end': '_', 'cats': {'GPS': 'Sat'}}]]: bad.append(('saved', c))
            await pg.set_viewport_size({'width': 1838, 'height': 850}); await pg.wait_for_timeout(400); await pg.screenshot(path='/tmp/mock/names.png')
            x = await q("[window.ffBuild({end:'none'},'Project-Alpha','2026-12-29',1), window.ffBuild({date:'dMon'},'DCD','2026-12-29',2)]")
            if x != ['FFReg_Project-Alpha_261229', 'FFReg_DCD_29Dec2026_02']: bad.append(('build', x))
            await pg.set_viewport_size({'width': 390, 'height': 800}); await pg.wait_for_timeout(400)
            if await q('document.documentElement.scrollWidth') > 390: bad.append('phone scrolls sideways')
        if errs: bad.append(errs[:2])
        await b.close()
    print('OK' if not bad else 'FAIL %s' % bad); sys.exit(1 if bad else 0)
asyncio.run(main())
