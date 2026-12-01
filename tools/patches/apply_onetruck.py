"""1 Dec 2026: Change driver warns when the chosen person is on another vehicle (not a car) and updates that card after saving."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    c = s.count(old)
    if c != 1: raise SystemExit(f'expected 1 got {c}: {old[:70]!r}')
    s = s.replace(old, new)
rep("""${people.map(p => `<option value="${p.id}">${esc(p.passport_name)}${p.role ? ' — ' + esc(p.role) : ''}</option>`).join('')}</select></div>""",
    """${people.map(p => `<option value="${p.id}">${esc(p.passport_name)}${p.role ? ' — ' + esc(p.role) : ''}</option>`).join('')}</select>
        <div id="chgWarn" class="sm" hidden style="margin-top:8px;background:#fdf3d6;border:1px solid #f0d58a;color:#6b4e00;border-radius:8px;padding:9px 12px"></div></div>""")
rep("""    document.getElementById('chgP').focus();
    document.getElementById('chgOk').onclick = async () => {""",
    """    /* one truck at a time (1 Dec 2026): the person chosen is taken off any other vehicle he is on, cars excluded */
    const onOther = name => Object.values(V).filter(w => w !== v && w.driver === name && w.cls !== 'Car / Light Vehicle');
    const pEl = document.getElementById('chgP'), wEl = document.getElementById('chgWarn');
    pEl.addEventListener('change', () => { const pp = people.find(x => String(x.id) === pEl.value); const o = pp ? onOther(pp.passport_name) : [];
      wEl.hidden = !o.length; if(o.length) wEl.textContent = `${pp.passport_name} is on ${o.map(w => w.plate).join(', ')} now. He will be taken off it, with his last day the day before the start date.`; });
    pEl.focus();
    document.getElementById('chgOk').onclick = async () => {""")
rep("""      v.driver = data.new || ''; v.dsince = data.new ? sEl.value : '';""",
    """      const moved = (data.moved_from || []);
      moved.forEach(pl => { const w = V[pl]; if(w && w.driver === data.new){ w.drvlog = (w.drvlog || []).concat([{ n: w.driver, f: w.dsince || null, t: ISO_BEFORE(sEl.value), note: 'moved to ' + plate }]); w.driver = ''; w.dsince = ''; } });
      v.driver = data.new || ''; v.dsince = data.new ? sEl.value : '';""")
rep("""        n.textContent = data.new ? `Saved. ${data.new} is now on ${plate}.` : `Saved. ${plate} has no driver from us from ${fmt.format(parse(sEl.value))}.`;""",
    """        n.textContent = data.new ? `Saved. ${data.new} is now on ${plate}.` : `Saved. ${plate} has no driver from us from ${fmt.format(parse(sEl.value))}.`;
        if(moved.length) n.textContent += ` He was taken off ${moved.join(', ')}, which has no driver now.`;""")
open(p, 'w', encoding='utf-8').write(s); print('ok', p)
