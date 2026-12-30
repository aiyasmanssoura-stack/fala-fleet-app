"""The new Trucks page (truckday.js): days, moves, day off, save, locked day, table, export, viewer. Made-up trucks and places only.
Run: python3 -m http.server 8123 & python3 tests/check_truckday.py menu-test/index.html [shots_dir]"""
import asyncio, json, os, re, sys, zipfile
from playwright.async_api import async_playwright
base = open('tests/stub_admin.js', encoding='utf8').read()
PL = json.loads(os.environ.get('TK_PLACES') or 'null') or [
    ['North Quarry', 'Quarry to Customer', 9, 25.30, 56.01], ['Rail Yard / Mix', 'Yard to Customers', 6, 24.82, 55.08], ['Site One', 'Internal Shifting', 5, 24.99, 55.22],
    ['Site Two / Part A', 'Internal Shifting', 2, 24.95, 55.15], ['Rent Road', '', 3, 25.40, 55.99], ['Garage', 'Maintenance', 1, None, None], ['Site Three', 'Digging', 3, 25.18, 55.35]]
EXTRA = """
{ const D=n=>{const t=new Date(Date.now()+4*3600e3-n*864e5);return t.toISOString().slice(0,10)}, PL=__PL__, tr=T.vehicles.filter(v=>['3XL Truck','Six Wheel'].includes(v.class||v.cls));
  const at=[];PL.forEach(p=>{for(let i=0;i<p[2];i++)at.push(p)});let id=5000;T.loc_days=[];
  T.sites=T.sites.concat(PL.filter(p=>!T.sites.some(s=>s.name===p[0].split(' / ')[0])).map((p,i)=>({id:900+i,name:p[0].split(' / ')[0],lat:p[3],lng:p[4]})));
  const st=p=>p[1]==='Maintenance'?'Maintenance':p[1]===''?'Rented Out':'Active';
  for(let n=40;n>=1;n--)tr.forEach((v,i)=>{let p=at[i];if(!p)return;if(i%3===0&&n>(i%19)+2)p=PL[(i+1)%3];const off=n===5;T.loc_days.push({id:id++,env:'live',day:D(n),vehicle_id:v.id,status:off?'Day OFF':st(p),place:off?null:p[0],activity:off?'Day OFF':(p[1]||null),note:st(p)==='Maintenance'?'Broken axle':null,driver_name:null,locked:true,saved_at:'x'})});
  T.loc_options=[...new Set(PL.map(p=>p[0]))].map((n,i)=>({id:i,kind:'place',name:n,active:true,sort:i})).concat(['Active','Maintenance','Service','Day OFF','Rented Out','Driver Issue','Inactive'].map((n,i)=>({id:50+i,kind:'status',name:n,active:true,sort:i})));
  T.loc_log=[];T.app_settings=[];window.__T=T;window.__calls=[];
  client.rpc=async(f,a)=>{window.__calls.push([f,a]);if(f==='loc_save'){let ad=0,ch=0;for(const r of a.p_rows){const ex=T.loc_days.find(x=>x.day===a.p_day&&x.vehicle_id===r.vehicle_id),n=x=>x||null;if(!r.status)return{data:null,error:{message:'Choose a status'}};
      if(ex){if(ex.status===r.status&&n(ex.place)===n(r.place)&&n(ex.activity)===n(r.activity)&&n(ex.note)===n(r.note))continue;if(ex.locked){if(!a.p_note)return{data:null,error:{message:'Write a note: why are you changing a saved day?'}};T.loc_log.push({env:'live',day:a.p_day,at:'s'+window.__calls.length})}Object.assign(ex,{saved_at:'s'+window.__calls.length,status:r.status,place:n(r.place),activity:n(r.activity),note:n(r.note)});ch++}
      else{T.loc_days.push({id:id++,env:'live',day:a.p_day,vehicle_id:r.vehicle_id,status:r.status,place:n(r.place),activity:n(r.activity),note:n(r.note),driver_name:null,locked:false,saved_at:'s'+window.__calls.length});ad++}}return{data:{added:ad,changed:ch},error:null}}
    if(f==='loc_lock'){T.loc_days.forEach(x=>{if(x.day===a.p_day)x.locked=true});return{data:{},error:null}}return{data:null,error:null}}; }
window.supabase={createClient:()=>client};"""
stub = base.replace('window.supabase={createClient:()=>client};', EXTRA.replace('__PL__', json.dumps(PL)))
stub = stub.replace("eq(c,v){rows=rows.filter(r=>r[c]===v);return b}", "eq(c,v){rows=rows.filter(r=>r[c]===v);return b}")
shots = sys.argv[2] if len(sys.argv) > 2 else ''
bad = []
def ok(name, got, want=True):
    good = got == want; print('ok  ' if good else 'BAD ', name, '' if good else f'got {got!r} want {want!r}')
    if not good: bad.append(name)
async def page(b, w, h, st=stub):
    c = await b.new_context(viewport={'width': w, 'height': h}, accept_downloads=True); pg = await c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e)))
    await pg.route(re.compile('supabase-js'), lambda r: r.fulfill(body=st, content_type='application/javascript'))
    await pg.route(re.compile(r'fonts\.|maps\.google'), lambda r: r.abort())
    await pg.goto(f'http://localhost:8123/{sys.argv[1]}#map'); await pg.wait_for_timeout(3500); return pg, er
R = "document.getElementById('tkHost').shadowRoot"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h, n in ((1440, 860, 'd'), (1366, 660, 'l'), (390, 800, 'p')):
            pg, er = await page(b, w, h); ev = pg.evaluate; say = lambda: ev(R + ".getElementById('say').textContent"); print('==', n)
            sh = lambda k: pg.screenshot(path=f'{shots}/r{n}{k}.png') if shots else asyncio.sleep(0)
            H = pg.locator('#tkHost'); q = lambda s, **k: H.locator(s, **k)
            await sh(1); total = await ev("__T.vehicles.filter(v=>['3XL Truck','Six Wheel'].includes(v.class)&&v.fleet_status!=='Out of fleet').length")
            ok('no sideways scroll', await ev('document.documentElement.scrollWidth-innerWidth'), 0); ok('bar fits', await ev(f"(()=>{{const x={R}.getElementById('bar');return x.scrollWidth-x.clientWidth}})()"), 0)
            ok('old page hidden', await pg.locator('#dayBoard').is_visible(), False); ok('gold cards', await q('.gold').count() + await q('.pin .st:visible').count() > 0)
            await q('#save').click(); ok('save waits for the check', 'still to check' in await say())
            await q('#db').click(); await sh(2); ok('calendar days', await q('#cal .cg button').count() > 27); await q('#db').click()
            # drag the first card to another place on the map
            card = q('.box .card').first; num = await card.locator('.no').inner_text(); bx = await card.bounding_box(); pin = q('.pin:not(.on)').first; name = await pin.locator('.nm').inner_text() if n != 'p' else ''
            pb = await pin.bounding_box(); await pg.mouse.move(bx['x']+30, bx['y']+20); await pg.mouse.down(); await pg.mouse.move(bx['x']+50, bx['y']+35); await pg.mouse.move(pb['x']+pb['width']/2, pb['y']+pb['height']/2, steps=6); await sh(3); await pg.mouse.up(); await pg.wait_for_timeout(500)
            if await q('#veil').is_visible(): await q('#menu .it').first.click()
            ok('card moved', num in await say()); ok('one draft', await ev('Object.keys(LOCAPI.S.draft).length'), 1); await q('#undo').click(); ok('undo clears it', await ev('Object.keys(LOCAPI.S.draft).length'), 0)
            await ev(f"{R}.getElementById('off').onclick()"); boxes = await q('#menu label input').count(); await q('#menu label input').first.check(); await q('#menu .go').click(); await pg.wait_for_timeout(200); await sh(4); off = await ev("Object.values(LOCAPI.S.draft).filter(r=>r.status==='Day OFF').length"); ok('day off drafts', off > 0)
            for _ in range(30):
                if await q('#save.go').count(): break
                while await q('.yes').count(): await q('.yes').first.click()
                await q('.box footer button').first.click()
            await q('#save').click(); await pg.wait_for_timeout(700); ok('saved', 'saved and locked' in await say()); today = await ev('LOCAPI.todayD()')
            rows = await ev("__T.loc_days.filter(r=>r.day===LOCAPI.todayD())"); ok('all trucks saved', len(rows), await ev(f"(()=>{{let x=0;Object.values(APPDATA.F.vehicles).forEach(v=>{{if(['3XL Truck','Six Wheel'].includes(v.cls)&&v.fleet!=='Out of fleet'&&__T.loc_days.some(r=>r.vehicle_id===v._id&&r.day<LOCAPI.todayD()))x++}});return x}})()"))
            ok('day off saved like before', all(r['place'] is None and r['activity'] == 'Day OFF' for r in rows if r['status'] == 'Day OFF')); ok('off trucks', sum(r['status'] == 'Day OFF' for r in rows), off)
            ok('rented out kept word for word', all(r['activity'] is None for r in rows if r['status'] == 'Rented Out')); ok('project kept in the place', any(' / ' in (r['place'] or '') for r in rows) or any(r['status'] == 'Day OFF' for r in rows))
            # table edit on the locked day, with a reason
            if n == 'p': await q('#more').click(); await q('#menu .it', has_text='Table').click()
            else: await q('#vt').click()
            await pg.wait_for_timeout(200); await q('#tbl tbody tr').first.locator('button').click(); i = q('#menu input'); await i.nth(0).fill('New Place'); await i.nth(1).fill('Part B'); await i.nth(2).fill('Digging'); await i.nth(3).fill('Test note'); await sh(5); await q('#menu .go').click(); await pg.wait_for_timeout(200); await sh(6)
            d = list((await ev('LOCAPI.S.draft')).values()); ok('table edit', [(d[0][k]) for k in ('status', 'place', 'activity', 'note')], ['Active', 'New Place / Part B', 'Digging', 'Test note'])
            await q('#save').click(); ok('asks why', 'already saved' in await q('#menu h3').inner_text()); await q('#menu input').fill('Correction'); await q('#menu form button').click(); await pg.wait_for_timeout(700); ok('version 2', 'version 2' in await say(), True)
            await ev(f"{R}.getElementById('xl').onclick()"); await pg.wait_for_timeout(300); fn = await q('.fn').inner_text(); await sh(7); ok('file name', bool(re.search(r'_Truck-Tracker_\d{6}_V2\.xlsx$', fn)), True); print('    ', fn)
            async with pg.expect_download() as dl: await q('.xp .go').click()
            f = await (await dl.value).path(); x = zipfile.ZipFile(f).read('xl/worksheets/sheet1.xml').decode(); ok('excel title', 'FALA TRUCKS LOCATIONS' in x); ok('only the four statuses', not re.search(r'>(Maintenance|Day OFF)</t></is></c><c r="H', x))
            await ev(f"{R}.getElementById('xl').onclick()"); await pg.wait_for_timeout(300); await q('.xp button', has_text='PDF').click()
            async with pg.expect_download() as dl: await q('.xp .go').click()
            ok('pdf', open(await (await dl.value).path(), 'rb').read(4), b'%PDF')
            # flipped cards are reset when the location is closed and opened again
            await ev(f"{R}.getElementById('vm').onclick()"); c = q('.box .card').first; await c.click(); await pg.wait_for_timeout(500); fl = await q('.card.flip').count(); loc = await q('.box').first.get_attribute('data-l')
            await q('.box .x').first.click(); await pg.wait_for_timeout(200); await q(f'.pin[data-l="{loc}"]').click(); await pg.wait_for_timeout(300); ok('cards reset on open', [fl, await q('.card.flip').count(), await q('.box .card').count() > 0], [1, 0, True])
            # another day and back
            # rename a location on the saved day: this day only, older days keep the old name
            pl = PL[2][0]; n0 = await ev("n=>__T.loc_days.filter(r=>r.place===n&&r.day<LOCAPI.todayD()).length", pl); cnt = await ev(f"n=>__T.loc_days.filter(r=>r.day===LOCAPI.todayD()&&r.place===n).length", PL[0][0]); src = PL[0]
            await q('#oth').click(); await sh('b'); row = q('#menu tbody tr', has_text=src[0].split(' / ')[0]).filter(has_text=src[1]).first; await row.get_by_text('Edit').click(); await sh('c'); await q('#menu input').nth(0).fill('Renamed Site'); await q('#menu input').nth(2).fill('New Task'); await q('#menu .go').click(); await pg.wait_for_timeout(200)
            dr = [d for d in (await ev('LOCAPI.S.draft')).values() if d['place'] == 'Renamed Site']; ok('rename drafts', [len(dr) > 0, all(d['activity'] == 'New Task' for d in dr)], [True, True])
            await q('#undo').click(); await pg.wait_for_timeout(200); ok('one undo takes it all back', await ev('Object.keys(LOCAPI.S.draft).length'), 0)
            await q('#oth').click(); await q('#menu tbody tr', has_text=src[0].split(' / ')[0]).filter(has_text=src[1]).first.get_by_text('Edit').click(); await q('#menu input').nth(0).fill('Renamed Site'); await q('#menu .go').click(); await q('#save').click(); await q('#menu input').fill('New name'); await q('#menu form button').click(); await pg.wait_for_timeout(800)
            ok('renamed on this day', await ev("__T.loc_days.filter(r=>r.place==='Renamed Site').every(r=>r.day===LOCAPI.todayD()&&r.activity)&&__T.loc_days.some(r=>r.place==='Renamed Site')")); ok('old days keep the name', await ev("n=>__T.loc_days.filter(r=>r.place===n&&r.day<LOCAPI.todayD()).length>0", src[0])); ok('old name gone from the map', await q('.dot,.pin', has_text=src[0].split(' / ')[0]).count(), 0); await sh('e')
            await q('#dp').click(); await pg.wait_for_timeout(700); ok('day before', await ev('LOCAPI.S.day') < today); ok('bar fits on an older day', await ev(f"(()=>{{const x={R}.getElementById('bar'),z={R}.getElementById('save').getBoundingClientRect();return x.scrollWidth-x.clientWidth<=0&&z.right<=innerWidth-5}})()")); await sh(8); await q('#dn').click(); await pg.wait_for_timeout(700)
            await ev(f"{R}.getElementById('again').onclick()"); await pg.wait_for_timeout(300); await sh(9); await q('#skip').click(); await pg.wait_for_timeout(300)
            if n != 'p':
                await q('#old').click(); await pg.wait_for_timeout(300); ok('old page back', await pg.locator('#dayBoard .dl-card').count() > 5); await sh('a'); await pg.locator('#tkNew').click(); await pg.wait_for_timeout(500); ok('new page back', await q('#map').is_visible())
                await q('#find').press_sequentially('9'); ok('typing stays in the box', await q('#find').input_value(), '9')
            await ev('LOCAPI.S.busy=true;TRK.sync()'); await pg.wait_for_timeout(700); ok('loading truck', await q('#load .ldmk').is_visible()); await sh('w'); await ev('LOCAPI.S.busy=false;TRK.sync()'); ok('loading goes away', await q('#load').is_visible(), False)
            ok('no errors', er, []); await pg.context.close()
        pg, er = await page(b, 1300, 800, stub.replace("app_users:[{id:'u',role:'admin'}]", "app_users:[{id:'u',role:'viewer'}]")); H = pg.locator('#tkHost')
        ok('viewer cannot save', await H.locator('#save').is_visible(), False); ok('viewer has no tools', await H.locator('#tools').is_visible(), False); ok('viewer errors', er, [])
        if shots: await pg.screenshot(path=f'{shots}/rv.png')
        await b.close()
    print('OK' if not bad else 'FAIL ' + ', '.join(bad)); sys.exit(1 if bad else 0)
asyncio.run(main())
