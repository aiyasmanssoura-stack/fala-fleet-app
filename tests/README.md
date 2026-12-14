# Tests for the Fleet app (stub database)

These scripts check a page of the app without the real database and without a sign-in.
They are for the check BEFORE a publish. Aiyas still tests the test copy on the real data.

- `stub_admin.js`  fake Supabase, signed in as Admin (small made-up fleet)
- `stub_viewer.js` same, signed in as a viewer (with a saved_at date)
- `check_page.py`  opens a page at 1300 px and 390 px, clicks every menu tab, checks errors and sideways scrolling
- `check_pages.py` checks the Map, the Renewals page, every sub page, the Hired in switch and one Excel download

Run (from the repo root; needs `pip install playwright` and `playwright install chromium`):

    python3 -m http.server 8123 &
    python3 tests/check_page.py menu-test/index.html
    python3 tests/check_page.py index.html viewer
    pkill -f "http.server 8123"

Good result: `errs []` and the two scroll numbers equal.
The page JS also has to parse: take the text of `<script type="text/plain" id="pagejs">` and run it through `new Function(...)` in node.

## Publish steps (only after Aiyas names the action, e.g. "publish")
1. Work in `menu-test/index.html` (the red TEST copy); push it; Aiyas tests it.
2. On "publish": `cp menu-test/index.html index.html` and `cp menu-test/appdata.js appdata.js` (plus any new files in assets/).
3. Run `check_page.py index.html` and `check_pages.py index.html`, and confirm the LIVE label, `errs []`, equal widths.
4. `git add`, `git commit`, `git push origin main`. Never force-push.
5. GitHub Pages takes 1-2 minutes (sometimes 5); browsers cache about 10 minutes (Ctrl+F5).
   Check the served file (status and size) before asking him to look.
