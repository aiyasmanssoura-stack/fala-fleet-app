"""GPS box on the vehicle card by user level. Run: python3 -m http.server 8123 & python3 tests/check_gps.py menu-test/index.html"""
import asyncio, sys
from playwright.async_api import async_playwright
from _common import open_card
base = open('tests/stub_viewer.js', encoding='utf8').read()
gps = ("gps_positions:[{vehicle_id:1,tracker_name:'T-1',status:'offline',parking:true,ignition:false,latitude:24.9,longitude:55.1,address:'X, Dubai',"
       "odometer_km:5,fix_time:'2026-12-19T11:45:00Z',synced_at:'2026-12-19T14:30:00Z'}],gps_odometer:[{vehicle_id:1,tracker_name:'T-1',odometer_km:5}],")
WANT = {'admin': (True, 1), 'editor': (True, 1), 'manager': (True, 1), 'viewer': (False, 0), 'amia_editor': (False, 0)}
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for role, want in WANT.items():
            stub = base.replace("const T={", "const T={" + gps).replace("role:'viewer'", "role:'%s'" % role)
            pg, errs = await open_card(b, stub, sys.argv[1])
            box = pg.locator('.gpsbox').first
            text = await box.inner_text() if await box.count() else ''
            got = ('24.90000' in text, await pg.locator('[data-gpsrefresh]').count())
            print(role, 'coords, refresh =', got, errs)
            if got != want or errs: bad.append(role)
            await pg.close()
        await b.close()
    print('OK' if not bad else 'FAIL ' + ', '.join(bad)); sys.exit(1 if bad else 0)
asyncio.run(main())
