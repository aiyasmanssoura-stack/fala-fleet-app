# Tests for the Fleet app (stub database)

These scripts check a page of the app without the real database and without a sign-in.
They are for the check BEFORE a publish. the owner still tests the test copy on the real data.

- `stub_admin.js`  fake Supabase, signed in as Admin (small made-up fleet)
- `stub_viewer.js` same, signed in as a viewer (with a saved_at date)
- `check_page.py`  opens a page at 1300 px and 390 px, clicks every menu tab, checks errors and sideways scrolling
- `check_pages.py` checks the Map, the Renewals page, every sub page, the Hired in switch and one Excel download
- `check_people_docs.py` checks that a Left person is not chased for documents, and the "Other documents" tick in Add person and Edit details
- `check_card.py <page> [shots_dir]` checks the vehicle card tabs (admin and viewer); `check_sold.py` checks the Sold flow
- `check_truckday.py <page> [shots_dir]` the new Trucks page (`menu-test/truckday.js`): moves, day off, save, locked day, table, export, viewer. For a publish, copy `truckday.js`, `xlloc.js`, `assets/card-3xl.png` and `assets/card-six.png` to the root too (the script only takes index.html and appdata.js)
- `check_edit_windows.py <page>` the three Edit windows on the Papers tab; `check_gps.py <page>` the GPS box by user level
- `../tools/reports/fines_by_month_paid.py rows.txt` makes the "Driver fines by month paid.xlsx" (rows come from the database, never stored in the repo)

Run (from the repo root; needs `pip install playwright` and `playwright install chromium`):

    python3 -m http.server 8123 &
    python3 tests/check_page.py menu-test/index.html
    python3 tests/check_page.py index.html viewer
    pkill -f "http.server 8123"

Good result: `errs []` and the two scroll numbers equal.
The page JS also has to parse: take the text of `<script type="text/plain" id="pagejs">` and run it through `new Function(...)` in node.

## Publish steps (only after the owner names the action, e.g. "publish")
0. A change is only visible to him on the test copy after `git push` of `menu-test/`. Building it on the workspace is not enough: push, wait for the Pages deploy, then tell him.
1. Work in `menu-test/index.html` (the red TEST copy); push it; the owner tests it.
2. SELECTIVE publish (since Dec 2026 the Projects pages stay test-only, so never `cp` the whole test file):
   `L=$(git log --format=%h --grep='^Publish' -1)`
   `git diff $L HEAD -- menu-test/index.html menu-test/appdata.js | sed 's#menu-test/##g' > /tmp/patch`
   `git apply --check /tmp/patch && git apply /tmp/patch`, then `grep -c pgProjects index.html` must be 0.
   If he ever approves Projects pages for live, go back to copying the two files.
3. Run `check_page.py index.html`, `check_pages.py index.html`, `check_people_docs.py index.html`; page JS and `node --check appdata.js` must parse.
4. `git add`, `git commit -m "Publish: ..."`, `git push origin main`. Never force-push.
5. GitHub Pages takes 1-2 minutes (sometimes 5); browsers cache about 10 minutes (Ctrl+F5).
   `sleep 70; gh run list --limit 2` must show success (the cloud shell cannot open github.io).
