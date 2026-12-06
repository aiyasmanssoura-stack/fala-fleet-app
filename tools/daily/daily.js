/* ===================== Daily locations (TEST VERSION, 7 Dec 2026) =====================
   Entry by choosing from lists, report, map of the day, 30-day calendar, Excel in the Truck_Tracker layout.
   Every record is written with env 'test'. Nothing here touches the real fleet data. */
(function(){
  const ENV = 'test';
  const TRUCK = ['3XL Truck', 'Six Wheel'], OTHER = ['Equipment', 'Other Vehicle', 'Car / Light Vehicle'];
  const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const PALETTE = ['#7F77DD','#5DCAA5','#EF9F27','#85B7EB','#D4537E','#97C459','#D85A30','#F09595','#B4B2A9','#378ADD','#1D9E75','#BA7517'];
  const todayD = () => new Date(Date.now() + 4 * 3600e3).toISOString().slice(0, 10);
  const addD = (d, n) => { const t = new Date(d + 'T00:00:00Z'); t.setUTCDate(t.getUTCDate() + n); return t.toISOString().slice(0, 10); };
  const ord = n => (n % 10 === 1 && n !== 11) ? 'st' : (n % 10 === 2 && n !== 12) ? 'nd' : (n % 10 === 3 && n !== 13) ? 'rd' : 'th';
  const longD = d => { const n = +d.slice(8); return n + ord(n) + ' ' + MON[+d.slice(5, 7) - 1] + ' ' + d.slice(0, 4); };
  const shortD = d => (+d.slice(8)) + ' ' + MON[+d.slice(5, 7) - 1];
  const e = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const nat = (a, b) => String(a).localeCompare(String(b), 'en', { numeric: true, sensitivity: 'base' });
  const S = { day: todayD(), scope: 'trucks', opts: { place: [], status: [], activity: [] }, days: {}, draft: {}, loaded: false, busy: false, msg: '', err: '', sel: '', clr: false, note: '', ready: false };
  const role = () => window.MYROLE || '';
  const isAdmin = () => role() === 'admin';
  const canEdit = scope => isAdmin() || (scope === 'others' && role() === 'loc_editor');
  const body = () => document.getElementById('dailyBody');

  const vehicles = scope => Object.values(window.APPDATA.F.vehicles).filter(v => (scope === 'trucks' ? TRUCK : OTHER).includes(v.cls) && v.fleet !== 'Out of fleet');
  const placeIdx = n => { const i = S.opts.place.findIndex(p => p.name === n); return i < 0 ? 99 : i; };
  const colorOf = (place, status) => { const o = S.opts.place.find(p => p.name === place); if(o && o.color) return o.color; if(place) return '#888780'; if(status === 'Day OFF') return '#D3D1C7'; return null; };
  const calEnd = () => S.day >= addD(todayD(), -29) ? todayD() : S.day;
  const rowOf = (day, vid) => (S.days[day] || {})[vid] || null;
  const effective = (vid) => S.draft[vid] ? Object.assign({}, rowOf(S.day, vid) || {}, S.draft[vid]) : rowOf(S.day, vid);
  const rank = r => !r || !r.status ? 4 : r.status === 'Active' ? 0 : r.status === 'Day OFF' ? 1 : r.status === 'Rented Out' ? 3 : 2;

  async function fetchOpts(){
    const { data, error } = await sb.from('loc_options').select('*').order('sort');
    if(error) throw error;
    S.opts = { place: [], status: [], activity: [] };
    data.filter(o => o.active && S.opts[o.kind]).forEach(o => S.opts[o.kind].push(o));
  }
  async function fetchDays(){
    const end = calEnd(), from = addD(end, -30); let all = [], f = 0;
    for(;;){
      const { data, error } = await sb.from('loc_days').select('*').eq('env', ENV).gte('day', from).lte('day', end).range(f, f + 999);
      if(error) throw error; all = all.concat(data); if(data.length < 1000) break; f += 1000;
    }
    S.days = {}; all.forEach(r => { (S.days[r.day] = S.days[r.day] || {})[r.vehicle_id] = r; });
  }
  async function reload(){
    S.busy = true; paint();
    try{ if(!S.ready){ await fetchOpts(); S.ready = true; } await fetchDays(); S.err = ''; }
    catch(x){ S.err = 'Could not load: ' + (x.message || x); }
    S.busy = false; paint();
  }

  function sortedRows(scope){
    const vs = vehicles(scope);
    const cl = v => scope === 'trucks' ? TRUCK.indexOf(v.cls) : OTHER.indexOf(v.cls);
    return vs.map(v => ({ v, r: effective(v._id) })).sort((a, b) => cl(a.v) - cl(b.v) || rank(a.r) - rank(b.r) || placeIdx(a.r && a.r.place) - placeIdx(b.r && b.r.place) || nat(a.v.plate, b.v.plate));
  }

  function toolbar(editable, missing, locked, total){
    const tomorrowOk = S.day < todayD();
    const st = locked && !missing ? '<span class="dl-tag ok">Saved and locked</span>' : locked ? '<span class="dl-tag warn">Saved, ' + missing + ' still open</span>' : total ? '<span class="dl-tag">Draft, not saved</span>' : '<span class="dl-tag warn">Nothing entered</span>';
    return `<div class="dl-bar">
      <button class="dl-b" data-a="prev" aria-label="Previous day">&#8249;</button>
      <input type="date" id="dlDate" value="${S.day}" max="${todayD()}">
      <button class="dl-b" data-a="next" aria-label="Next day" ${tomorrowOk ? '' : 'disabled'}>&#8250;</button>
      <button class="dl-b" data-a="today">Today</button>
      <span class="dl-sp"></span>
      <button class="dl-p ${S.scope === 'trucks' ? 'on' : ''}" data-a="scope" data-s="trucks">Trucks</button>
      <button class="dl-p ${S.scope === 'others' ? 'on' : ''}" data-a="scope" data-s="others">Others</button>
      <span class="dl-sp"></span>${st}
    </div>`;
  }

  function entryTable(rows, editable){
    const selOpts = (list, cur, blank) => (blank ? '<option value=""></option>' : '<option value="">Choose</option>') + list.map(o => `<option${o.name === cur ? ' selected' : ''}>${e(o.name)}</option>`).join('') + (cur && !list.find(o => o.name === cur) ? `<option selected>${e(cur)}</option>` : '');
    let n = 0;
    const trs = rows.map(({ v, r }) => {
      n++; const saved = rowOf(S.day, v._id), lockedRow = !!(saved && saved.locked), can = editable && (!lockedRow || isAdmin()) && S.day <= todayD();
      const dis = can ? '' : ' disabled', kids = (v.kids && v.kids.length) ? `<div class="dl-sm">pulling ${e(v.kids.join(', '))}</div>` : '';
      const mk = window.makeOf ? window.makeOf(v.model) : '';
      return `<tr data-vid="${v._id}" class="${S.draft[v._id] ? 'dirty' : ''}">
        <td class="c">${n}</td><td class="pl"><a href="#v/${encodeURIComponent(v.plate)}">${e(v.plate)}</a>${kids}</td><td>${e(v.type || v.cls)}</td><td>${e(mk)}</td><td class="l">${e(v.driver || 'No driver')}</td>
        <td><select data-f="status"${dis}>${selOpts(S.opts.status, r && r.status)}</select></td>
        <td><select data-f="place"${dis}>${selOpts(S.opts.place, r && r.place, true)}</select></td>
        <td><input data-f="activity" list="dlAct" value="${e(r && r.activity || '')}" maxlength="120"${dis}></td>
        <td class="c">${lockedRow ? '<span class="dl-lk">locked</span>' : ''}</td></tr>`;
    }).join('');
    return `<div class="scroll"><table class="dl-t"><thead><tr><th>#</th><th>Plate No</th><th>Type</th><th>Make</th><th>Driver</th><th>Status</th><th>Location</th><th>Activity</th><th></th></tr></thead><tbody>${trs}</tbody></table></div>
      <datalist id="dlAct">${S.opts.activity.map(o => `<option value="${e(o.name)}">`).join('')}</datalist>`;
  }

  function mapSvg(rows){
    const by = {}; rows.forEach(({ r }) => { if(r && r.status){ const k = r.place || ''; (by[k] = by[k] || []).push(r); } });
    const sites = window.APPSITES || [], pts = [], off = [];
    Object.keys(by).forEach(k => { const s = sites.find(x => x.name === k && x.lat != null && x.lng != null);
      if(s) pts.push({ name: k, n: by[k].length, lat: +s.lat, lon: +s.lng, col: colorOf(k) }); else off.push({ name: k || 'No place', n: by[k].length }); });
    if(!pts.length) return '<p class="cap">No place with a position on this day.</p>' + offChips(off);
    const W = 640, H = 300, pad = 50, lons = pts.map(p => p.lon), lats = pts.map(p => p.lat);
    const x0 = Math.min(...lons), x1 = Math.max(...lons), y0 = Math.min(...lats), y1 = Math.max(...lats);
    const sx = v => pad + (x1 === x0 ? (W - 2 * pad) / 2 : (v - x0) / (x1 - x0) * (W - 2 * pad)), sy = v => H - pad - (y1 === y0 ? (H - 2 * pad) / 2 : (v - y0) / (y1 - y0) * (H - 2 * pad));
    pts.forEach(p => { p.x = sx(p.lon); p.y = sy(p.lat); p.r = 12 + Math.min(14, p.n * 1.1); });
    for(let k = 0; k < 40; k++) pts.forEach((a, i) => pts.forEach((b, j) => { if(j <= i) return; const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, m = a.r + b.r + 26; if(d < m){ const f = (m - d) / 2; a.x -= dx / d * f; a.y -= dy / d * f; b.x += dx / d * f; b.y += dy / d * f; } }));
    pts.forEach(p => { p.x = Math.max(p.r + 6, Math.min(W - p.r - 6, p.x)); p.y = Math.max(p.r + 6, Math.min(H - p.r - 22, p.y)); });
    const circ = pts.map(p => `<g data-sel="${e(p.name)}" style="cursor:pointer"><circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${p.r.toFixed(1)}" fill="${p.col}"${S.sel === p.name ? ' stroke="#253A89" stroke-width="3"' : ''}/><text x="${p.x.toFixed(1)}" y="${(p.y + 5).toFixed(1)}" text-anchor="middle" font-size="14" font-weight="600" fill="#fff">${p.n}</text><text x="${p.x.toFixed(1)}" y="${(p.y + p.r + 14).toFixed(1)}" text-anchor="middle" font-size="11" fill="currentColor">${e(p.name)}</text></g>`).join('');
    return `<div class="dl-map"><svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Trucks by place on the chosen day">${circ}</svg></div>${offChips(off)}`;
  }
  const offChips = off => off.length ? `<div class="dl-off"><span>Not on the map:</span>${off.map(o => `<span class="dl-chip" data-sel="${e(o.name)}"><i style="background:${colorOf(o.name) || '#B4B2A9'}"></i>${e(o.name)} ${o.n}</span>`).join('')}</div>` : '';

  function selList(rows){
    if(!S.sel) return '';
    const list = rows.filter(({ r }) => r && r.status && ((r.place || 'No place') === S.sel || (!r.place && S.sel === 'No place')));
    if(!list.length) return '';
    return `<div class="dl-sel"><b>${e(S.sel)}</b>, ${list.length} ${S.scope === 'trucks' ? 'trucks' : 'vehicles'}: ` + list.map(({ v, r }) => `<a href="#v/${encodeURIComponent(v.plate)}">${e(v.plate)}</a> <span class="dl-sm">${e(r.status)}${r.activity ? ', ' + e(r.activity) : ''}</span>`).join(' &middot; ') + '</div>';
  }

  function calendar(){
    const days = []; const end = calEnd(); for(let i = 29; i >= 0; i--) days.push(addD(end, -i));
    const tod = todayD();
    const vs = vehicles(S.scope).sort((a, b) => (S.scope === 'trucks' ? TRUCK.indexOf(a.cls) - TRUCK.indexOf(b.cls) : OTHER.indexOf(a.cls) - OTHER.indexOf(b.cls)) || nat(a.plate, b.plate));
    const head = '<th class="nm"></th>' + days.map(d => `<th class="${d === tod ? 'today' : ''}${d === S.day ? ' pick' : ''}" title="${longD(d)}">${+d.slice(8)}</th>`).join('');
    const mhead = '<th class="nm"></th>' + days.map((d, i) => `<th class="mo">${(i === 0 || d.slice(8) === '01') ? MON[+d.slice(5, 7) - 1] : ''}</th>`).join('');
    const trs = vs.map(v => '<tr><td class="nm"><a href="#v/' + encodeURIComponent(v.plate) + '">' + e(v.plate) + '</a></td>' + days.map(d => {
      const r = rowOf(d, v._id), c = r ? colorOf(r.place, r.status) : null;
      const tip = r ? `${v.plate} · ${longD(d)} · ${r.status}${r.place ? ' · ' + r.place : ''}${r.activity ? ' · ' + r.activity : ''}` : `${v.plate} · ${longD(d)} · no entry`;
      return `<td class="${d === tod ? 'today' : ''}${r ? ' has' : ''}" data-day="${d}" title="${e(tip)}" style="${c ? 'background:' + c : r ? 'background:#E1E6EC' : ''}"></td>`; }).join('') + '</tr>').join('');
    const used = []; S.opts.place.forEach(p => used.push([p.name, p.color || '#888780'])); used.push(['Day off', '#D3D1C7']);
    return `<div class="scroll"><table class="dl-cal"><thead><tr>${mhead}</tr><tr>${head}</tr></thead><tbody>${trs}</tbody></table></div>
      <div class="dl-lg">${used.map(u => `<span><i style="background:${u[1]}"></i>${e(u[0])}</span>`).join('')}<span><i style="background:#F8C712"></i>Today</span><span class="dl-sm">Click a box to open that day. Hover for status and activity.</span></div>`;
  }

  function paint(){
    const host = body(); if(!host) return;
    if(!S.ready){ host.innerHTML = '<p class="cap">' + (S.err ? e(S.err) : 'Loading…') + '</p>'; return; }
    const editable = canEdit(S.scope), rows = sortedRows(S.scope), total = rows.filter(x => x.r && x.r.status).length;
    const saved = rows.filter(x => rowOf(S.day, x.v._id)), missing = rows.filter(x => !(x.r && x.r.status)).length;
    const lockedAny = saved.some(x => rowOf(S.day, x.v._id).locked), dirty = Object.keys(S.draft).length;
    const lockedDirty = Object.keys(S.draft).some(id => { const r = rowOf(S.day, +id); return r && r.locked; });
    const cnt = {}; rows.forEach(x => { if(x.r && x.r.status) cnt[x.r.status] = (cnt[x.r.status] || 0) + 1; });
    const sum = S.opts.status.filter(o => cnt[o.name]).map(o => `${cnt[o.name]} ${e(o.name)}`).join(' · ');
    const unit = S.scope === 'trucks' ? 'trucks' : 'vehicles';
    host.innerHTML = `
      <div class="dl-test"><b>TEST VERSION.</b> Days entered here are test records, kept apart from the real app. Nothing here changes the fleet.
        ${isAdmin() ? (S.clr ? '<button class="dl-b" data-a="clearyes">Yes, clear all test days</button> <button class="dl-b" data-a="clearno">Cancel</button>' : '<button class="dl-b" data-a="clear">Clear test days</button>') : ''}</div>
      <h2>Daily locations</h2>
      <p class="cap">Where each ${S.scope === 'trucks' ? 'truck' : 'vehicle'} is, day by day. Choose from the lists. A saved day is locked.</p>
      ${toolbar(editable, missing, lockedAny, total)}
      ${S.err ? '<div class="dl-msg bad">' + e(S.err) + '</div>' : ''}${S.msg ? '<div class="dl-msg ok">' + e(S.msg) + '</div>' : ''}
      ${missing && editable && S.day <= todayD() ? `<div class="dl-msg warn">${missing} ${unit} have no place for ${shortD(S.day)}. They stay open: you can fill them in later.</div>` : ''}
      <div class="dl-bar"><b>${longD(S.day)}</b><span class="dl-sm">${total} of ${rows.length} ${unit}${sum ? ': ' + sum : ''}</span><span class="dl-sp"></span>
        ${editable ? '<button class="dl-b" data-a="copy"' + (S.busy ? ' disabled' : '') + '>Copy yesterday</button>' : ''}
        <button class="dl-b" data-a="xl">Download Excel</button>
        ${editable ? '<button class="dl-p on" data-a="save"' + (S.busy ? ' disabled' : '') + '>Save day</button>' : ''}</div>
      ${lockedDirty ? `<div class="dl-note"><label for="dlNote"><b>This day is saved.</b> Write why you are changing it (kept in the log):</label><input id="dlNote" type="text" value="${e(S.note)}" maxlength="200"></div>` : ''}
      ${entryTable(rows, editable)}
      ${isAdmin() ? `<div class="dl-add"><label for="dlNew">New place:</label><input id="dlNew" type="text" maxlength="60" placeholder="e.g. Fujairah"><button class="dl-b" data-a="addplace">Add to the list</button></div>` : ''}
      <h2>Map of the day</h2>
      <p class="cap">One circle per place with the number of ${unit}. Click a circle to list them.</p>
      ${mapSvg(rows)}${selList(rows)}
      <h2>Calendar, last 30 days</h2>
      <p class="cap">One box per ${S.scope === 'trucks' ? 'truck' : 'vehicle'} per day, coloured by place. The column for today is gold.</p>
      ${calendar()}`;
  }

  function collect(){
    const out = [];
    Object.entries(S.draft).forEach(([vid, d]) => { const base = rowOf(S.day, +vid) || {}; const m = Object.assign({}, base, d);
      out.push({ vehicle_id: +vid, status: m.status || '', place: m.place || '', activity: m.activity || '' }); });
    return out;
  }
  async function save(){
    const rows = collect(), note = (document.getElementById('dlNote') || {}).value || S.note || '';
    S.note = note; S.msg = ''; S.err = '';
    const bad = rows.find(r => !r.status);
    if(bad){ const v = Object.values(window.APPDATA.F.vehicles).find(x => x._id === bad.vehicle_id); S.err = 'Choose a status for ' + (v ? v.plate : 'the truck') + '.'; return paint(); }
    S.busy = true; paint();
    try{
      let a = { added: 0, changed: 0 };
      if(rows.length){ const r = await sb.rpc('loc_save', { p_env: ENV, p_day: S.day, p_rows: rows, p_note: note || null }); if(r.error) throw r.error; a = r.data; }
      const l = await sb.rpc('loc_lock', { p_env: ENV, p_day: S.day, p_scope: S.scope }); if(l.error) throw l.error;
      S.draft = {}; S.note = ''; await fetchDays();
      const open = sortedRows(S.scope).filter(x => !(x.r && x.r.status)).length;
      S.msg = `Saved. ${a.added} added, ${a.changed} changed, day locked.` + (open ? ` ${open} still open.` : '');
    }catch(x){ S.err = x.message || String(x); }
    S.busy = false; paint();
  }
  function copyYesterday(){
    const y = addD(S.day, -1), prev = S.days[y]; S.msg = ''; S.err = '';
    if(!prev || !Object.keys(prev).length){ S.err = 'There is nothing saved for ' + shortD(y) + ' to copy.'; return paint(); }
    let n = 0;
    vehicles(S.scope).forEach(v => { if(effective(v._id) && effective(v._id).status) return; const p = prev[v._id]; if(!p) return;
      S.draft[v._id] = { status: p.status, place: p.place || '', activity: p.activity || '' }; n++; });
    S.msg = n ? `Copied ${n} from ${shortD(y)}. Change the ones that moved, then press Save day.` : 'Everything already has a place.';
    paint();
  }
  async function download(){
    const rows = sortedRows(S.scope).filter(x => x.r && x.r.status);
    if(!rows.length){ S.err = 'There is nothing to download for this day.'; return paint(); }
    const run = async () => {
      const tab = { name: shortD(S.day), title: 'FALA FLEET LOCATIONS ' + longD(S.day), rows: rows.map(({ v, r }) => ({ plate: v.plate, type: v.type || v.cls, make: window.makeOf ? window.makeOf(v.model) : '', driver: v.driver || 'No driver', status: r.status, place: r.place || '', activity: r.activity || '', accident: /accident/i.test(r.activity || '') })) };
      const bytes = await window.FalaLoc.make({ tabs: [tab] });
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([bytes], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }));
      a.download = 'Truck Tracker ' + S.day + (S.scope === 'trucks' ? '' : ' others') + '.xlsx'; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
    };
    if(window.FalaLoc) return run();
    const s = document.createElement('script'); s.src = 'xlloc.js'; s.onload = run; s.onerror = () => { S.err = 'Could not load the Excel maker.'; paint(); }; document.head.appendChild(s);
  }
  async function act(a, t){
    S.msg = a === 'scope' || a === 'prev' || a === 'next' || a === 'today' ? '' : S.msg;
    if(a === 'scope'){ S.scope = t.dataset.s; S.sel = ''; return paint(); }
    if(a === 'prev' || a === 'next' || a === 'today'){ S.day = a === 'today' ? todayD() : addD(S.day, a === 'prev' ? -1 : 1); if(S.day > todayD()) S.day = todayD(); S.draft = {}; S.sel = ''; return reload(); }
    if(a === 'copy') return copyYesterday();
    if(a === 'save') return save();
    if(a === 'xl') return download();
    if(a === 'clear'){ S.clr = true; return paint(); }
    if(a === 'clearno'){ S.clr = false; return paint(); }
    if(a === 'clearyes'){ S.clr = false; const r = await sb.rpc('loc_test_clear'); if(r.error) S.err = r.error.message; else { S.msg = 'Test days cleared.'; S.draft = {}; await fetchDays(); } return paint(); }
    if(a === 'addplace'){ const nm = (document.getElementById('dlNew') || {}).value || ''; if(!nm.trim()){ S.err = 'Type the name of the place.'; return paint(); }
      const col = PALETTE[S.opts.place.length % PALETTE.length]; const r = await sb.rpc('loc_add_option', { p_kind: 'place', p_name: nm, p_color: col });
      if(r.error){ S.err = r.error.message; return paint(); } S.err = ''; S.msg = nm.trim() + ' added to the places.'; await fetchOpts(); return paint(); }
  }
  document.addEventListener('click', ev => {
    const root = document.getElementById('pgDaily'); if(!root || !root.contains(ev.target)) return;
    const b = ev.target.closest('[data-a]'); if(b){ ev.preventDefault(); act(b.dataset.a, b); return; }
    const g = ev.target.closest('[data-sel]'); if(g){ S.sel = S.sel === g.dataset.sel ? '' : g.dataset.sel; paint(); return; }
    const c = ev.target.closest('td[data-day]'); if(c){ S.day = c.dataset.day; S.draft = {}; S.sel = ''; reload(); }
  });
  document.addEventListener('change', ev => {
    const root = document.getElementById('pgDaily'); if(!root || !root.contains(ev.target)) return;
    if(ev.target.id === 'dlDate'){ const d = ev.target.value; if(/^\d{4}-\d\d-\d\d$/.test(d)){ S.day = d > todayD() ? todayD() : d; S.draft = {}; S.sel = ''; reload(); } return; }
    const tr = ev.target.closest('tr[data-vid]'), f = ev.target.dataset.f; if(!tr || !f) return;
    const vid = +tr.dataset.vid; const d = S.draft[vid] = S.draft[vid] || {}; d[f] = ev.target.value;
    S.msg = ''; tr.classList.add('dirty'); if(f !== 'activity') paint();
  });
  document.addEventListener('input', ev => { if(ev.target.id === 'dlNote') S.note = ev.target.value; });
  window.openDaily = function(arg){
    if(/^\d{4}-\d\d-\d\d$/.test(arg || '')) S.day = arg > todayD() ? todayD() : arg;
    reload();
  };
})();
