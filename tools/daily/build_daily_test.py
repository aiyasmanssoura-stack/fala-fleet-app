"""Builds the TEST copy of the app with the Daily locations page: daily-test/index.html (+ the files it needs).
Run from the repo root:  python3 tools/daily/build_daily_test.py
Does not touch index.html or next/index.html."""
import os, re, shutil, sys
root = os.getcwd(); out = os.path.join(root, 'daily-test')
src = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
js = open(os.path.join(root, 'tools/daily/daily.js'), encoding='utf-8').read()
assert '</script' not in js

CSS = """
#pgDaily .dl-test{background:#fff3cd;color:#664d03;border:1px solid #f1d98b;border-radius:10px;padding:9px 14px;font-size:13px;margin:0 0 14px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
#pgDaily .dl-bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:0 0 10px}
#pgDaily .dl-sp{flex:1}
#pgDaily .dl-b,#pgDaily .dl-p{font:inherit;font-size:12.5px;font-weight:600;border:1px solid var(--ring);background:var(--surface);color:var(--ink);border-radius:8px;padding:5px 12px;cursor:pointer}
#pgDaily .dl-b:hover,#pgDaily .dl-p:hover{border-color:var(--brand)}
#pgDaily .dl-b[disabled],#pgDaily .dl-p[disabled]{opacity:.45;cursor:default}
#pgDaily .dl-p.on{background:var(--brand);color:#fff;border-color:var(--brand)}
#pgDaily input[type=date],#pgDaily .dl-add input,#pgDaily .dl-note input{font:inherit;font-size:12.5px;border:1px solid var(--ring);background:var(--surface);color:var(--ink);border-radius:8px;padding:5px 9px}
#pgDaily .dl-tag{font-size:12px;font-weight:600;padding:3px 10px;border-radius:99px;background:var(--panel-2,#eef0f4);color:var(--ink2)}
#pgDaily .dl-tag.ok{background:#e6f4ec;color:#1d6b3f}#pgDaily .dl-tag.warn{background:#fff3cd;color:#664d03}
#pgDaily .dl-sm{font-size:11px;color:var(--muted);font-weight:400}
#pgDaily .dl-msg{border-radius:10px;padding:9px 14px;font-size:13px;margin:0 0 10px}
#pgDaily .dl-msg.ok{background:#e6f4ec;color:#1d6b3f;border:1px solid #b9dfc8}
#pgDaily .dl-msg.warn{background:#fff3cd;color:#664d03;border:1px solid #f1d98b}
#pgDaily .dl-msg.bad{background:#fdecea;color:#8a1c14;border:1px solid #f3c1bc}
#pgDaily .dl-note{display:flex;gap:10px;align-items:center;flex-wrap:wrap;background:#fff3cd;color:#664d03;border-radius:10px;padding:9px 14px;font-size:13px;margin:0 0 10px}
#pgDaily .dl-note input{flex:1;min-width:220px}
#pgDaily .dl-t td,#pgDaily .dl-t th{padding:4px 8px;white-space:nowrap}
#pgDaily .dl-t td.c{text-align:center;color:var(--muted)}#pgDaily .dl-t td.l{text-align:left}
#pgDaily .dl-t td.pl{font-weight:700}#pgDaily .dl-t td.pl a{color:inherit;text-decoration:none}
#pgDaily .dl-t select,#pgDaily .dl-t input{font:inherit;font-size:12px;border:1px solid transparent;background:transparent;color:var(--ink);border-radius:6px;padding:3px 4px;max-width:210px}
#pgDaily .dl-t select:hover,#pgDaily .dl-t input:hover:not([disabled]){border-color:var(--ring)}
#pgDaily .dl-t select[disabled],#pgDaily .dl-t input[disabled]{opacity:1;color:var(--ink)}
#pgDaily .dl-t tr.dirty td{background:rgba(248,199,18,.14)}
#pgDaily .dl-lk{font-size:10.5px;color:var(--muted);border:1px solid var(--ring);border-radius:99px;padding:0 7px}
#pgDaily .dl-add{display:flex;gap:8px;align-items:center;margin:10px 0 0;font-size:12.5px}
#pgDaily .dl-map{border:1px solid var(--ring);border-radius:12px;background:var(--surface);padding:6px;color:var(--ink2)}
#pgDaily .dl-off{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:8px 0;font-size:12px;color:var(--muted)}
#pgDaily .dl-chip{display:inline-flex;gap:5px;align-items:center;border:1px solid var(--ring);border-radius:99px;padding:2px 10px;color:var(--ink);cursor:pointer;background:var(--surface)}
#pgDaily .dl-chip i,#pgDaily .dl-lg i{display:inline-block;width:10px;height:10px;border-radius:2px}
#pgDaily .dl-sel{margin:8px 0;font-size:12.5px;line-height:1.9}#pgDaily .dl-sel a{color:var(--brand);font-weight:600;text-decoration:none}
#pgDaily .dl-cal{border-collapse:separate;border-spacing:0;font-size:10px;table-layout:fixed;min-width:760px}
#pgDaily .dl-cal th,#pgDaily .dl-cal td{border:1px solid var(--ring);border-width:0 1px 1px 0;padding:0;height:17px;text-align:center}
#pgDaily .dl-cal th{background:var(--panel-2,#eef0f4);font-weight:500;color:var(--ink2);height:18px}
#pgDaily .dl-cal th.mo{height:14px;font-size:9.5px;border-bottom:0;text-align:left;padding-left:2px;background:var(--surface)}
#pgDaily .dl-cal .nm{width:92px;text-align:left;padding:0 6px;font-size:11px;font-weight:600;white-space:nowrap;position:sticky;left:0;background:var(--surface);z-index:1}
#pgDaily .dl-cal .nm a{color:inherit;text-decoration:none}
#pgDaily .dl-cal th.today{background:#F8C712;color:#253A89;font-weight:700}
#pgDaily .dl-cal th.pick{outline:2px solid var(--brand);outline-offset:-2px}
#pgDaily .dl-cal td.today{box-shadow:inset 2px 0 0 #F8C712,inset -2px 0 0 #F8C712}
#pgDaily .dl-cal td[data-day]{cursor:pointer}
#pgDaily .dl-lg{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin:8px 0 0;font-size:11.5px;color:var(--ink2)}
#pgDaily .dl-lg span{display:inline-flex;gap:5px;align-items:center}
"""

TAB = """
    <button role="tab" id="tabDaily" aria-selected="false" aria-controls="pgDaily">
      <svg viewBox="0 0 17 17" fill="none" stroke="currentColor" stroke-width="1.5"
        stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="13" height="12" rx="2"/><path d="M2 7h13M6 1.5v3M11 1.5v3M5.5 10h2M9.5 10h2"/></svg>
      Daily <span class="cnt">TEST</span></button>"""
SECTION = '<section id="pgDaily" role="tabpanel" hidden><div id="dailyBody"></div></section>\n\n'

def rep(s, a, b, count=1):
    n = s.count(a)
    if n != count: sys.exit('anchor found %d times (wanted %d): %s' % (n, count, a[:70]))
    return s.replace(a, b)

s = src
s = rep(s, '<title>FALA Fleet Registry</title>', '<title>FALA Fleet Registry (TEST: daily locations)</title>')
s = rep(s, '#pgRenew a.rlink:hover{text-decoration:underline}\n</style>', '#pgRenew a.rlink:hover{text-decoration:underline}\n' + CSS + '</style>')
s = rep(s, 'Map <span class="cnt" id="cntMap"></span></button>', 'Map <span class="cnt" id="cntMap"></span></button>' + TAB)
s = rep(s, '<section id="pgPeople" role="tabpanel" hidden>', SECTION + '<section id="pgPeople" role="tabpanel" hidden>')
s = rep(s, "el('cntRenew').textContent = renewFlagged;", js + "\nel('cntRenew').textContent = renewFlagged;")
s = rep(s, "lists:['tabLists','pgLists'], home:", "daily:['tabDaily','pgDaily'], lists:['tabLists','pgLists'], home:")
s = rep(s, "  if(h === 'lists' || h.startsWith('lists/')){", "  if(h === 'daily' || h.startsWith('daily/')){ show('daily', false); openDaily(h.slice(6)); return; }\n  if(h === 'lists' || h.startsWith('lists/')){")
s = rep(s, "el('tabLists').onclick = ", "el('tabDaily').onclick = ()=>{ location.hash='#daily'; show('daily', true); openDaily(''); };\nel('tabLists').onclick = ")

os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)
for f in ['geo.js', 'icons.js', 'appdata.js', 'xlexport.js', 'xlsx.js', 'icon-32.png', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png', 'manifest.webmanifest']:
    shutil.copy(os.path.join(root, f), os.path.join(out, f))
shutil.copy(os.path.join(root, 'tools/daily/xlloc.js'), os.path.join(out, 'xlloc.js'))
shutil.copytree(os.path.join(root, 'assets'), os.path.join(out, 'assets'), dirs_exist_ok=True)
print('built', out, len(s))
