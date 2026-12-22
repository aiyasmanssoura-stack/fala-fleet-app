"""Shared by the small UI tests: stub database only, no real data here."""
import re
def plate(stub, vid=1):
    return re.search(r"V\(%d,'([^']+)'" % vid, stub).group(1).replace(' ', '%20')
async def open_card(browser, stub, page_file, vid=1):
    pg = await browser.new_page(viewport={'width': 1300, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route(re.compile('supabase-js'), (lambda body: (lambda r: r.fulfill(body=body, content_type='application/javascript')))(stub))
    await pg.route(re.compile(r'fonts\.|maps\.google'), lambda r: r.abort())
    await pg.goto(f'http://localhost:8123/{page_file}#v/{plate(stub, vid)}'); await pg.wait_for_timeout(3000)
    return pg, errs
