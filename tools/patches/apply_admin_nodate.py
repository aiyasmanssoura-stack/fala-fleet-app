import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
R = [
 ("if(!sEl.value){ err.textContent = 'Choose the arrival date.'; return; }",
  "if(!sEl.value && (window.MYROLE||'') !== 'admin'){ err.textContent = 'Choose the arrival date.'; return; }"),
 ("p_new: +sel.value, p_start: sEl.value,", "p_new: +sel.value, p_start: sEl.value || null,"),
 ("v._yard = data.new; v.site = data.new; v.since = sEl.value;", "v._yard = data.new; v.site = data.new; v.since = sEl.value || null;"),
 ("style=\"${lab}\">Arrived on</label>", "style=\"${lab}\">Arrived on${(window.MYROLE||'') === 'admin' ? ' (leave empty if not known)' : ''}</label>"),
 ("if(!sEl.value){ err.textContent = 'Choose the start date.'; return; }\n      const tSel",
  "if(!sEl.value && (window.MYROLE||'') !== 'admin'){ err.textContent = 'Choose the start date.'; return; }\n      const tSel"),
 ("on <b>${esc(fmt.format(parse(sEl.value)))}</b> (its last day there)", "on <b>${sEl.value ? esc(fmt.format(parse(sEl.value))) : 'a date not known'}</b> (its last day there)"),
 ("endV = eEl && eEl.value ? eEl.value : null, startV = sEl.value;", "endV = eEl && eEl.value ? eEl.value : null, startV = sEl.value || null;"),
 ("style=\"${lab}\">Starts on</label>", "style=\"${lab}\">Starts on${(window.MYROLE||'') === 'admin' ? ' (leave empty if not known)' : ''}</label>"),
 ("f('pdLeftD','Last working day',", "f('pdLeftD','Last working day (empty if not known)',"),
 ("f('pdLvF','Leave from',", "f('pdLvF','Leave from (empty if not known)',"),
]
for a, b in R:
    n = s.count(a)
    if n != 1: sys.exit(f'{n} matches: {a[:60]}')
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s); print('ok', p)
