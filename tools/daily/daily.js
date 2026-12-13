/* ===================== Daily locations on the Map page (TEST VERSION) =====================
   A month calendar next to the real map, then one box per site or task. Every truck is a small card
   (plate and driver). Cards start where they were yesterday; drag any card to any other box.
   The real map follows the boxes. Every record is written with env 'test'. */
(function(){
  const ENV = '__ENV__';
  const CHIPS = [['trucks', 'Trucks', ['3XL Truck', 'Six Wheel']], ['equipment', 'Equipment', ['Equipment']], ['other', 'Other vehicle', ['Other Vehicle']], ['car', 'Car', ['Car / Light Vehicle']]];
  const MON = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const MONL = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  const CLS_COL = { '3XL Truck': '#2f52a8', 'Six Wheel': '#4aa8e0', 'Equipment': '#a81f1f', 'Trailer': '#ef7d1a', 'Other Vehicle': '#ffd21e', 'Car / Light Vehicle': '#2e9e4f' };
  const CLS_SHORT = { '3XL Truck': '3XL', 'Six Wheel': 'Six Wheel', 'Equipment': 'Equipment', 'Trailer': 'Trailer', 'Other Vehicle': 'Other', 'Car / Light Vehicle': 'Car' };
  const mixHtml = list => { const m = {}; list.forEach(x => { m[x.v.cls] = (m[x.v.cls] || 0) + 1; });
    return Object.keys(m).map(c => `<span class="dl-mx"><i style="background:${CLS_COL[c] || '#888780'}"></i>${e(CLS_SHORT[c] || c)} <b>${m[c]}</b></span>`).join(''); };
  const PALETTE = ['#7F77DD','#5DCAA5','#EF9F27','#85B7EB','#D4537E','#97C459','#D85A30','#F09595','#B4B2A9','#378ADD','#1D9E75','#BA7517'];
  const STATUS_COL = { Maintenance: '#E24B4A', Service: '#EF7D1A', 'Day OFF': '#888780', 'Rented Out': '#888780', 'Transportation Only': '#8B5A2B', 'Driver Issue': '#EF7D1A' };
  const STATUS_WORDS = ['Maintenance', 'Service', 'Day OFF', 'Transportation Only', 'Rented Out', 'Driver Issue'];
  const statusOf = act => { const t = String(act || '').trim().toLowerCase().replace(/\s+/g, ' '); return STATUS_WORDS.find(w => w.toLowerCase() === t) || 'Active'; };
  const TYPES = [['Project', '#378ADD'], ['Material trading', '#1D9E75'], ['Our yard', '#7F77DD'], ['Maintenance', '#E24B4A'], ['Service', '#EF7D1A'], ['Other', '#888780']];
  const TYPE_COL = Object.fromEntries(TYPES);
  const todayD = () => new Date(Date.now() + 4 * 3600e3).toISOString().slice(0, 10);
  const addD = (d, n) => { const t = new Date(d + 'T00:00:00Z'); t.setUTCDate(t.getUTCDate() + n); return t.toISOString().slice(0, 10); };
  const ord = n => (n % 10 === 1 && n !== 11) ? 'st' : (n % 10 === 2 && n !== 12) ? 'nd' : (n % 10 === 3 && n !== 13) ? 'rd' : 'th';
  const longD = d => { const n = +d.slice(8); return n + ord(n) + ' ' + MON[+d.slice(5, 7) - 1] + ' ' + d.slice(0, 4); };
  const shortD = d => (+d.slice(8)) + ' ' + MON[+d.slice(5, 7) - 1];
  const e = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const nat = (a, b) => String(a).localeCompare(String(b), 'en', { numeric: true, sensitivity: 'base' });
  const S = { day: todayD(), cm: '', chip: 'trucks', opts: { place: [], status: [], activity: [] }, days: {}, draft: {}, busy: false, msg: '', err: '', pick: null, extra: [], mode: 'view', tmap: {}, prefs: {}, rm: '', edit: null, menu: '', bedit: '', bdel: '', calOpen: '', find: '', clr: false, note: '', ready: false };
  S.cm = S.day.slice(0, 7);
  const role = () => window.MYROLE || '';
  const isAdmin = () => role() === 'admin';
  const scopeOf = chip => chip === 'trucks' ? 'trucks' : 'others';
  const canEdit = chip => isAdmin() || (scopeOf(chip) === 'others' && role() === 'loc_editor');
  const chipDef = () => CHIPS.find(c => c[0] === S.chip) || CHIPS[0];
  const boardHost = () => document.getElementById('dayBoard');
  const barHosts = () => [['dayBar1', 'map']].map(x => [document.getElementById(x[0]), x[1]]).filter(x => x[0]);

  const vehicles = chip => { const cl = (CHIPS.find(c => c[0] === chip) || CHIPS[0])[2]; return Object.values(window.APPDATA.F.vehicles).filter(v => cl.includes(v.cls) && v.fleet !== 'Out of fleet'); };
  const allVehicles = () => CHIPS.flatMap(c => vehicles(c[0]));
  const byId = {}; const vById = id => { if(!byId[id]) Object.values(window.APPDATA.F.vehicles).forEach(v => { byId[v._id] = v; }); return byId[id]; };
  const rowOf = (day, vid) => (S.days[day] || {})[vid] || null;
  /* A day with more than half of the saved trucks in Day OFF is a day off: it is never copied. */
  const offDay = d => { const rs = vehicles('trucks').map(v => rowOf(d, v._id)).filter(r => r && r.status); return rs.filter(r => stOf(r) === 'Day OFF').length * 2 > rs.length; };
  const carried = vid => { const ds = Object.keys(S.days).filter(d => d < S.day && !offDay(d)).sort().reverse(); for(const d of ds){ const r = (S.days[d] || {})[vid]; if(r && r.status) return r; } return null; };
  const effective = vid => { const sv = rowOf(S.day, vid), base = sv || carried(vid); return S.draft[vid] ? Object.assign({}, base || {}, S.draft[vid]) : base; };
  const optOf = (kind, name) => S.opts[kind].find(o => o.name === name);
  const parseKey = k => { const t = k.split('|'); return { st: t[1] || '', a: t[2] || '', b: t.slice(3).join('|') }; };
  const colorOfKey = key => { const q = parseKey(key), p = S.prefs[key], o = optOf('place', q.a), t = (p && p.c) || (q.st === 'Active' && o && o.type) || ''; return t ? (TYPE_COL[t] || '#888780') : (STATUS_COL[q.st] || '#888780'); };
  const typeOfKey = key => { const q = parseKey(key), p = S.prefs[key], o = optOf('place', q.a); return (p && p.c) || (q.st === 'Active' && o && o.type) || ''; };
  const stOf = r => { const w = statusOf(r && r.activity); return w !== 'Active' ? w : (r && r.status); };
  const boxKey = r => (!r || !r.status || !optOf('status', stOf(r))) ? 'pool' : 'b|' + stOf(r) + '|' + (r.place || '') + '|' + (r.activity || '');
  const stRank = x => x === 'Active' ? 0 : x === 'Maintenance' ? 2 : x === 'Service' ? 3 : x === 'Day OFF' ? 4 : x === 'Transportation Only' ? 5 : x === 'Driver Issue' ? 6 : 7;
  const boxKeys = () => {
    const set = new Set(S.extra);
    allVehicles().forEach(v => { const k = boxKey(effective(v._id)); if(k !== 'pool') set.add(k); });
    return [...set].sort((x, y) => { const px = S.prefs[x], py = S.prefs[y], sx = px && px.s > 0, sy = py && py.s > 0;
      if(sx && sy) return px.s - py.s; if(sx) return -1; if(sy) return 1;
      const a = parseKey(x), c = parseKey(y); return stRank(a.st) - stRank(c.st) || placeIdx(a.a) - placeIdx(c.a) || nat(a.a, c.a) || nat(a.b, c.b); });
  };
  const persistPrefs = () => sb.rpc('loc_set_boxes', { p_rows: Object.entries(S.prefs).map(([k, v]) => ({ k, s: v.s || 0, c: v.c || '' })) }).then(r => { if(r.error){ S.err = r.error.message; paintBoard(); } });
  const rank = r => { const t = r && stOf(r); return !r || !t ? 4 : t === 'Active' ? 0 : t === 'Day OFF' ? 1 : t === 'Rented Out' ? 3 : 2; };
  const placeIdx = n => { const i = S.opts.place.findIndex(p => p.name === n); return i < 0 ? 99 : i; };

  async function fetchOpts(){
    const { data, error } = await sb.from('loc_options').select('*').order('sort');
    if(error) throw error;
    S.opts = { place: [], status: [], activity: [] };
    data.filter(o => o.active && S.opts[o.kind]).forEach(o => S.opts[o.kind].push(o));
    const bx = await sb.from('loc_boxes').select('*'); S.prefs = {}; (bx.data || []).forEach(r => { S.prefs[r.box_key] = { s: r.sort || 0, c: r.ctype || '' }; });
  }
  async function fetchDays(){
    const ms = S.cm + '-01', from = ms < addD(S.day, -31) ? ms : addD(S.day, -31), me = addD(ms.slice(0, 7) === S.day.slice(0, 7) ? S.day : ms, 0);
    const to = todayD(); let all = [], f = 0;
    for(;;){
      const { data, error } = await sb.from('loc_days').select('*').eq('env', ENV).gte('day', from).lte('day', to).range(f, f + 999);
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

  function sortedRows(chip){
    return vehicles(chip).map(v => ({ v, r: effective(v._id) })).sort((a, b) => (a.v.cls < b.v.cls ? -1 : a.v.cls > b.v.cls ? 1 : 0) || rank(a.r) - rank(b.r) || placeIdx(a.r && a.r.place) - placeIdx(b.r && b.r.place) || nat(a.v.plate, b.v.plate));
  }
  const shortName = n => { const t = String(n || '').trim().split(/\s+/); return t.length > 2 ? t.slice(0, 2).join(' ') : t.join(' '); };

  function calendar(){
    const [y, m] = S.cm.split('-').map(Number), first = new Date(Date.UTC(y, m - 1, 1)), lead = (first.getUTCDay() + 6) % 7, dim = new Date(Date.UTC(y, m, 0)).getUTCDate();
    const tod = todayD(); let cells = '';
    for(let i = 0; i < lead; i++) cells += '<span></span>';
    for(let d = 1; d <= dim; d++){
      const ds = S.cm + '-' + String(d).padStart(2, '0'), fut = ds > tod, rows = S.days[ds] ? Object.values(S.days[ds]) : [];
      const dot = rows.length ? (rows.some(r => r.locked) ? 'sv' : 'dr') : '';
      cells += `<button type="button" class="dc ${ds === tod ? 'today' : ''} ${ds === S.day ? 'pick' : ''} ${fut ? 'fut' : ''}" data-a="day" data-d="${ds}" ${fut ? 'disabled' : ''} aria-label="${longD(ds)}">${d}${dot ? '<i class="' + dot + '"></i>' : ''}</button>`;
    }
    return `<div class="dl-pop"><div class="dh"><button type="button" class="dn" data-a="mprev" aria-label="Previous month">&#8249;</button><b>${MONL[m - 1]} ${y}</b><button type="button" class="dn" data-a="mnext" aria-label="Next month">&#8250;</button></div>
      <div class="dg">${['M','T','W','T','F','S','S'].map(x => '<em>' + x + '</em>').join('')}${cells}</div>
      <div class="dl-sm" style="margin-top:6px"><i class="sv" style="display:inline-block;width:6px;height:6px;border-radius:50%;background:#1D9E75"></i> saved &nbsp; <i class="dr" style="display:inline-block;width:6px;height:6px;border-radius:50%;background:#EF9F27"></i> not locked</div></div>`;
  }

  function cardHtml(v, r, can){
    const sv = rowOf(S.day, v._id), lk = sv && sv.locked, drag = can && (!lk || isAdmin());
    const col = CLS_COL[v.cls] || '#888780';
    const tip = v.plate + (v.driver ? ' · ' + v.driver : '') + ((v.kids && v.kids.length) ? ' · pulling ' + v.kids.join(', ') : '') + (r && r.activity ? ' · ' + r.activity : '') + (lk ? ' · saved' : '');
    return `<div class="dl-card${S.pick === v._id ? ' pick' : ''}${S.draft[v._id] ? ' dirty' : ''}" ${drag ? 'draggable="true"' : ''} data-vid="${v._id}" style="border-left-color:${col}" title="${e(tip)}">${e(v.plate)}${(v.kids && v.kids.length) ? ' <span class="dl-sm">+tr</span>' : ''}${drag ? '<b class="dl-ed" data-a="editc" data-vid="' + v._id + '" title="Note">&#9998;</b>' : ''}<i>${e(shortName(v.driver) || 'No driver')}</i>${r && r.note ? '<i class="dl-nt">' + e(r.note) + '</i>' : ''}</div>`;
  }
  const boxRows = key => sortedRows(S.chip).filter(x => boxKey(x.r) === key);
  const colorPick = (name, cur) => '<span class="dl-cols">' + TYPES.map(t => `<label title="${t[0]}"><input type="radio" name="${name}" value="${t[0]}"${cur === t[0] ? ' checked' : ''}><i style="background:${t[1]}"></i></label>`).join('') + '</span>';
  function boxEditHtml(){ const q = parseKey(S.bedit);
    return `<div class="dl-note"><b>Edit box</b><label for="dlBs">Location:</label><input id="dlBs" type="text" maxlength="60" value="${e(q.a)}"><label for="dlBt">Activity:</label><input id="dlBt" type="text" maxlength="120" value="${e(q.b)}" placeholder="Activity (Maintenance, Service, Day OFF, Transportation Only, Rented Out, Driver Issue set the status)"><label>Colour:</label>${colorPick('dlBc', typeOfKey(S.bedit))}<button class="dl-b" data-a="boxeditok">OK</button><button class="dl-b" data-a="boxeditno">Cancel</button></div>`; }
  function boxDelHtml(){ const q = parseKey(S.bdel), n = boxRows(S.bdel).length, nm = q.a || q.st;
    return n ? `<div class="dl-note"><b>${e(nm)}${q.b ? ' / ' + e(q.b) : ''}</b> still has ${n} truck${n === 1 ? '' : 's'}. Move them to another box first.<button class="dl-b" data-a="boxdelno">OK</button></div>`
      : `<div class="dl-note"><b>Delete ${e(nm)}${q.b ? ' / ' + e(q.b) : ''}?</b><button class="dl-b" data-a="boxdelyes">Yes, delete</button><button class="dl-b" data-a="boxdelno">Cancel</button></div>`; }
  function editHtml(){
    const v = allVehicles().find(x => x._id === S.edit), r = effective(S.edit) || {}; if(!v) return '';
    return `<div class="dl-note"><b>${e(v.plate)} · note</b><label for="dlEn">Note:</label><input id="dlEn" type="text" maxlength="200" value="${e(r.note || '')}" placeholder="e.g. Accident 29th Nov"><button class="dl-b" data-a="editok">OK</button><button class="dl-b" data-a="editno">Cancel</button></div>`;
  }
  function boxHtml(key, rows, can, cls){
    const mine = rows.filter(x => boxKey(x.r) === key), q = parseKey(key), pool = key === 'pool';
    const col = pool ? '#888780' : colorOfKey(key);
    const title = pool ? 'Not placed yet' : e(q.b || q.a || q.st), sub = pool || !(q.b && q.a) ? '' : '<small>' + e(q.a) + '</small>';
    const adm = !pool && isAdmin();
    const dots = adm ? `<span class="dl-dots"><button type="button" class="dl-3" data-a="boxmenu" data-k="${e(key)}" aria-label="Box options">&#8943;</button>${S.menu === key ? `<span class="dl-menu"><button type="button" data-a="boxedit" data-k="${e(key)}">Edit location and activity</button><span class="dl-cols">${TYPES.map(t => `<button type="button" class="dl-cb${typeOfKey(key) === t[0] ? ' on' : ''}" data-a="boxcol" data-k="${e(key)}" data-t="${t[0]}" title="${t[0]}" style="background:${t[1]}"></button>`).join('')}</span><button type="button" data-a="boxdel" data-k="${e(key)}">Delete box</button></span>` : ''}</span>` : '';
    return `<div class="dl-box ${cls || ''}" data-k="${e(key)}" style="--bc:${col}"><div class="bt"${adm ? ` draggable="true" data-bd="${e(key)}" title="Drag to move this box"` : ''}><div>${title}${sub}</div><span class="dl-r"><b style="background:${col}">${mine.length}</b>${dots}</span></div>${mine.length ? '<div class="dl-mix">' + mixHtml(mine) + '</div>' : ''}<div class="bc">${mine.map(x => cardHtml(x.v, x.r, can)).join('')}</div></div>`;
  }

  function status(){
    const rows = sortedRows(S.chip), unsaved = rows.filter(x => !rowOf(S.day, x.v._id)).length, savedN = rows.length - unsaved, lockedAny = rows.some(x => { const s = rowOf(S.day, x.v._id); return s && s.locked; });
    return !unsaved && lockedAny ? '<span class="dl-tag ok">Saved and locked</span>' : savedN ? `<span class="dl-tag warn">Saved, ${unsaved} not saved yet</span>` : '<span class="dl-tag warn">Not saved yet</span>';
  }
  function paintBars(){
    barHosts().forEach(([h, w]) => {
      if(!S.ready){ h.innerHTML = ''; return; }
      const can = canEdit(S.chip), setup = S.mode === 'setup';
      const chips = setup ? CHIPS.map(c => `<button type="button" class="dl-p ${S.chip === c[0] ? 'on' : ''}" data-a="chip" data-c="${c[0]}">${c[1]}</button>`).join('') : '';
      const right = setup
        ? status() + (S.xl ? '<button class="dl-b" data-a="xltoday">Today</button><button class="dl-b" data-a="xlmonth">This month</button><button class="dl-b" data-a="xl">Cancel</button>' : '<button class="dl-b" data-a="xl">Download Excel</button>') + (can ? '<button class="dl-p on" data-a="save"' + (S.busy ? ' disabled' : '') + '>Save day</button>' : '') + '<button class="dl-b" data-a="mode" data-m="view">Back to the map</button>'
        : '<span class="dl-sm">Viewing only</span> ' + status() + '<button class="dl-b" data-a="mode" data-m="setup">Set up this day</button>';
      h.innerHTML = `<div class="dl-tool">${setup ? '<b class="dl-day">' + longD(S.day) + '</b>' : '<button type="button" class="dl-date" data-a="calt" data-w="' + w + '" aria-haspopup="true">' + longD(S.day) + ' &#9662;</button>'}<button type="button" class="dl-p" data-a="today">Today</button>${setup ? '<span class="dl-gap"></span>' + chips + '<span class="dl-gap"></span><input id="dlFind" class="dl-find" type="search" placeholder="Truck no. or driver name" aria-label="Find a truck or driver" autocomplete="off" value="' + e(S.find) + '"><span id="dlFindN" class="dl-sm"></span>' : ''}<span class="dl-sp"></span>
        ${right}
        ${!setup && S.calOpen === w ? calendar() : ''}</div>
        ${ENV === 'test' ? `<div class="dl-testline">TEST VERSION: test records only. Nothing here changes the fleet.${isAdmin() && setup ? (S.clr ? ' <button class="dl-b" data-a="clearyes">Yes, clear all test days</button> <button class="dl-b" data-a="clearno">Cancel</button>' : ' <button class="dl-b" data-a="clear">Clear test days</button>') : ''}</div>` : ''}`;
    });
  }
  function applyMode(){
    const pg = document.getElementById('pgMap'), b = boardHost(); if(!pg || !b) return;
    const setup = S.mode === 'setup';
    Array.from(pg.children).forEach(c => { if(c.id === 'dayBar1') return; if(c === b){ c.hidden = !setup; return; } if(setup) c.setAttribute('data-dlh', '1'), c.hidden = true; else if(c.getAttribute('data-dlh')){ c.removeAttribute('data-dlh'); c.hidden = false; } });
  }

  /* Search: marks the matching cards and brings the first one into view. */
  function markFind(scroll){
    const host = boardHost(); if(!host) return;
    const q = String(S.find || '').trim().toLowerCase(), qp = q.replace(/\s+/g, ''), n = document.getElementById('dlFindN');
    let first = null, hits = 0;
    host.querySelectorAll('.dl-card').forEach(c => { const v = vById(+c.dataset.vid);
      const hit = !!q && !!v && (String(v.plate).toLowerCase().replace(/\s+/g, '').includes(qp) || String(v.driver || '').toLowerCase().includes(q));
      c.classList.toggle('found', hit); if(hit){ hits++; first = first || c; } });
    if(n) n.textContent = q ? (hits ? hits + ' found' : 'Not found') : '';
    if(scroll && first) first.scrollIntoView({ block: 'center', behavior: 'smooth' });
  }

  function paintBoard(){
    const host = boardHost(); if(!host) return;
    if(!S.ready){ host.innerHTML = '<p class="cap">' + (S.err ? e(S.err) : 'Loading the daily locations…') + '</p>'; return; }
    if(S.mode !== 'setup') return;
    const can = canEdit(S.chip), rows = sortedRows(S.chip), unit = S.chip === 'trucks' ? 'trucks' : 'vehicles';
    const lockedDirty = Object.keys(S.draft).some(id => { const r = rowOf(S.day, +id); return r && r.locked; });
    const dirty = Object.keys(S.draft).length, pool = rows.filter(x => boxKey(x.r) === 'pool').length;
    host.innerHTML = `<div class="dl-two"><aside class="dl-cal">${calendar()}</aside><div class="dl-main">
      <div class="dl-sum">${rows.length} ${unit} (${mixHtml(rows)}), ${rows.length - pool} placed${pool ? ', ' + pool + ' not placed' : ''}${dirty ? ', ' + dirty + ' moved' : ''}. Every card starts where it was on the last working day. Drag a card to another box, or tap a card and then a box.</div>
      ${S.err ? '<div class="dl-msg bad">' + e(S.err) + '</div>' : ''}${S.msg ? '<div class="dl-msg ok">' + e(S.msg) + '</div>' : ''}
      ${lockedDirty ? `<div class="dl-note"><label for="dlNote"><b>This day is saved.</b> Write why you are changing it (kept in the log):</label><input id="dlNote" type="text" value="${e(S.note)}" maxlength="200"></div>` : ''}
      ${S.edit ? editHtml() : ''}${S.bedit ? boxEditHtml() : ''}${S.bdel ? boxDelHtml() : ''}
      ${pool ? boxHtml('pool', rows, can, 'pool') : ''}
      <div class="dl-hd">Boxes</div>
      <div class="dl-grid">${boxKeys().map(k => boxHtml(k, rows, can)).join('')}</div>
      ${isAdmin() ? `<div class="dl-add"><label for="dlNs">New box:</label><input id="dlNs" type="text" maxlength="60" placeholder="Location, e.g. Fujairah"><input id="dlNt" type="text" maxlength="120" placeholder="Activity"><label>Colour:</label>${colorPick('dlNc', '')}<button class="dl-b" data-a="newbox">Add box</button></div>` : ''}</div></div>`;
    markFind();
  }

  function syncMap(){
    if(!window.MAPDAY) return;
    const m = {};
    allVehicles().forEach(v => { const r = effective(v._id); if(r && r.status) m[v.plate] = r.place || ''; });
    try{ window.MAPDAY.set(m); }catch(x){ console.warn('map', x); }
  }
  function mapClasses(c){ return c === 'all' ? [] : (CHIPS.find(x => x[0] === c) || CHIPS[0])[2]; }
  function paint(){ applyMode(); paintBars(); paintBoard(); if(S.ready) syncMap(); }

  function move(vid, key){
    const cur = effective(vid) || {}; if(boxKey(cur) === key || key === 'pool') return;
    const q = parseKey(key);
    { const ok = boxKey(cur); if(ok !== 'pool' && !S.extra.includes(ok)) S.extra.push(ok); }
    S.draft[vid] = { status: q.st, place: q.a, activity: q.b, note: '' };
    S.msg = ''; S.pick = null; S.edit = null; paint();
  }
  function reorder(from, to){
    if(from === to) return; const keys = boxKeys(), i = keys.indexOf(from), j = keys.indexOf(to); if(i < 0 || j < 0) return;
    keys.splice(i, 1); keys.splice(j, 0, from);
    keys.forEach((k, n) => { S.prefs[k] = Object.assign({ c: '' }, S.prefs[k], { s: n + 1 }); });
    persistPrefs(); paintBoard();
  }

  function collect(){
    const ids = new Set(Object.keys(S.draft).map(Number));
    vehicles(S.chip).forEach(v => { if(!rowOf(S.day, v._id) && effective(v._id) && effective(v._id).status) ids.add(v._id); });
    const out = [];
    ids.forEach(vid => { const r = effective(vid); if(r && r.status) out.push({ vehicle_id: vid, status: stOf(r), place: r.place || '', activity: r.activity || '', note: r.note || '' }); });
    return out;
  }
  async function save(){
    const rows = collect(), note = (document.getElementById('dlNote') || {}).value || S.note || '';
    S.note = note; S.msg = ''; S.err = '';
    if(!rows.length){ S.err = 'There is nothing to save.'; return paint(); }
    S.busy = true; paint();
    try{
      const r = await sb.rpc('loc_save', { p_env: ENV, p_day: S.day, p_rows: rows, p_note: note || null }); if(r.error) throw r.error;
      const l = await sb.rpc('loc_lock', { p_env: ENV, p_day: S.day, p_scope: scopeOf(S.chip) }); if(l.error) throw l.error;
      for(const nm of Object.keys(S.tmap)) await sb.rpc('loc_set_type', { p_name: nm, p_type: S.tmap[nm] });
      await fetchOpts();
      S.draft = {}; S.note = ''; await fetchDays();
      S.msg = `Saved. ${r.data.added} added, ${r.data.changed} changed, day locked.`;
    }catch(x){ S.err = x.message || String(x); }
    S.busy = false; paint();
  }
  async function download(which){
    S.xl = false;
    const to = todayD(), from = which === 'month' ? to.slice(0, 7) + '-01' : to;
    let all = [], f = 0;
    try{
      for(;;){
        const { data, error } = await sb.from('loc_days').select('*').eq('env', ENV).gte('day', from).lte('day', to).range(f, f + 999);
        if(error) throw error; all = all.concat(data); if(data.length < 1000) break; f += 1000;
      }
    }catch(x){ S.err = 'Could not load: ' + (x.message || x); return paint(); }
    const vs = vehicles(S.chip), byId = {}; vs.forEach(v => { byId[v._id] = v; });
    const days = {}; all.forEach(r => { if(byId[r.vehicle_id] && r.status) (days[r.day] = days[r.day] || []).push({ v: byId[r.vehicle_id], r }); });
    const keys = Object.keys(days).sort();
    if(!keys.length){ S.err = which === 'month' ? 'Nothing is saved this month yet.' : 'Today is not saved yet.'; return paint(); }
    const tabs = keys.map(d => ({ name: shortD(d), title: 'FALA FLEET LOCATIONS ' + longD(d),
      rows: days[d].sort((a, b) => (a.v.cls < b.v.cls ? -1 : a.v.cls > b.v.cls ? 1 : 0) || rank(a.r) - rank(b.r) || placeIdx(a.r.place) - placeIdx(b.r.place) || nat(a.v.plate, b.v.plate))
        .map(({ v, r }) => ({ plate: v.plate, type: v.type || v.cls, make: window.makeOf ? window.makeOf(v.model) : '', driver: r.driver_name || v.driver || 'No driver', status: stOf(r), place: r.place || '', activity: r.activity || '', note: r.note || '', accident: /accident/i.test(r.activity || '') })) }));
    const run = async () => {
      const bytes = await window.FalaLoc.make({ tabs });
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([bytes], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }));
      a.download = 'Truck Tracker ' + (which === 'month' ? from + ' to ' + to : to) + (S.chip === 'trucks' ? '' : ' ' + S.chip) + '.xlsx'; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
      paint();
    };
    if(window.FalaLoc) return run();
    const sc = document.createElement('script'); sc.src = 'xlloc.js'; sc.onload = run; sc.onerror = () => { S.err = 'Could not load the Excel maker.'; paint(); }; document.head.appendChild(sc);
  }
  async function act(a, t){
    if(a === 'calt'){ S.calOpen = S.calOpen === t.dataset.w ? '' : t.dataset.w; return paint(); }
    if(a === 'boxmenu'){ S.menu = S.menu === t.dataset.k ? '' : t.dataset.k; return paintBoard(); }
    if(a === 'boxedit'){ S.bedit = t.dataset.k; S.menu = ''; S.bdel = ''; return paintBoard(); }
    if(a === 'boxeditno'){ S.bedit = ''; return paintBoard(); }
    if(a === 'boxeditok'){ let old = S.bedit, q0 = parseKey(old), pl = ((document.getElementById('dlBs') || {}).value || '').trim(), ac = ((document.getElementById('dlBt') || {}).value || '').trim(), st = ac === q0.b ? q0.st : statusOf(ac); if(ac !== q0.b && st !== 'Active') ac = st;
      const ck = document.querySelector('input[name=dlBc]:checked'), ct = ck ? ck.value : '';
      if(!pl && st === 'Active'){ S.err = 'Type the location.'; return paintBoard(); } S.err = '';
      const nk = 'b|' + st + '|' + pl + '|' + ac, po = S.prefs[old];
      if(nk !== old){ boxRows(old).forEach(x => { S.draft[x.v._id] = { status: st, place: pl, activity: ac }; }); S.extra = S.extra.filter(k => k !== old); S.extra.push(nk); delete S.prefs[old]; }
      S.prefs[nk] = { s: po ? po.s : 0, c: ct || (po && po.c) || '' }; persistPrefs();
      S.bedit = ''; return paint(); }
    if(a === 'boxcol'){ const k = t.dataset.k; S.prefs[k] = Object.assign({ s: 0 }, S.prefs[k], { c: t.dataset.t }); persistPrefs(); S.menu = ''; return paintBoard(); }
    if(a === 'boxdel'){ S.bdel = t.dataset.k; S.menu = ''; S.bedit = ''; return paintBoard(); }
    if(a === 'boxdelno'){ S.bdel = ''; return paintBoard(); }
    if(a === 'boxdelyes'){ const k = S.bdel; S.extra = S.extra.filter(x => x !== k); delete S.prefs[k]; persistPrefs(); S.bdel = ''; return paint(); }
    if(a === 'editc'){ S.edit = +t.dataset.vid; S.pick = null; return paintBoard(); }
    if(a === 'editno'){ S.edit = null; return paintBoard(); }
    if(a === 'editok'){ const nt = ((document.getElementById('dlEn') || {}).value || '').trim(); S.draft[S.edit] = Object.assign({}, S.draft[S.edit], { note: nt }); S.edit = null; return paint(); }
    if(a === 'mode'){ S.mode = t.dataset.m; S.calOpen = ''; S.msg = ''; S.err = ''; S.rm = ''; return paint(); }
    if(a === 'day'){ S.calOpen = ''; S.day = t.dataset.d; S.cm = S.day.slice(0, 7); S.draft = {}; S.extra = []; S.edit = null; S.menu = ''; S.bedit = ''; S.bdel = ''; S.pick = null; S.msg = ''; return reload(); }
    if(a === 'today'){ S.calOpen = ''; S.day = todayD(); S.cm = S.day.slice(0, 7); S.draft = {}; S.extra = []; S.pick = null; S.msg = ''; return reload(); }
    if(a === 'mprev' || a === 'mnext'){ const [y, m] = S.cm.split('-').map(Number), d = new Date(Date.UTC(y, m - 1 + (a === 'mprev' ? -1 : 1), 1)); S.cm = d.toISOString().slice(0, 7); return reload(); }
    if(a === 'chip'){ S.chip = t.dataset.c; S.pick = null; S.msg = ''; return paint(); }
    if(a === 'newbox'){ let pl = ((document.getElementById('dlNs') || {}).value || '').trim(), ac = ((document.getElementById('dlNt') || {}).value || '').trim(), st = statusOf(ac), ck = document.querySelector('input[name=dlNc]:checked'); if(st !== 'Active') ac = st;
      if(!pl && st === 'Active'){ S.err = 'Type the location.'; return paint(); } S.err = '';
      const k = 'b|' + st + '|' + pl + '|' + ac; if(!S.extra.includes(k)) S.extra.push(k);
      if(ck){ S.prefs[k] = Object.assign({ s: 0 }, S.prefs[k], { c: ck.value }); persistPrefs(); }
      S.msg = 'Box added. Drag a truck into it.'; return paint(); }
    if(a === 'save') return save();
    if(a === 'xl'){ S.xl = !S.xl; return paint(); }
    if(a === 'xltoday') return download('today');
    if(a === 'xlmonth') return download('month');
    if(a === 'clear'){ S.clr = true; return paint(); }
    if(a === 'clearno'){ S.clr = false; return paint(); }
    if(a === 'clearyes'){ S.clr = false; const r = await sb.rpc('loc_test_clear'); if(r.error) S.err = r.error.message; else { S.msg = 'Test days cleared.'; S.draft = {}; await fetchDays(); } return paint(); }
    if(a === 'rm'){ S.rm = (document.getElementById('dlRm') || {}).value || ''; return paint(); }
    if(a === 'rmno'){ S.rm = ''; return paint(); }
    if(a === 'rmyes'){ const [k, nm] = S.rm.split('|'); S.rm = ''; const r = await sb.rpc('loc_remove_option', { p_kind: k, p_name: nm }); if(r.error){ S.err = r.error.message; return paint(); } S.err = ''; S.extra = S.extra.filter(x => !x.split('|').includes(nm)); S.msg = nm + ' removed from the lists. Saved days keep it.'; await fetchOpts(); return paint(); }
    if(a === 'addbox'){ const nm = (document.getElementById('dlNew') || {}).value || '', k = (document.getElementById('dlNewK') || {}).value || 'place';
      if(!nm.trim()){ S.err = 'Type the name of the box.'; return paint(); }
      const col = PALETTE[S.opts[k].length % PALETTE.length]; const r = await sb.rpc('loc_add_option', { p_kind: k, p_name: nm, p_color: col });
      if(r.error){ S.err = r.error.message; return paint(); } S.err = ''; S.msg = nm.trim() + ' added.'; await fetchOpts(); return paint(); }
  }
  const inside = el => { const b = boardHost(); return (b && b.contains(el)) || barHosts().some(x => x[0].contains(el)); };
  document.addEventListener('click', ev => {
    if(S.calOpen && !ev.target.closest('.dl-pop') && !ev.target.closest('[data-a=calt]')){ S.calOpen = ''; paintBars(); }
    if(S.menu && !ev.target.closest('.dl-dots')){ S.menu = ''; paintBoard(); }
    if(!inside(ev.target)) return;
    const b = ev.target.closest('[data-a]'); if(b){ ev.preventDefault(); act(b.dataset.a, b); return; }
    const c = ev.target.closest('.dl-card'); if(c){ const id = +c.dataset.vid; if(canEdit(S.chip)){ S.pick = S.pick === id ? null : id; paintBoard(); } return; }
    const bx = ev.target.closest('.dl-box'); if(bx && S.pick != null && canEdit(S.chip)) move(S.pick, bx.dataset.k);
  });
  document.addEventListener('dragstart', ev => { const c = ev.target.closest && ev.target.closest('.dl-card'); if(c && inside(c)){ ev.dataTransfer.setData('text/plain', c.dataset.vid); return; } const h = ev.target.closest && ev.target.closest('.bt[data-bd]'); if(h && inside(h)) ev.dataTransfer.setData('text/plain', 'box:' + h.dataset.bd); });
  document.addEventListener('dragover', ev => { const bx = ev.target.closest && ev.target.closest('.dl-box'); if(bx && inside(bx)){ ev.preventDefault(); bx.classList.add('over'); } });
  document.addEventListener('dragleave', ev => { const bx = ev.target.closest && ev.target.closest('.dl-box'); if(bx) bx.classList.remove('over'); });
  document.addEventListener('drop', ev => { const bx = ev.target.closest && ev.target.closest('.dl-box'); if(!bx || !inside(bx)) return; ev.preventDefault(); bx.classList.remove('over');
    const d = ev.dataTransfer.getData('text/plain'); if(d.startsWith('box:')){ if(isAdmin()) reorder(d.slice(4), bx.dataset.k); return; }
    const id = +d; if(id && canEdit(S.chip)) move(id, bx.dataset.k); });
  document.addEventListener('input', ev => { if(ev.target.id === 'dlNote') S.note = ev.target.value; if(ev.target.id === 'dlFind'){ S.find = ev.target.value; markFind(true); } });
  window.openDaily = function(){ reload(); };
})();
