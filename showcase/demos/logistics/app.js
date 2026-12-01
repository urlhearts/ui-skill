const DEMO_ROOT = document.documentElement.dataset.demoRoot || '';
/* Northline Cold Chain Desk — local-only reefer investigation demo */
(() => {
  'use strict';

  const STORE_KEY = 'northline.desk.v1';

  const LOADS = [
    {
      id: 'NL-2841', lane: 'Valencia → Rotterdam', product: 'Strawberries', pallets: 12,
      setpoint: 2.0, reading: 6.8, status: 'Excursion', delay: '3h 20m', delayShort: '+3h 20m',
      routeWindow: '02:10—17:40', unit: '04-118-92', cargo: 'Door seal check required',
      event: { title: 'Door-open interval', confidence: 'Measured', cause: 'Door seal compression loss allowed an 11-minute open interval. The reading is measured; the cause remains an inference until a physical check is logged.' },
      stops: [
        { time: '02:10', place: 'Valencia', area: 'Origin', temp: 2.0, state: 'stable', tag: 'loaded within band', note: 'Loaded within 0.2°C of setpoint. Seal inspection signed at origin.' },
        { time: '03:02', place: 'Cold hub 01', area: 'Cold hub 01', temp: 2.1, state: 'stable', tag: 'short door cycle', note: 'Door cycle held for 6 minutes. Temperature recovered inside tolerance.' },
        { time: '04:18', place: 'Cold hub 02', area: 'Cold hub 02', temp: 6.8, state: 'excursion', tag: 'door-open interval', note: 'Door-open interval lasted 11 minutes. Peak reading measured at 6.8°C.' },
        { time: '17:40', place: 'Rotterdam', area: 'Destination', temp: 4.2, state: 'watch', tag: 'late arrival', note: 'Arrived 3h 20m late. Cargo inspection recommended before release.' }
      ]
    },
    {
      id: 'NL-3092', lane: 'Lisbon → Hamburg', product: 'Leafy greens', pallets: 16,
      setpoint: 1.0, reading: 2.1, status: 'Stable', delay: 'On time', delayShort: 'On time',
      routeWindow: '01:40—16:20', unit: '02-771-18', cargo: 'Release on normal checks',
      event: { title: 'No excursion measured', confidence: 'Measured', cause: 'Every temperature reading stayed inside the demo tolerance band. No door interval exceeded four minutes. No physical check is required.' },
      stops: [
        { time: '01:40', place: 'Lisbon', area: 'Origin', temp: 1.0, state: 'stable', tag: 'pre-cool verified', note: 'Loaded at setpoint. Pre-cool record attached to the manifest.' },
        { time: '05:25', place: 'Cold hub 01', area: 'Cold hub 01', temp: 1.4, state: 'stable', tag: 'short door cycle', note: 'Short door cycle. Recovery within 12 minutes.' },
        { time: '09:10', place: 'Cold hub 02', area: 'Cold hub 02', temp: 2.1, state: 'stable', tag: 'highest reading', note: 'Highest reading of the journey, still inside tolerance.' },
        { time: '16:20', place: 'Hamburg', area: 'Destination', temp: 1.7, state: 'stable', tag: 'on time', note: 'Arrived on time. No temperature exception recorded.' }
      ]
    },
    {
      id: 'NL-3175', lane: 'Almería → Paris', product: 'Peppers', pallets: 14,
      setpoint: 4.0, reading: 3.7, status: 'Watch', delay: '0h 48m', delayShort: '+0h 48m',
      routeWindow: '06:05—21:15', unit: '07-204-63', cargo: 'Check bay queue record',
      event: { title: 'Partial door cycle', confidence: 'Measured', cause: 'A 7-minute door interval produced a brief rise, followed by a full recovery. The cause is logged as a loading-bay delay, not a refrigeration fault.' },
      stops: [
        { time: '06:05', place: 'Almería', area: 'Origin', temp: 4.0, state: 'stable', tag: 'upper edge of band', note: 'Loaded at the upper edge of the tolerance band.' },
        { time: '09:30', place: 'Cold hub 01', area: 'Cold hub 01', temp: 3.7, state: 'stable', tag: 'door cycle', note: 'Door cycle 7 minutes. Reading briefly left tolerance.' },
        { time: '13:48', place: 'Cold hub 02', area: 'Cold hub 02', temp: 4.4, state: 'watch', tag: 'bay queue', note: 'Recovery complete. Departure held 48 minutes for a bay queue.' },
        { time: '21:15', place: 'Paris', area: 'Destination', temp: 3.9, state: 'stable', tag: 'usable reading', note: 'Arrived 48 minutes late. Temperature remained usable.' }
      ]
    },
    {
      id: 'NL-2806', lane: 'Naples → Antwerp', product: 'Buffalo mozzarella', pallets: 8,
      setpoint: 3.0, reading: 7.9, status: 'Excursion', delay: '5h 05m', delayShort: '+5h 05m',
      routeWindow: '00:25—18:30', unit: '01-998-44', cargo: 'Hold for unit inspection',
      event: { title: 'Cooling unit cycling fault', confidence: 'Inferred', cause: 'The unit cycled below target for 26 minutes. Sensor data is measured; the compressor fault is inferred and should be checked before the next load.' },
      stops: [
        { time: '00:25', place: 'Naples', area: 'Origin', temp: 3.0, state: 'stable', tag: 'unit test passed', note: 'Loaded at setpoint with a verified unit test.' },
        { time: '04:12', place: 'Cold hub 01', area: 'Cold hub 01', temp: 4.5, state: 'watch', tag: 'first drift', note: 'Unit began short cycling. First drift above setpoint.' },
        { time: '08:05', place: 'Cold hub 02', area: 'Cold hub 02', temp: 7.9, state: 'excursion', tag: 'cooling gap', note: 'Peak reading measured during a 26-minute cooling gap.' },
        { time: '18:30', place: 'Antwerp', area: 'Destination', temp: 6.1, state: 'watch', tag: 'quality review', note: 'Arrived 5h 05m late. Hold for quality review.' }
      ]
    },
    {
      id: 'NL-3308', lane: 'Valencia → Milan', product: 'Blueberries', pallets: 10,
      setpoint: 2.0, reading: 2.6, status: 'Watch', delay: '0h 12m', delayShort: '+0h 12m',
      routeWindow: '03:15—19:30', unit: '05-322-07', cargo: 'Confirm recovery at hub 02',
      event: { title: 'Short door cycle', confidence: 'Measured', cause: 'A four-minute door cycle lifted the peak to 3.1°C. The reading returned inside band before departure. The cause is consistent with a routine pallet check.' },
      stops: [
        { time: '03:15', place: 'Valencia', area: 'Origin', temp: 2.0, state: 'stable', tag: 'loaded at setpoint', note: 'Loaded at setpoint with a clean pre-cool record.' },
        { time: '07:40', place: 'Cold hub 01', area: 'Cold hub 01', temp: 3.1, state: 'watch', tag: 'short door cycle', note: 'Four-minute door cycle. Peak stayed below the upper tolerance edge.' },
        { time: '12:02', place: 'Cold hub 02', area: 'Cold hub 02', temp: 2.6, state: 'stable', tag: 'recovery confirmed', note: 'Recovery confirmed before departure.' },
        { time: '19:30', place: 'Milan', area: 'Destination', temp: 2.4, state: 'stable', tag: 'on time', note: 'Arrived 12 minutes late. No further action required.' }
      ]
    },
    {
      id: 'NL-2950', lane: 'Bergen → Oslo', product: 'Salmon fillets', pallets: 6,
      setpoint: 0.5, reading: 0.9, status: 'Stable', delay: 'On time', delayShort: 'On time',
      routeWindow: '23:10—13:15', unit: '03-604-25', cargo: 'Release on normal checks',
      event: { title: 'Stable cold recovery', confidence: 'Measured', cause: 'A short door cycle at cold hub 02 produced a 0.4°C rise and a full recovery. The load stayed inside its narrow band throughout.' },
      stops: [
        { time: '23:10', place: 'Bergen', area: 'Origin', temp: 0.5, state: 'stable', tag: 'loaded at setpoint', note: 'Loaded at setpoint with a verified cold-store handover.' },
        { time: '02:20', place: 'Cold hub 01', area: 'Cold hub 01', temp: 0.6, state: 'stable', tag: 'stable transfer', note: 'Transfer completed without a sustained rise.' },
        { time: '06:50', place: 'Cold hub 02', area: 'Cold hub 02', temp: 1.4, state: 'stable', tag: 'short door cycle', note: 'Short door cycle measured, followed by a full recovery.' },
        { time: '13:15', place: 'Oslo', area: 'Destination', temp: 0.9, state: 'stable', tag: 'on time', note: 'Arrived on time. No exception recorded.' }
      ]
    }
  ];

  const FILTER_ORDER = { Excursion: 0, Watch: 1, Stable: 2 };
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  function readStore() {
    try {
      const parsed = JSON.parse(window.localStorage.getItem(STORE_KEY) || '{}');
      return { loadId: typeof parsed.loadId === 'string' ? parsed.loadId : 'NL-2841', checks: Array.isArray(parsed.checks) ? parsed.checks : [], stopByLoad: parsed.stopByLoad && typeof parsed.stopByLoad === 'object' ? parsed.stopByLoad : {} };
    } catch (_error) {
      return { loadId: 'NL-2841', checks: [], stopByLoad: {} };
    }
  }

  let store = readStore();
  const state = { query: '', filter: 'all', stopIndex: 2 };

  function saveStore() {
    try { window.localStorage.setItem(STORE_KEY, JSON.stringify(store)); } catch (_error) { /* local demo only */ }
  }

  function byId(id) { return LOADS.find((load) => load.id === id); }
  function selectedFromUrl() {
    const value = new URLSearchParams(window.location.search).get('load');
    return value && byId(value) ? value : '';
  }
  function selectLoad(id, persist = true) {
    if (!byId(id)) return;
    store.loadId = id;
    if (persist) saveStore();
  }
  function statusClass(status) {
    return status === 'Excursion' ? 'state--excursion' : status === 'Watch' ? 'state--watch' : 'state--stable';
  }
  function stateTag(status, label = status) {
    const span = document.createElement('span');
    span.className = `state ${statusClass(status)}`;
    span.textContent = label;
    return span;
  }
  function text(tag, className, value) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    node.textContent = value;
    return node;
  }
  function formatRise(stop, load) {
    const value = stop.temp - load.setpoint;
    return `${value >= 0 ? '+' : ''}${value.toFixed(1)}°C`;
  }
  function minutesBetween(start, end) {
    const toMin = (value) => { const [h, m] = value.split(':').map(Number); return h * 60 + m; };
    let diff = toMin(end) - toMin(start);
    if (diff < 0) diff += 24 * 60;
    return diff;
  }
  function durationLabel(minutes) {
    const h = Math.floor(minutes / 60);
    const m = minutes % 60;
    return h ? `${h}h ${String(m).padStart(2, '0')}m` : `${m}m`;
  }
  function setCurrent(load) {
    $$('.queue-row').forEach((row) => {
      row.setAttribute('aria-current', row.dataset.load === load.id ? 'true' : 'false');
    });
  }

  /* Home */
  function initHome() {
    const id = selectedFromUrl() || store.loadId || 'NL-2841';
    const load = byId(id) || LOADS[0];
    selectLoad(load.id);
    $('#hero-load').textContent = load.id;
    $('#hero-state').textContent = load.status.toUpperCase();
    $('#hero-lane').textContent = load.lane;
    $('#hero-product').textContent = load.product;
    $('#hero-temp').textContent = `${load.reading.toFixed(1)}°C`;
    $('#hero-setpoint').textContent = `${load.setpoint.toFixed(1)}°C`;
    $('#hero-delay').textContent = load.delay;
    const route = $('#hero-route');
    route.innerHTML = '';
    load.stops.forEach((stop, index) => {
      const item = document.createElement('span');
      item.className = `mini-stop${stop.state === 'excursion' ? ' is-alarm' : ''}`;
      const strong = document.createElement('strong');
      strong.textContent = stop.time;
      item.append(strong, document.createTextNode(stop.place));
      if (index === 2) item.setAttribute('aria-label', `${stop.time} ${stop.place}, peak reading ${stop.temp.toFixed(1)} degrees`);
      route.appendChild(item);
    });

    const queue = $('#home-queue');
    queue.innerHTML = '';
    [...LOADS].sort((a, b) => FILTER_ORDER[a.status] - FILTER_ORDER[b.status] || a.id.localeCompare(b.id)).slice(0, 3).forEach((load) => {
      const row = document.createElement('a');
      row.className = 'queue-row';
      row.href = DEMO_ROOT + `/loads/nl-2841/?load=${load.id}`;
      row.dataset.load = load.id;
      const idCell = text('span', 'queue-id', load.id);
      const lane = text('span', 'queue-lane', load.lane);
      lane.appendChild(text('small', '', `${load.product} · ${load.pallets} pallets`));
      const reading = text('span', 'queue-reading', `${load.reading.toFixed(1)}°C`);
      reading.appendChild(text('small', '', `setpoint ${load.setpoint.toFixed(1)}°C`));
      const delay = text('span', 'queue-delay', load.delayShort);
      const go = text('span', 'queue-go', '↗');
      go.setAttribute('aria-hidden', 'true');
      row.append(idCell, lane, reading, delay, stateTag(load.status), go);
      queue.appendChild(row);
    });
    $('#queue-foot-count').textContent = `3 of ${LOADS.length} loads shown`;
    setCurrent(load);
  }

  /* Loads */
  function renderLoads() {
    const term = state.query.trim().toLowerCase();
    const matches = LOADS.filter((load) => {
      const haystack = `${load.id} ${load.lane} ${load.product} ${load.unit}`.toLowerCase();
      return (state.filter === 'all' || load.status === state.filter) && (!term || haystack.includes(term));
    }).sort((a, b) => FILTER_ORDER[a.status] - FILTER_ORDER[b.status] || a.id.localeCompare(b.id));

    const list = $('#load-rows');
    list.innerHTML = '';
    matches.forEach((load) => {
      const row = document.createElement('a');
      row.className = 'load-row';
      row.href = DEMO_ROOT + `/loads/nl-2841/?load=${load.id}`;
      row.dataset.load = load.id;
      row.append(text('span', 'id', load.id));
      const lane = text('span', 'lane', load.lane);
      lane.appendChild(text('small', '', `${load.product} · ${load.pallets} pallets`));
      const product = text('span', 'product', `Reefer ${load.unit}`);
      product.appendChild(text('small', '', load.cargo));
      const temp = text('span', 'temp', `${load.reading.toFixed(1)}°C`);
      temp.appendChild(text('small', '', `setpoint ${load.setpoint.toFixed(1)}°C`));
      row.append(lane, product, temp, text('span', 'delay', load.delay), stateTag(load.status), text('span', 'go', '↗'));
      list.appendChild(row);
    });
    $('#load-empty').hidden = matches.length > 0;
    $('#catalog-count').textContent = `${matches.length} load${matches.length === 1 ? '' : 's'} · ${state.filter === 'all' ? 'full manifest' : state.filter.toLowerCase()}`;
    renderLaneBoard(matches);
    renderChecks();
  }

  function renderLaneBoard(loads) {
    const board = $('#lane-board');
    if (!board) return;
    board.innerHTML = '';
    loads.forEach((load) => {
      const row = document.createElement('div');
      row.className = 'lane-row';
      row.style.setProperty('--state-color', load.status === 'Excursion' ? '#ff6a2b' : load.status === 'Watch' ? '#e9ce72' : '#79c4c3');
      row.appendChild(text('span', 'lane-id', load.id));
      const path = document.createElement('div');
      path.className = 'load-path';
      const peakIndex = load.stops.reduce((best, stop, index) => stop.temp > load.stops[best].temp ? index : best, 0);
      load.stops.forEach((stop, index) => {
        const node = document.createElement('span');
        node.className = `lane-node${index === peakIndex ? ' is-peak' : ''}`;
        node.append(text('strong', '', stop.time), document.createTextNode(stop.place));
        path.appendChild(node);
      });
      row.append(path, stateTag(load.status, load.status));
      board.appendChild(row);
    });
    if (!loads.length) board.appendChild(text('p', 'empty-row', 'No routes match this cut.'));
  }

  function renderChecks() {
    const list = $('#check-list');
    const summary = $('#checks-summary');
    if (!list || !summary) return;
    list.innerHTML = '';
    const checks = [...store.checks].sort((a, b) => b.createdAt - a.createdAt);
    summary.textContent = checks.length ? `${checks.length} local check${checks.length === 1 ? '' : 's'} stored in this browser.` : 'No local checks yet. Open a dossier and log what you can verify.';
    if (!checks.length) {
      list.appendChild(text('p', 'check-empty', 'Nothing written in this session.'));
      return;
    }
    checks.forEach((check) => {
      const item = document.createElement('div');
      item.className = 'check-item';
      item.appendChild(text('strong', '', `${check.loadId} · ${check.ref}`));
      item.appendChild(text('p', '', check.note));
      list.appendChild(item);
    });
  }

  function initLoads() {
    const search = $('#load-search');
    search.addEventListener('input', (event) => { state.query = event.target.value; renderLoads(); });
    $$('.filter').forEach((button) => {
      button.addEventListener('click', () => {
        state.filter = button.dataset.filter;
        $$('.filter').forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
        renderLoads();
      });
    });
    renderLoads();
  }

  /* Detail */
  function tracePath(load) {
    const values = load.stops.map((stop) => stop.temp);
    const low = Math.min(load.setpoint, ...values) - 1;
    const high = Math.max(load.setpoint, ...values) + 1;
    const y = (temp) => 250 - ((temp - low) / (high - low || 1)) * 220;
    const points = load.stops.map((stop, index) => [42 + index * 200, y(stop.temp)]);
    let d = `M${points[0][0]} ${points[0][1]}`;
    for (let index = 1; index < points.length; index += 1) {
      const [x0, y0] = points[index - 1];
      const [x1, y1] = points[index];
      d += ` L${x0 + 58} ${y0} L${x1 - 58} ${y1} L${x1} ${y1}`;
    }
    const circles = points.map(([x, y], index) => `<circle cx="${x}" cy="${y}" r="${index === 2 ? 7 : 4}"></circle>`).join('');
    return { d, circles };
  }

  function currentStop(load) {
    return load.stops[Math.max(0, Math.min(state.stopIndex, load.stops.length - 1))];
  }

  function renderDetail(load) {
    document.title = `${load.id} reefer dossier · Northline Cold Chain Desk`;
    $('#dossier-id').textContent = load.id;
    $('#dossier-lane').textContent = load.lane;
    $('#dossier-product').textContent = `${load.product} · ${load.pallets} pallets`;
    $('#dossier-window').textContent = `Route window ${load.routeWindow}`;
    $('#dossier-state').textContent = `${load.status} · ${load.delay === 'On time' ? 'on time' : `${load.delay} delay`}`;
    $('#dossier-temp').textContent = `${load.reading.toFixed(1)}°C`;
    $('#dossier-setpoint').textContent = `Setpoint ${load.setpoint.toFixed(1)}°C · ${formatRise({ temp: load.reading }, load)} over band`;
    $('#dossier-unit').textContent = `Unit ${load.unit} · ${load.cargo}`;
    $('.dossier-hero').dataset.load = load.id;
    $('#stage-code').textContent = `REEFER / ${load.id}`;
    $('#stage-lane').textContent = load.lane;
    $('#stage-meta').textContent = `${load.product} · setpoint ${load.setpoint.toFixed(1)}°C · ${load.delay === 'On time' ? 'on time' : `${load.delay} delay`}`;
    $('#reefer-code').textContent = `${load.id} / UNIT ${load.unit}`;
    $('#reefer-peak').textContent = `${load.reading.toFixed(1)}°C PEAK`;
    $('#evidence-load').textContent = load.id;
    $('#evidence-title').textContent = load.event.title;
    $('#evidence-confidence').textContent = load.event.confidence;
    $('#evidence-delay').textContent = load.delay;
    $('#evidence-note').textContent = load.event.cause;

    const strip = $('#stop-strip');
    strip.innerHTML = '';
    const peakIndex = load.stops.reduce((best, stop, index) => stop.temp > load.stops[best].temp ? index : best, 0);
    load.stops.forEach((stop, index) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = `stop${index === peakIndex ? ' is-peak' : ''}`;
      button.dataset.index = String(index);
      button.setAttribute('aria-pressed', String(index === state.stopIndex));
      button.append(text('time', '', stop.time), text('strong', '', stop.place), text('small', '', `${stop.area} · ${stop.temp.toFixed(1)}°C`));
      strip.appendChild(button);
    });

    const trace = tracePath(load);
    const svg = $('#detail-trace');
    svg.innerHTML = `<path class="trace-dash" d="${trace.d}"></path><path d="${trace.d}"></path>${trace.circles}`;
    renderStop(load);
    renderHistory(load);
  }

  function renderStop(load) {
    const stop = currentStop(load);
    $('#stop-title').textContent = `${stop.place} · ${stop.tag}`;
    $('#stop-note').textContent = stop.note;
    $('#stop-temp').textContent = `${stop.temp.toFixed(1)}°C`;
    $('#stop-rise').textContent = formatRise(stop, load);
    $('#stop-elapsed').textContent = durationLabel(minutesBetween(load.stops[0].time, stop.time));
    $('#evidence-time').textContent = stop.time;
    $('#evidence-stop').textContent = stop.place;
    $('#evidence-rise').textContent = formatRise(stop, load);
    $$('.stop').forEach((button) => button.setAttribute('aria-pressed', String(Number(button.dataset.index) === state.stopIndex)));
  }

  function renderHistory(load) {
    const list = $('#history-list');
    const checks = store.checks.filter((check) => check.loadId === load.id).sort((a, b) => b.createdAt - a.createdAt);
    list.innerHTML = '';
    if (!checks.length) {
      list.appendChild(text('p', 'check-empty', 'No local checks for this load yet.'));
      return;
    }
    checks.forEach((check) => {
      const item = document.createElement('div');
      item.className = 'history-item';
      item.appendChild(text('time', '', `${check.ref} · ${new Date(check.createdAt).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })}`));
      item.appendChild(text('p', '', check.note));
      const clear = document.createElement('button');
      clear.type = 'button';
      clear.dataset.clearCheck = check.id;
      clear.textContent = 'Clear';
      clear.setAttribute('aria-label', `Clear check ${check.ref}`);
      item.appendChild(clear);
      list.appendChild(item);
    });
  }

  function resetForm() {
    const form = $('#check-form');
    const success = $('#check-success');
    const note = $('#dispatch-note');
    const error = $('#note-error');
    if (!form) return;
    form.hidden = false;
    success.hidden = true;
    note.value = '';
    note.removeAttribute('aria-invalid');
    error.hidden = true;
    $('#log-button').disabled = false;
    $('#log-label').textContent = 'Log local check';
    $('#form-status').textContent = '';
  }

  function renderOtherLoads(load) {
    const container = $('#other-loads');
    if (!container) return;
    container.innerHTML = '';
    const others = [...LOADS].filter((item) => item.id !== load.id)
      .sort((a, b) => FILTER_ORDER[a.status] - FILTER_ORDER[b.status] || a.id.localeCompare(b.id)).slice(0, 3);
    others.forEach((item) => {
      const row = document.createElement('a');
      row.className = 'queue-row';
      row.href = DEMO_ROOT + `/loads/nl-2841/?load=${item.id}`;
      const lane = text('span', 'queue-lane', item.lane);
      lane.appendChild(text('small', '', item.product));
      const reading = text('span', 'queue-reading', `${item.reading.toFixed(1)}°C`);
      reading.appendChild(text('small', '', `setpoint ${item.setpoint.toFixed(1)}°C`));
      row.append(text('span', 'queue-id', item.id), lane, reading, text('span', 'queue-delay', item.delayShort), stateTag(item.status), text('span', 'queue-go', '↗'));
      container.appendChild(row);
    });
  }

  function initDetail() {
    const id = selectedFromUrl() || store.loadId || 'NL-2841';
    const load = byId(id) || LOADS[0];
    selectLoad(load.id);
    state.stopIndex = Number(store.stopByLoad[load.id] || 2);
    state.stopIndex = Math.max(0, Math.min(state.stopIndex, load.stops.length - 1));
    renderDetail(load);
    renderOtherLoads(load);

    $('#stop-strip').addEventListener('click', (event) => {
      const button = event.target.closest('.stop');
      if (!button) return;
      state.stopIndex = Number(button.dataset.index);
      store.stopByLoad[load.id] = state.stopIndex;
      saveStore();
      renderStop(load);
    });

    $('#check-form').addEventListener('submit', (event) => {
      event.preventDefault();
      const note = $('#dispatch-note');
      const error = $('#note-error');
      const clean = note.value.trim();
      if (!clean) {
        note.setAttribute('aria-invalid', 'true');
        error.hidden = false;
        error.focus();
        return;
      }
      const stop = currentStop(load);
      const button = $('#log-button');
      button.disabled = true;
      $('#log-label').textContent = 'Saving local check…';
      $('#form-status').textContent = 'Saving the inspection note in this browser.';
      window.setTimeout(() => {
        const stamp = Date.now();
        const check = {
          id: `c-${stamp}-${Math.floor(Math.random() * 999)}`,
          loadId: load.id,
          ref: `${load.id}-${stop.time.replace(':', '')}`,
          stop: stop.place,
          note: clean,
          createdAt: stamp
        };
        store.checks.push(check);
        saveStore();
        $('#check-form').hidden = true;
        const success = $('#check-success');
        success.hidden = false;
        $('#success-copy').textContent = `Reference ${check.ref}. The note “${clean}” is held in this browser only. No message was dispatched.`;
        success.focus();
        $('#form-status').textContent = 'Inspection note stored locally. No dispatch occurred.';
        renderHistory(load);
      }, window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 40 : 420);
    });

    $('#reset-check').addEventListener('click', () => { resetForm(); $('#dispatch-note').focus(); });
    $('#history-list').addEventListener('click', (event) => {
      const button = event.target.closest('[data-clear-check]');
      if (!button) return;
      store.checks = store.checks.filter((check) => check.id !== button.dataset.clearCheck);
      saveStore();
      renderHistory(load);
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && !$('#check-success').hidden) resetForm();
    });
  }

  if ($('#home-queue')) initHome();
  if ($('#load-rows')) initLoads();
  if ($('#stop-strip')) initDetail();
})();
