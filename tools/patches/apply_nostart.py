"""1 Dec 2026: Admin may leave the start date empty in Change driver."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    c = s.count(old)
    if c != 1: raise SystemExit(f'expected 1 got {c}: {old[:70]!r}')
    s = s.replace(old, new)
rep("""margin-bottom:5px">Starts on</label>""", """margin-bottom:5px">Starts on${(window.MYROLE||'') === 'admin' ? ' <span class="sm" style="font-weight:400">(leave empty if not known)</span>' : ''}</label>""")
rep("""      if(!pid){ err.textContent = 'Choose the new ' + word + '.'; return; }
      if(!sEl.value){ err.textContent = 'Choose the start date.'; return; }""",
    """      if(!pid){ err.textContent = 'Choose the new ' + word + '.'; return; }
      if(!sEl.value && (window.MYROLE||'') !== 'admin'){ err.textContent = 'Choose the start date.'; return; }""")
rep("""p_new: pid === 'none' ? null : +pid, p_start: sEl.value,""", """p_new: pid === 'none' ? null : +pid, p_start: sEl.value || null,""")
rep("""t: ISO_BEFORE(sEl.value), note: 'moved to ' + plate""", """t: sEl.value ? ISO_BEFORE(sEl.value) : null, note: 'moved to ' + plate""")
rep("""      v.driver = data.new || ''; v.dsince = data.new ? sEl.value : '';""", """      v.driver = data.new || ''; v.dsince = data.new ? (sEl.value || '') : '';""")
rep("""`Saved. ${plate} has no driver from us from ${fmt.format(parse(sEl.value))}.`;""", """`Saved. ${plate} has no driver from us${sEl.value ? ' from ' + fmt.format(parse(sEl.value)) : ''}.`;""")
open(p, 'w', encoding='utf-8').write(s); print('ok', p)
