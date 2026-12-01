"""1 Dec 2026: leave and trucks connected. A vehicle with no driver shows 'vacant since'; putting someone on leave / left frees his truck; Change driver marks people on leave."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    if c != cnt: raise SystemExit(f'expected {cnt} got {c}: {old[:80]!r}')
    s = s.replace(old, new)

HELP = """/* vacant truck (1 Dec 2026): no driver, and driver_since then holds the date it became vacant */
window.vacantTxt = function(v){ if(v.driver || !v.dsince) return ''; const d = new Date(v.dsince + 'T00:00:00'); return 'vacant since ' + d.toLocaleDateString('en-GB', {day:'numeric', month:'short'}); };
"""
rep('/* Make (1 Dec 2026): the short manufacturer name', HELP + '/* Make (1 Dec 2026): the short manufacturer name')

# Fleet list driver cell
rep("""        <td>${v.driver?esc(v.driver):(v.trailer
          ?`<span class="sm">pulled by ${esc(v.trailer)}</span>`:'<span class="dash">—</span>')}</td>""",
    """        <td>${v.driver?esc(v.driver):(v.trailer
          ?`<span class="sm">pulled by ${esc(v.trailer)}</span>`:vacantTxt(v)?`<span class="dash">no driver · ${vacantTxt(v)}</span>`:'<span class="dash">—</span>')}</td>""")
# Map tables
rep("""    if(!v.driver) return '<span class="dash">—</span>';
    const l = onLeave.get(v.driver);""",
    """    if(!v.driver) return window.vacantTxt && vacantTxt(v) ? `<span class="dash">no driver · ${vacantTxt(v)}</span>` : '<span class="dash">—</span>';
    const l = onLeave.get(v.driver);""")
rep("""      <td class="n">${kid?'<span class="dash">—</span>':since(v.dsince)}</td>""",
    """      <td class="n">${kid||!v.driver?'<span class="dash">—</span>':since(v.dsince)}</td>""")
# Card: Assignment and the kv box
rep("""? `<b>${esc(v.driver)}</b><div class="sm">${v.dsince ? 'since ' + fmt.format(parse(v.dsince)) + ' · ' + ago(v.dsince) + ' days' : 'start date not recorded'}</div>` : '<span class="dash">none</span>'}</div></div>`}""",
    """? `<b>${esc(v.driver)}</b><div class="sm">${v.dsince ? 'since ' + fmt.format(parse(v.dsince)) + ' · ' + ago(v.dsince) + ' days' : 'start date not recorded'}</div>` : v.dsince ? `<span class="dash">none</span><div class="sm">vacant since ${fmt.format(parse(v.dsince))} · ${ago(v.dsince)} days</div>` : '<span class="dash">none</span>'}</div></div>`}""")
rep("""        <div><div class="lbl">Driver since</div><div class="v">${v.dsince?fmt.format(parse(v.dsince))+` <span class="sm">· ${ago(v.dsince)}d</span>`:'<span class="dash">not recorded</span>'}</div></div>""",
    """        <div><div class="lbl">${v.driver||!v.dsince?'Driver since':'Vacant since'}</div><div class="v">${v.dsince?fmt.format(parse(v.dsince))+` <span class="sm">· ${ago(v.dsince)}d</span>`:'<span class="dash">not recorded</span>'}</div></div>""")
# Change driver dialog
rep("""? `On it now: <b>${esc(v.driver)}</b>${v.dsince ? ' since ' + fmt.format(parse(v.dsince)) : ''}` : `No ${word} on it now.`}</div>""",
    """? `On it now: <b>${esc(v.driver)}</b>${v.dsince ? ' since ' + fmt.format(parse(v.dsince)) : ''}` : `No ${word} on it now${v.dsince ? ' · vacant since ' + fmt.format(parse(v.dsince)) : ''}.`}</div>""")
rep("""${people.map(p => `<option value="${p.id}">${esc(p.passport_name)}${p.role ? ' — ' + esc(p.role) : ''}</option>`).join('')}</select>""",
    """${people.map(p => `<option value="${p.id}">${esc(p.passport_name)}${p.role ? ' — ' + esc(p.role) : ''}${/^on leave/i.test(p.status||'') ? ' (on leave)' : ''}</option>`).join('')}</select>""")
rep("""    pEl.addEventListener('change', () => { const pp = people.find(x => String(x.id) === pEl.value); const o = pp ? onOther(pp.passport_name) : [];
      wEl.hidden = !o.length; if(o.length) wEl.textContent = `${pp.passport_name} is on ${o.map(w => w.plate).join(', ')} now. He will be taken off it, with his last day the day before the start date.`; });""",
    """    pEl.addEventListener('change', () => { const pp = people.find(x => String(x.id) === pEl.value); const o = pp ? onOther(pp.passport_name) : [];
      const lv = pp && /^on leave/i.test(pp.status||'') ? `${pp.passport_name} is on leave${pp.leave_from ? ' since ' + fmt.format(parse(String(pp.leave_from).slice(0,10))) : ''}. ` : '';
      const mv = o.length ? `${pp.passport_name} is on ${o.map(w => w.plate).join(', ')} now. He will be taken off it, with his last day the day before the start date.` : '';
      wEl.hidden = !(lv || mv); wEl.textContent = lv + mv; });""")
rep("""      moved.forEach(pl => { const w = V[pl]; if(w && w.driver === data.new){ w.drvlog = (w.drvlog || []).concat([{ n: w.driver, f: w.dsince || null, t: sEl.value ? ISO_BEFORE(sEl.value) : null, note: 'moved to ' + plate }]); w.driver = ''; w.dsince = ''; } });
      v.driver = data.new || ''; v.dsince = data.new ? (sEl.value || '') : '';""",
    """      moved.forEach(pl => { const w = V[pl]; if(w && w.driver === data.new){ w.drvlog = (w.drvlog || []).concat([{ n: w.driver, f: w.dsince || null, t: sEl.value ? ISO_BEFORE(sEl.value) : null, note: 'moved to ' + plate }]); w.driver = ''; w.dsince = sEl.value || ''; } });
      v.driver = data.new || ''; v.dsince = sEl.value || '';""")
# Edit person: free his trucks on screen too and say so
rep("""      const { error } = await sb.rpc('edit_person_details', { p_person: p._id, p_status: s,""",
    """      const { data: pdRes, error } = await sb.rpc('edit_person_details', { p_person: p._id, p_status: s,""")
rep("""      if(s === 'On Leave'){ p['Leave from'] = $('pdLvF').value; p['Leave to'] = $('pdLvT').value; p['Leave note'] = $('pdLvN').value.trim(); }""",
    """      if(s === 'On Leave'){ p['Leave from'] = $('pdLvF').value; p['Leave to'] = $('pdLvT').value; p['Leave note'] = $('pdLvN').value.trim(); }
      const freed = (pdRes && pdRes.freed) || [], vacFrom = pdRes && pdRes.vacant_from ? String(pdRes.vacant_from).slice(0,10) : '';
      freed.forEach(pl => { const w = V[pl]; if(w && w.driver === name){ w.drvlog = (w.drvlog || []).concat([{ n: w.driver, f: w.dsince || null, t: vacFrom ? ISO_BEFORE(vacFrom) : null, note: s === 'Left' ? 'left the company' : 'on leave' }]); w.driver = ''; w.dsince = vacFrom; } });
      const ap = (window.APPPEOPLE || []).find(x => x.id === p._id); if(ap){ ap.status = s; if(s === 'On Leave') ap.leave_from = $('pdLvF').value; }""")
open(p, 'w', encoding='utf-8').write(s); print('ok', p)
s = open(p, encoding='utf-8').read()
old = """        host.insertBefore(n, host.firstChild); }
    };
  }
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-ped]');"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, """        if(freed.length) n.textContent += ` He was taken off ${freed.join(', ')}, which is vacant${vacFrom ? ' from ' + fmt.format(parse(vacFrom)) : ''}. Give it a new driver from the truck card.`;
        host.insertBefore(n, host.firstChild); }
    };
  }
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-ped]');""")
open(p, 'w', encoding='utf-8').write(s); print('ok2')
