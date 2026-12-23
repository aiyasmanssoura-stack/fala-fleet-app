"""Hired machine card: laid out like our own card; Action changes rate and LPO without touching anything else; the app opens on Fleet (stub data)."""
import asyncio, re, sys
from playwright.async_api import async_playwright
STUB = open('tests/stub_admin.js', encoding='utf8').read().replace("const T={", "const T={red_flags:[],", 1)
STUB = STUB.replace("rpc:async()=>({data:null,error:null})", "rpc:async(n,a)=>{(window.RPC=window.RPC||[]).push([n,a]);return {data:null,error:null}}")
DB = """()=>{const q=(rows)=>({select:()=>({eq:async()=>({data:rows,error:null})})});const f=sb.from;
  sb.from=t=>t==='vehicles'?q([{id:500,vehicle_type:'Excavator',make_model:'Made-up',year:2014,chassis_no:'C1',engine_no:'E1',owner:'O1'}]):
  t==='hire_terms'?q([{id:600,vehicle_id:500,supplier_id:1,lpo_no:'L-1',monthly_rate:9000,operator_name:'Op',start_date:'2026-10-01',end_date:null}]):f.call(sb,t)}"""
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 1300, 'height': 850}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route(re.compile('supabase-js'), lambda r: r.fulfill(body=STUB, content_type='application/javascript'))
        await pg.route(re.compile(r'fonts\.|maps\.google'), lambda r: r.abort())
        await pg.goto('http://localhost:8123/' + sys.argv[1]); await pg.wait_for_timeout(2500)
        if not await pg.is_visible('#pgFleet'): bad.append('does not open on Fleet')
        await pg.goto('http://localhost:8123/' + sys.argv[1] + '#h/H-1'); await pg.wait_for_timeout(2500)
        text = await pg.inner_text('#hCard')
        for w in ('Expiry dates', 'Main information', 'Monthly rate', 'LPO no', 'Make and model', 'Hired from'):
            if w not in text: bad.append('missing ' + w)
        if 'Maintenance' in text or 'service included' in text: bad.append('service text still there')
        await pg.evaluate(DB)
        for field, val, key in (('rate', '9500', 'p_rate'), ('lpo', 'L-2', 'p_lpo')):
            await pg.click('#hCard .rfact > button'); await pg.click('[data-hterm="%s"]' % field)
            await pg.fill('#htV', val); await pg.click('#htOk'); await pg.wait_for_timeout(500)
            n, a = (await pg.evaluate('window.RPC'))[-1]
            want = {'p_rate': 9000, 'p_lpo': 'L-1', 'p_operator': 'Op', 'p_make_model': 'Made-up', 'p_year': 2014, 'p_supplier': 1, 'p_engine': 'E1'}
            want[key] = 9500 if key == 'p_rate' else 'L-2'
            diff = {k: a.get(k) for k in want if a.get(k) != want[k]}
            if n != 'edit_machine_details' or diff: bad.append((field, n, diff))
        await pg.click('#hCard .vbox a[data-h="firm"]'); await pg.wait_for_timeout(500)
        if 'hired/f/' not in pg.url: bad.append('supplier link')
        if errs: bad.append(errs[:2])
        await b.close()
    print('OK' if not bad else 'FAIL %s' % bad); sys.exit(1 if bad else 0)
asyncio.run(main())
