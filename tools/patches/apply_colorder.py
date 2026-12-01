"""1 Dec 2026: arrange columns on every list table (gear menu: arrows + drag), order kept on this device."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    c = s.count(old)
    if c != 1: raise SystemExit(f'expected 1 got {c}: {old[:80]!r}')
    s = s.replace(old, new)

# CSS
rep(".colpop label{display:flex;gap:8px;align-items:center;cursor:pointer}",
    """.colpop label{display:flex;gap:8px;align-items:center;cursor:pointer}
/* arranging columns (1 Dec 2026): each row in the gear menu has a grip to drag and up / down arrows */
.colpop .corow{display:flex;align-items:center;gap:6px;border-radius:6px;padding:2px 2px}
.colpop .corow label{flex:1;min-width:0}
.colpop .corow.drag{opacity:.45}
.colpop .corow.over{background:var(--soft,#f1efe8)}
.colpop .grip{cursor:grab;color:var(--muted);font-size:13px;line-height:1;padding:2px 2px;user-select:none}
.colpop .cmv{border:1px solid var(--ring);background:transparent;color:inherit;border-radius:5px;width:24px;height:24px;line-height:1;padding:0;cursor:pointer;font-size:12px}
.colpop .cmv:disabled{opacity:.3;cursor:default}
.colpop .cofix{color:var(--muted);font-size:11.5px;padding:2px 0 4px}""")

# key from the table's original column order, so it stays the same after the columns are moved
rep("""  const keyOf = t => t.closest('section[id]').id + '|' + [...t.tHead.rows[0].cells].map(lab).join('¦');""",
    """  const origOf = t => { if(!t.dataset.orig){ const hs = [...t.tHead.rows[0].cells]; hs.forEach((th,i)=>{ th.dataset.oi = i; }); t.dataset.orig = JSON.stringify(hs.map(lab)); } return JSON.parse(t.dataset.orig); };
  const keyOf = t => t.closest('section[id]').id + '|' + origOf(t).join('¦');
  const getOrder = k => { try{ const a = JSON.parse(localStorage.getItem('fala.colorder.'+k)); return Array.isArray(a)?a:null; }catch(e){ return null; } };
  const setOrder = (k,a) => { try{ if(a) localStorage.setItem('fala.colorder.'+k, JSON.stringify(a)); else localStorage.removeItem('fala.colorder.'+k); }catch(e){} };
  const nFixed = orig => orig[0] === '#' ? 2 : 1;          // the first column (and # before it) never moves
  /* wanted order as original column numbers: the saved order, with any column not in it put back beside its neighbour */
  function wanted(orig, key){
    const n = orig.length, fx = nFixed(orig), sv = getOrder(key);
    let a = [];
    if(sv){ sv.forEach(l=>{ const i = orig.indexOf(l); if(i >= fx && !a.includes(i)) a.push(i); }); }
    for(let i = fx; i < n; i++) if(!a.includes(i)){ const j = a.indexOf(i-1); a.splice(j < 0 ? 0 : j+1, 0, i); }
    return [...Array(fx).keys(), ...a];
  }
  /* put a row's cells in the wanted order; a row remembers the order it is in (new rows come in the original order) */
  function arrange(r, want){
    const n = want.length; if(r.cells.length !== n) return;
    const cur = r.dataset.co ? JSON.parse(r.dataset.co) : [...Array(n).keys()];
    if(cur.length !== n || cur.every((x,i)=>x===want[i])) return;
    const cells = [...r.cells];
    want.forEach(oi=>{ const c = cells[cur.indexOf(oi)]; if(c) r.appendChild(c); });
    r.dataset.co = JSON.stringify(want);
  }""")

# pass(): arrange first, then sort / hide by the original column number
rep("""        const key = keyOf(t), heads = [...t.tHead.rows[0].cells], hid = getHidden(key), st = sorts[key];
        heads.forEach((th,i)=>{""",
    """        const orig = origOf(t), key = keyOf(t), want = wanted(orig, key);
        [t.tHead.rows[0], ...t.tBodies[0].rows].forEach(r=>arrange(r, want));
        const heads = [...t.tHead.rows[0].cells], hid = getHidden(key), st0 = sorts[key];
        const st = st0 ? {ci: heads.findIndex(h=>+h.dataset.oi===st0.oi), dir: st0.dir} : null;
        heads.forEach((th,i)=>{""")
rep("""        if(st && st.ci < heads.length) sortBody(t, st);""", """        if(st && st.ci >= 0 && st.ci < heads.length) sortBody(t, st);""")

# gear menu: one row per column in the current order, with grip and arrows; rebuilt when the order changes
rep("""            const pop = bar.querySelector('.colpop');
            pop.innerHTML = labels.map((l,i)=> i>0 && l && l!=='#' ? '<label><input type="checkbox" data-cc="'+i+'"> <span></span></label>' : '').join('') + '<button type="button" class="btn" data-creset>Reset</button>';
            pop.querySelectorAll('label').forEach(lb=>{ const i = +lb.querySelector('input').dataset.cc; lb.querySelector('span').textContent = labels[i]; });
          }""",
    """          }
          const pop = bar.querySelector('.colpop'), sig = JSON.stringify(want);
          if(pop.dataset.sig !== sig){
            pop.dataset.sig = sig; const fx = nFixed(orig), mv = want.slice(fx).filter(oi=>orig[oi]);
            pop.innerHTML = '<div class="cofix">'+(orig[fx-1]||'')+' stays first. Tick to show, drag or use the arrows to move.</div>'
              + mv.map((oi,k)=>'<div class="corow" draggable="true" data-oi="'+oi+'"><span class="grip" aria-hidden="true">⋮⋮</span><label><input type="checkbox" data-cc="'+oi+'"> <span></span></label>'
                + '<button type="button" class="cmv" data-cmv="-1" aria-label="Move left"'+(k===0?' disabled':'')+'>↑</button><button type="button" class="cmv" data-cmv="1" aria-label="Move right"'+(k===mv.length-1?' disabled':'')+'>↓</button></div>').join('')
              + '<button type="button" class="btn" data-creset>Reset</button>';
            pop.querySelectorAll('.corow').forEach(rw=>{ rw.querySelector('label span').textContent = orig[+rw.dataset.oi]; });
            pop.querySelector('.cofix').textContent = (orig[fx-1]||'') + ' stays first. Tick to show; drag or use the arrows to move.';
          }""")
rep("""          bar.querySelectorAll('input[data-cc]').forEach(cb=>{ cb.checked = !hid.includes(labels[+cb.dataset.cc]); });""",
    """          bar.querySelectorAll('input[data-cc]').forEach(cb=>{ cb.checked = !hid.includes(orig[+cb.dataset.cc]); });""")

# sorting remembers the column, not its place
rep("""      const t = th.closest('table'), key = keyOf(t), ci = th.cellIndex, st = sorts[key];
      sorts[key] = (st && st.ci===ci) ? {ci, dir:-st.dir} : {ci, dir:1}; pass(); return; }""",
    """      const t = th.closest('table'), key = keyOf(t), oi = +th.dataset.oi, st = sorts[key];
      sorts[key] = (st && st.oi===oi) ? {oi, dir:-st.dir} : {oi, dir:1}; pass(); return; }""")
rep("""    if(rs){ setHidden(rs.closest('.coltools').dataset.ck, []); delete sorts[rs.closest('.coltools').dataset.ck]; pass(); document.querySelectorAll('.coltools .colpop').forEach(p=>p.hidden=false); }
  });""",
    """    if(rs){ const bar = rs.closest('.coltools'), k = bar.dataset.ck; setHidden(k, []); setOrder(k, null); delete sorts[k]; pass(); bar.querySelector('.colpop').hidden = false; return; }
    const mvb = e.target.closest('[data-cmv]');
    if(mvb){ const bar = mvb.closest('.coltools'), rows = [...bar.querySelectorAll('.corow')], i = rows.indexOf(mvb.closest('.corow')), j = i + (+mvb.dataset.cmv);
      if(j < 0 || j >= rows.length) return; const ids = rows.map(r=>+r.dataset.oi); [ids[i], ids[j]] = [ids[j], ids[i]];
      saveOrderFrom(bar, ids); const pp = bar.querySelector('.colpop'); pp.hidden = false;
      const again = pp.querySelector('.corow[data-oi="'+ids[j]+'"] [data-cmv="'+mvb.dataset.cmv+'"]'); if(again && !again.disabled) again.focus(); }
  });
  function saveOrderFrom(bar, ids){
    const key = bar.dataset.ck, orig = key.slice(key.indexOf('|')+1).split('¦');
    setOrder(key, ids.map(oi=>orig[oi])); pass();
  }
  /* drag a row of the gear menu to a new place */
  let dragRow = null;
  document.addEventListener('dragstart', e=>{ const r = e.target.closest && e.target.closest('.colpop .corow'); if(!r) return; dragRow = r; r.classList.add('drag'); try{ e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', r.dataset.oi); }catch(x){} });
  document.addEventListener('dragover', e=>{ const r = e.target.closest && e.target.closest('.colpop .corow'); if(!r || !dragRow || r.parentNode !== dragRow.parentNode) return; e.preventDefault();
    document.querySelectorAll('.colpop .corow.over').forEach(x=>x.classList.remove('over')); if(r !== dragRow) r.classList.add('over'); });
  document.addEventListener('dragend', ()=>{ if(dragRow) dragRow.classList.remove('drag'); document.querySelectorAll('.colpop .corow.over').forEach(x=>x.classList.remove('over')); dragRow = null; });
  document.addEventListener('drop', e=>{ const r = e.target.closest && e.target.closest('.colpop .corow'); if(!r || !dragRow || r.parentNode !== dragRow.parentNode) return; e.preventDefault();
    const bar = r.closest('.coltools'), rows = [...bar.querySelectorAll('.corow')], from = rows.indexOf(dragRow), to = rows.indexOf(r);
    const ids = rows.map(x=>+x.dataset.oi); const [m] = ids.splice(from, 1); ids.splice(to, 0, m);
    dragRow.classList.remove('drag'); dragRow = null; saveOrderFrom(bar, ids); bar.querySelector('.colpop').hidden = false; });""")
rep("""    const bar = cb.closest('.coltools'), key = bar.dataset.ck, labels = key.slice(key.indexOf('|')+1).split('¦');
    const hid = [...bar.querySelectorAll('input[data-cc]')].filter(x=>!x.checked).map(x=>labels[+x.dataset.cc]);
    setHidden(key, hid); const st = sorts[key]; if(st && hid.includes(labels[st.ci])) delete sorts[key]; pass(); bar.querySelector('.colpop').hidden = false;""",
    """    const bar = cb.closest('.coltools'), key = bar.dataset.ck, labels = key.slice(key.indexOf('|')+1).split('¦');
    const hid = [...bar.querySelectorAll('input[data-cc]')].filter(x=>!x.checked).map(x=>labels[+x.dataset.cc]);
    setHidden(key, hid); const st = sorts[key]; if(st && hid.includes(labels[st.oi])) delete sorts[key]; pass(); bar.querySelector('.colpop').hidden = false;""")
open(p, 'w', encoding='utf-8').write(s); print('ok', p)
