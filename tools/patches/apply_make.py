"""1 Dec 2026: Make column (short manufacturer name) after Type on every vehicle list."""
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read(); n0 = s
def rep(old, new, cnt=1):
    global s
    c = s.count(old)
    if c != cnt: raise SystemExit(f'expected {cnt} got {c}: {old[:70]!r}')
    s = s.replace(old, new)

HELPER = r'''/* Make (1 Dec 2026): the short manufacturer name from "Make and model" - UD, Volvo, Sitrak, Mercedes, JAC ... */
window.makeOf = function(mm){ const w = String(mm||'').trim().split(/\s+/)[0]; if(!w) return ''; const u = w.toUpperCase();
  const M = {SINOTRUCK:'Sitrak', SINOTRUK:'Sitrak', SITRAK:'Sitrak', TRAILER:'Local', 'MERCEDES-BENZ':'Mercedes', BENZ:'Mercedes'};
  if(M[u]) return M[u]; if(u.length <= 3) return u; return u[0] + u.slice(1).toLowerCase(); };
window.makeTd = function(mm, cls){ const m = window.makeOf(mm); return '<td' + (cls?' class="'+cls+'"':'') + '>' + (m ? m.replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])) : '<span class="dash">—</span>') + '</td>'; };
'''
rep('/* icons used by the list switches, gear and People list', HELPER + '/* icons used by the list switches, gear and People list')

# Fleet list
rep('<thead><tr><th>Plate</th><th>Type</th><th>Code</th><th>Site</th>', '<thead><tr><th>Plate</th><th>Type</th><th>Make</th><th>Code</th><th>Site</th>')
rep('''        <td>${esc(v.type)}</td>
        <td class="sm">${code?esc(v.code):'<span class="dash">—</span>'}</td>''',
    '''        <td>${esc(v.type)}</td>
        ${makeTd(v.model)}
        <td class="sm">${code?esc(v.code):'<span class="dash">—</span>'}</td>''')
rep('''}).join('') : `<tr><td colspan="7" class="sm" style="text-align:center;padding:22px">
      Nothing matches that.''', '''}).join('') : `<tr><td colspan="8" class="sm" style="text-align:center;padding:22px">
      Nothing matches that.''')

# Map place tables
rep('const HEAD = `<thead><tr><th>Plate</th><th>Type</th><th>Driver / operator</th>', 'const HEAD = `<thead><tr><th>Plate</th><th>Type</th><th>Make</th><th>Driver / operator</th>')
rep('''      <td>${esc(v.type)}</td>
      <td>${v.driver?esc(v.driver):'<span class="sm">no driver on the lease</span>'}</td>''',
    '''      <td>${esc(v.type)}</td>
      ${makeTd(v.model)}
      <td>${v.driver?esc(v.driver):'<span class="sm">no driver on the lease</span>'}</td>''')
rep('''      <td>${esc(v.type)}${code?` <span class="sm">${esc(v.code)}</span>`:''}</td>
      <td>${kid?''', '''      <td>${esc(v.type)}${code?` <span class="sm">${esc(v.code)}</span>`:''}</td>
      ${makeTd(v.model)}
      <td>${kid?''')
rep("    plate: m.plate, cls: m.cls, type: m.type, code: '',", "    plate: m.plate, cls: m.cls, type: m.type, code: '', model: m.make || '',")

# Hired In list by project / supplier
rep('''        <thead><tr><th>Plate</th><th>Type</th><th>${midHead}</th>''', '''        <thead><tr><th>Plate</th><th>Type</th><th>Make</th><th>${midHead}</th>''')
rep('''      <td>${esc(m.type)}</td>
      <td>${esc(midOf(m))}</td>''', '''      <td>${esc(m.type)}</td>
      ${makeTd(m.make)}
      <td>${esc(midOf(m))}</td>''')

# Lists pages: Make after Type on every list that has Type second
rep('''    let lastPart = null, html = L.custom ? L.render() : '';''',
    '''    let lastPart = null, html = L.custom ? L.render() : '';
    const mk = !L.custom && L.cols[1] === 'Type', cols = mk ? [...L.cols.slice(0,2), 'Make', ...L.cols.slice(2)] : L.cols;
    const rowOf = v => { const r = L.row(v); if(mk) r.splice(2, 0, makeTd(v.model).slice(4, -5)); return r; };''')
rep('''${L.cols.map(c=>`<th>${esc(c)}</th>`).join('')}</tr></thead>
        <tbody>${g.vs.map((v,i)=>`<tr><td class="n sm">${i+1}</td>${L.row(v).map(''',
    '''${cols.map(c=>`<th>${esc(c)}</th>`).join('')}</tr></thead>
        <tbody>${g.vs.map((v,i)=>`<tr><td class="n sm">${i+1}</td>${rowOf(v).map(''')

# keep his hidden-column choices: a table that gained Make reads the choice saved before
rep('''  const getHidden = k => { try{ const a = JSON.parse(localStorage.getItem('fala.cols.'+k)); return Array.isArray(a)?a:[]; }catch(e){ return []; } };''',
    '''  const getHidden = k => { try{ let raw = localStorage.getItem('fala.cols.'+k);
      if(raw == null && k.includes('¦Make')) raw = localStorage.getItem('fala.cols.'+k.replace('¦Make',''));
      const a = JSON.parse(raw); return Array.isArray(a)?a:[]; }catch(e){ return []; } };''')
open(p, 'w', encoding='utf-8').write(s); print('ok', p, len(s)-len(n0))
