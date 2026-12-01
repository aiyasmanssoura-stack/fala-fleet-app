"""1 Dec 2026: arrange columns on the People list too (same gear menu look: grip, arrows)."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    c = s.count(old)
    if c != 1: raise SystemExit(f'expected 1 got {c}: {old[:80]!r}')
    s = s.replace(old, new)
rep("""  const saveCols = a => { try{ localStorage.setItem(LSK, JSON.stringify(a)); }catch(e){} };""",
    """  const saveCols = a => { try{ localStorage.setItem(LSK, JSON.stringify(a)); }catch(e){} };
  /* column order (1 Dec 2026): Name stays first, the rest in the order he arranged, kept on this device */
  const LSO = 'fala.colorder.people';
  const colOrder = () => { let a = null; try{ a = JSON.parse(localStorage.getItem(LSO)); }catch(e){}
    const all = PCOLS.map(c=>c.k).filter(k=>k!=='name'); a = Array.isArray(a) ? a.filter(k=>all.includes(k)) : [];
    all.forEach((k,i)=>{ if(!a.includes(k)){ const j = a.indexOf(all[i-1]); a.splice(j < 0 ? 0 : j+1, 0, k); } }); return ['name', ...a]; };
  const saveOrder = a => { try{ if(a) localStorage.setItem(LSO, JSON.stringify(a)); else localStorage.removeItem(LSO); }catch(e){} };
  window.peopleSetOrder = keys => { saveOrder(['name', ...keys.filter(k=>k!=='name')]); paintTable(); paintCards(); el('uColsPop').hidden = false; };""")
rep("""    const on = colsOn(), cs = PCOLS.filter(c=>on.includes(c.k)), rows = sorted(curNames).filter(qOK);""",
    """    const on = colsOn(), ord = colOrder(), cs = ord.filter(k=>on.includes(k)).map(k=>PCOLS.find(c=>c.k===k)), rows = sorted(curNames).filter(qOK);""")
rep("""    el('uColsPop').innerHTML = PCOLS.map(c=>`<label><input type="checkbox" data-ck="${c.k}" ${on.includes(c.k)?'checked':''} ${c.k==='name'?'disabled':''}> ${esc(c.l)}</label>`).join('')
      + '<button type="button" class="btn" id="uColsReset">Reset</button>';""",
    """    const mvk = ord.slice(1);
    el('uColsPop').innerHTML = '<div class="cofix">Name stays first. Tick to show; drag or use the arrows to move.</div>'
      + mvk.map((k,i)=>{ const c = PCOLS.find(x=>x.k===k); return `<div class="corow" draggable="true" data-pk="${k}"><span class="grip" aria-hidden="true">⋮⋮</span><label><input type="checkbox" data-ck="${k}" ${on.includes(k)?'checked':''}> ${esc(c.l)}</label>`
        + `<button type="button" class="cmv" data-pmv="-1" aria-label="Move left"${i===0?' disabled':''}>↑</button><button type="button" class="cmv" data-pmv="1" aria-label="Move right"${i===mvk.length-1?' disabled':''}>↓</button></div>`; }).join('')
      + '<button type="button" class="btn" id="uColsReset">Reset</button>';
    el('uColsPop').querySelectorAll('[data-pmv]').forEach(b=>b.onclick = e=>{ e.stopPropagation(); const k = b.closest('.corow').dataset.pk, i = mvk.indexOf(k), j = i + (+b.dataset.pmv);
      if(j < 0 || j >= mvk.length) return; const a = mvk.slice(); [a[i], a[j]] = [a[j], a[i]]; window.peopleSetOrder(a);
      const again = el('uColsPop').querySelector(`.corow[data-pk="${k}"] [data-pmv="${b.dataset.pmv}"]`); if(again && !again.disabled) again.focus(); });""")
rep("""    el('uColsReset').onclick = ()=>{ saveCols(PCOLS.filter(c=>c.d).map(c=>c.k)); pSort = null; paintTable(); paintCards(); el('uColsPop').hidden = false; };""",
    """    el('uColsReset').onclick = ()=>{ saveCols(PCOLS.filter(c=>c.d).map(c=>c.k)); saveOrder(null); pSort = null; paintTable(); paintCards(); el('uColsPop').hidden = false; };""")
# the shared drag code: a People row carries data-pk and goes to peopleSetOrder
rep("""    const bar = r.closest('.coltools'), rows = [...bar.querySelectorAll('.corow')], from = rows.indexOf(dragRow), to = rows.indexOf(r);
    const ids = rows.map(x=>+x.dataset.oi); const [m] = ids.splice(from, 1); ids.splice(to, 0, m);
    dragRow.classList.remove('drag'); dragRow = null; saveOrderFrom(bar, ids); bar.querySelector('.colpop').hidden = false; });""",
    """    const bar = r.closest('.coltools'), rows = [...r.parentNode.querySelectorAll('.corow')], from = rows.indexOf(dragRow), to = rows.indexOf(r);
    dragRow.classList.remove('drag'); dragRow = null;
    if(!bar){ const ks = rows.map(x=>x.dataset.pk); const [m] = ks.splice(from, 1); ks.splice(to, 0, m); if(window.peopleSetOrder) window.peopleSetOrder(ks); return; }
    const ids = rows.map(x=>+x.dataset.oi); const [m] = ids.splice(from, 1); ids.splice(to, 0, m);
    saveOrderFrom(bar, ids); bar.querySelector('.colpop').hidden = false; });""")
open(p, 'w', encoding='utf-8').write(s); print('ok', p)
