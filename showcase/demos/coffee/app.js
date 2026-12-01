const DEMO_ROOT = document.documentElement.dataset.demoRoot || '';
'use strict';

const BAG_KEY = 'halflight.bag.v1';
const SUB_KEY = 'halflight.sub.v1';
const BREW_KEY = 'halflight.brew.v1';

const LOTS = {
  kinglet: { name: 'Kinglet', price: 16.5, meta: 'Washed · Huila · 250 g' },
  moth: { name: 'Moth', price: 18, meta: 'Natural · Yirgacheffe · 250 g' },
  halftone: { name: 'Halftone', price: 15, meta: 'Washed · Antigua · 250 g' },
  mend: { name: 'Mend', price: 19, meta: 'Washed · Nyeri · 250 g' },
  cinder: { name: 'Cinder', price: 14, meta: 'Pulped natural · Cerrado · 250 g' },
  ridge: { name: 'Ridge', price: 15.5, meta: 'Wet-hulled · Sumatra · 250 g' }
};

const RECIPES = {
  v60: {
    no: '01 / V60', name: 'V60', dose: '15 g', water: '250 g', temp: '94°C', grind: 'Medium-fine', time: '2:45', total: 165,
    intro: 'V60: a medium-fine grind, a 1:16.7 ratio, and a pour that keeps the bed level. Rinse the paper first; the rinse water does not count toward the recipe.',
    steps: [
      [0, 'Rinse the filter, add 15 g, bloom with 45 g of water. Swirl once.'],
      [45, 'Pour to 150 g in a slow spiral, keeping the bed level.'],
      [90, 'Pour to 250 g, then give the brewer one gentle swirl.'],
      [165, 'Drawdown should finish. If it stalls, grind one step coarser next time.']
    ]
  },
  aeropress: {
    no: '02 / AeroPress', name: 'AeroPress', dose: '17 g', water: '230 g', temp: '92°C', grind: 'Medium', time: '2:00', total: 120,
    intro: 'AeroPress: a medium grind and a short immersion. Press gently for thirty seconds; if the press is hard, the grind is too fine.',
    steps: [
      [0, 'Rinse the paper, add 17 g, pour 60 g and stir three times.'],
      [30, 'Pour to 230 g. Cap the brewer and wait.'],
      [90, 'Flip, then press slowly for 30 seconds.'],
      [120, 'Stop at the hiss. Dilute to taste; the concentrate is strong by design.']
    ]
  },
  espresso: {
    no: '03 / Espresso', name: 'Espresso', dose: '18 g', water: '36 g', temp: '93°C', grind: 'Fine', time: '28 s', total: 28,
    intro: 'Espresso: eighteen grams in, thirty-six grams out, in about twenty-eight seconds. Watch the flow before you change the recipe.',
    steps: [
      [0, 'Distribute 18 g level, tamp flat. Flush the group head.'],
      [0, 'Start the shot; first drops should appear around 6 seconds.'],
      [20, 'The stream should turn to a thin tiger-striped tail.'],
      [28, 'Stop at 36 g. If it runs fast, grind finer; if it chokes, coarser.']
    ]
  },
  'french-press': {
    no: '04 / French press', name: 'French press', dose: '22 g', water: '350 g', temp: '95°C', grind: 'Coarse', time: '4:00', total: 240,
    intro: 'French press: a coarse grind, full immersion, and a slow plunge. Skim the crust before you break it; the last thirty grams stay in the carafe.',
    steps: [
      [0, 'Add 22 g coarse grounds, pour 350 g water, stir once.'],
      [30, 'Skim the crust with a spoon; do not plunge yet.'],
      [210, 'Break the crust, let the grounds settle for 30 seconds.'],
      [240, 'Plunge slowly and pour. Leave the last 30 g in the press.']
    ]
  }
};

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

function readJSON(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    if (!raw) return fallback;
    const value = JSON.parse(raw);
    return value && typeof value === 'object' ? value : fallback;
  } catch (_) {
    return fallback;
  }
}

function writeJSON(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch (_) { /* local demo only */ }
}

function money(n) {
  return '£' + n.toFixed(2);
}

function toast(message) {
  const node = $('#site-status');
  if (!node) return;
  node.textContent = message;
  node.classList.add('is-visible');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => node.classList.remove('is-visible'), 3200);
}

/* ---------- bag ---------- */
let bag = readJSON(BAG_KEY, {});

function bagCount() {
  return Object.values(bag).reduce((sum, qty) => sum + qty, 0);
}

function saveBag() {
  writeJSON(BAG_KEY, bag);
  updateBagUI();
}

function addBag(slug) {
  const lot = LOTS[slug];
  if (!lot) return;
  bag[slug] = (bag[slug] || 0) + 1;
  saveBag();
  toast(lot.name + ' added to the local bag. No checkout, no order.');
}

function updateBagUI() {
  const count = bagCount();
  $$('[data-bag-count]').forEach((node) => { node.textContent = String(count); });
  const lines = $('#tray-lines');
  if (!lines) return;
  const entries = Object.entries(bag).filter(([slug, qty]) => LOTS[slug] && qty > 0);
  if (!entries.length) {
    lines.innerHTML = '<p class="tray-empty">Your bag is empty. Add a lot from the shelf or the home table.</p>';
  } else {
    lines.innerHTML = entries.map(([slug, qty]) => {
      const lot = LOTS[slug];
      return '<div class="tray-line" data-line="' + slug + '">' +
        '<div><strong>' + lot.name + '</strong><div class="mono">' + lot.meta + ' · ' + money(lot.price) + '</div>' +
        '<button class="text-link tray-remove" type="button" data-remove="' + slug + '" aria-label="Remove ' + lot.name + ' from the bag">Remove</button></div>' +
        '<div class="qty"><button type="button" data-qty="' + slug + '" data-delta="-1" aria-label="Decrease ' + lot.name + ' quantity">−</button><span>' + qty + '</span><button type="button" data-qty="' + slug + '" data-delta="1" aria-label="Increase ' + lot.name + ' quantity">+</button></div>' +
        '<div class="line-price">' + money(lot.price * qty) + '</div></div>';
    }).join('');
  }
  const subtotal = entries.reduce((sum, [slug, qty]) => sum + LOTS[slug].price * qty, 0);
  const subtotalNode = $('#tray-subtotal');
  if (subtotalNode) subtotalNode.textContent = money(subtotal);
  const status = $('#bag-status');
  if (status) status.textContent = count ? count + ' bag' + (count === 1 ? '' : 's') + ' · local only · no payment' : 'Local only · no payment';
  const summary = $('#tray-summary');
  if (summary) {
    summary.textContent = count
      ? 'This tray is a demonstration. Nothing is reserved, charged, or shipped.'
      : 'This is a demonstration tray. Nothing is reserved, charged, or shipped.';
  }
}

document.addEventListener('click', (event) => {
  const add = event.target.closest('[data-add-bag]');
  if (add) { addBag(add.dataset.addBag); return; }

  const qtyBtn = event.target.closest('[data-qty]');
  if (qtyBtn) {
    const slug = qtyBtn.dataset.qty;
    const next = (bag[slug] || 0) + Number(qtyBtn.dataset.delta);
    if (next <= 0) delete bag[slug]; else bag[slug] = next;
    saveBag();
    return;
  }

  const remove = event.target.closest('[data-remove]');
  if (remove) {
    delete bag[remove.dataset.remove];
    saveBag();
    toast('Removed from the local bag.');
    return;
  }

  const clear = event.target.closest('#clear-bag');
  if (clear) {
    bag = {};
    saveBag();
    toast('Local bag cleared. No order was ever placed.');
  }
});

/* ---------- subscription ---------- */
let sub = readJSON(SUB_KEY, null);

function updateSubUI() {
  const status = $('#sub-status');
  const cadenceState = $('#state-cadence');
  const priceState = $('#state-price');
  $$('.cadence').forEach((btn) => {
    const on = Boolean(sub && sub.cadence === btn.dataset.addSub);
    btn.classList.toggle('is-active', on);
    btn.setAttribute('aria-pressed', String(on));
  });
  if (cadenceState) cadenceState.textContent = sub ? sub.label : 'None yet';
  if (priceState) priceState.textContent = sub ? sub.price : '—';
  if (!status) return;
  if (!sub) {
    status.textContent = 'No subscription chosen yet. This is a demonstration; nothing is charged.';
  } else if (sub.cadence === 'pause') {
    status.textContent = 'Subscription paused in this browser. Nothing is scheduled, charged, delivered, or emailed.';
  } else {
    status.textContent = 'Saved locally: ' + sub.label + ' · ' + sub.price + '. No payment, delivery, or email is created.';
  }
}

document.addEventListener('click', (event) => {
  const reset = event.target.closest('[data-reset-sub]');
  if (reset) {
    sub = null;
    try { localStorage.removeItem(SUB_KEY); } catch (_) { /* local demo only */ }
    updateSubUI();
    toast('Local choice cleared. No order existed and nothing was charged.');
    return;
  }

  const btn = event.target.closest('[data-add-sub]');
  if (!btn) return;
  const cadence = btn.dataset.addSub;
  const label = btn.dataset.subLabel || (btn.querySelector('.mono') ? btn.querySelector('.mono').textContent.trim() : cadence);
  sub = { cadence, label, price: cadence === 'pause' ? '£0' : money(Number(btn.dataset.price) || 0) };
  writeJSON(SUB_KEY, sub);
  updateSubUI();
  toast(cadence === 'pause' ? 'Subscription paused locally. Nothing is charged.' : 'Subscription saved in this browser. Nothing is charged.');
});

/* ---------- catalog ---------- */
function initCatalog() {
  const shelf = $('#coffee-shelf');
  if (!shelf) return;
  const rows = $$('.shelf-row', shelf);
  const count = $('#lot-count');
  const empty = $('#shelf-empty');
  const params = new URLSearchParams(location.search);
  let roast = params.get('roast') || 'all';
  let method = params.get('method') || 'all';
  const roastValues = $$('[data-roast-filter]').map((b) => b.dataset.roastFilter);
  const methodValues = $$('[data-method-filter]').map((b) => b.dataset.methodFilter);
  if (!roastValues.includes(roast)) roast = 'all';
  if (!methodValues.includes(method)) method = 'all';

  function apply() {
    let visible = 0;
    rows.forEach((row) => {
      const okRoast = roast === 'all' || row.dataset.roast === roast;
      const okMethod = method === 'all' || row.dataset.methods.split(' ').includes(method);
      const show = okRoast && okMethod;
      row.hidden = !show;
      if (show) visible += 1;
    });
    if (count) count.textContent = String(visible);
    if (empty) empty.hidden = visible !== 0;
    $$('[data-roast-filter]').forEach((b) => {
      const on = b.dataset.roastFilter === roast;
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-pressed', String(on));
    });
    $$('[data-method-filter]').forEach((b) => {
      const on = b.dataset.methodFilter === method;
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-pressed', String(on));
    });
    const url = new URL(location.href);
    if (roast === 'all') url.searchParams.delete('roast'); else url.searchParams.set('roast', roast);
    if (method === 'all') url.searchParams.delete('method'); else url.searchParams.set('method', method);
    history.replaceState(null, '', url.pathname + (url.search ? url.search : ''));
  }

  $$('[data-roast-filter]').forEach((btn) => btn.addEventListener('click', () => { roast = btn.dataset.roastFilter; apply(); }));
  $$('[data-method-filter]').forEach((btn) => btn.addEventListener('click', () => { method = btn.dataset.methodFilter; apply(); }));
  apply();
}

/* ---------- product recipe tabs ---------- */
function initRecipeTabs() {
  const tabs = $$('.recipe-tab');
  if (!tabs.length) return;
  const panels = $$('[data-recipe-panel]');

  function select(id, focus) {
    tabs.forEach((tab) => {
      const on = tab.dataset.recipe === id;
      tab.classList.toggle('is-active', on);
      tab.setAttribute('aria-selected', String(on));
      tab.tabIndex = on ? 0 : -1;
      if (on && focus) tab.focus();
    });
    panels.forEach((panel) => {
      const on = panel.dataset.recipePanel === id;
      panel.hidden = !on;
      panel.classList.toggle('is-active', on);
    });
  }

  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => select(tab.dataset.recipe, false));
    tab.addEventListener('keydown', (event) => {
      let next = null;
      if (event.key === 'ArrowRight') next = tabs[(index + 1) % tabs.length];
      if (event.key === 'ArrowLeft') next = tabs[(index - 1 + tabs.length) % tabs.length];
      if (event.key === 'Home') next = tabs[0];
      if (event.key === 'End') next = tabs[tabs.length - 1];
      if (next) { event.preventDefault(); select(next.dataset.recipe, true); }
    });
  });
}

/* ---------- brew guide ---------- */
let brewMethod = 'v60';

function initBrew() {
  const chooser = $('.method-chooser');
  const timerPanel = $('#timer');
  if (!chooser || !timerPanel) return;
  const params = new URLSearchParams(location.search);
  const requested = params.get('method');
  if (RECIPES[requested]) brewMethod = requested;

  function setMethod(id, updateUrl) {
    if (!RECIPES[id]) return;
    brewMethod = id;
    const recipe = RECIPES[id];
    $$('.chooser-btn').forEach((btn) => {
      const on = btn.dataset.brewMethod === id;
      btn.classList.toggle('is-active', on);
      btn.setAttribute('aria-pressed', String(on));
    });
    $$('[data-brew-panel]').forEach((panel) => {
      const on = panel.dataset.brewPanel === id;
      panel.hidden = !on;
      panel.classList.toggle('is-active', on);
    });
    const set = (sel, value) => { const node = $(sel); if (node) node.textContent = value; };
    set('#ticket-method-no', recipe.no);
    set('#ticket-name', recipe.name);
    set('#ticket-dose', recipe.dose);
    set('#ticket-water', recipe.water);
    set('#ticket-temp', recipe.temp);
    set('#ticket-grind', recipe.grind);
    set('#ticket-time', recipe.time);
    set('#recipe-intro', recipe.intro);
    set('#timer-method', recipe.name);
    resetTimer();
    buildTimerSteps();
    writeJSON(BREW_KEY, { method: id });
    if (updateUrl) {
      const url = new URL(location.href);
      url.searchParams.set('method', id);
      history.replaceState(null, '', url.pathname + url.search);
    }
  }

  $$('.chooser-btn').forEach((btn) => btn.addEventListener('click', () => setMethod(btn.dataset.brewMethod, true)));
  setMethod(brewMethod, false);
  initTimer();
}

let timer = { elapsed: 0, running: false, id: null, lastStep: -1 };

function formatTime(seconds) {
  const s = Math.max(0, Math.round(seconds));
  const m = Math.floor(s / 60);
  const r = s % 60;
  return m + ':' + String(r).padStart(2, '0');
}

function buildTimerSteps() {
  const list = $('#timer-steps');
  if (!list) return;
  const recipe = RECIPES[brewMethod];
  list.innerHTML = recipe.steps.map(([at, text], index) =>
    '<li class="timer-step" data-at="' + at + '" data-step="' + index + '"><span class="mono">' + formatTime(at) + '</span><strong>' + text + '</strong><span class="mono">Step ' + (index + 1) + '</span></li>'
  ).join('');
  timer.lastStep = -1;
  paintTimer();
}

function paintTimer() {
  const recipe = RECIPES[brewMethod];
  const elapsed = Math.min(timer.elapsed, recipe.total);
  const progress = $('#timer-progress');
  const timeNode = $('#timer-time');
  const stateNode = $('#timer-state');
  const startBtn = $('#timer-start');
  if (timeNode) timeNode.textContent = formatTime(recipe.total - elapsed);
  if (stateNode) stateNode.textContent = timer.running ? 'Running' : (elapsed >= recipe.total ? 'Done' : 'Ready');
  if (startBtn) startBtn.textContent = timer.running ? 'Pause' : (elapsed >= recipe.total ? 'Again' : 'Start');
  if (progress) {
    const circumference = 603.2;
    progress.setAttribute('stroke-dashoffset', String(circumference * (1 - elapsed / recipe.total)));
  }
  let active = 0;
  recipe.steps.forEach(([at], index) => { if (at <= elapsed) active = index; });
  const steps = $$('#timer-steps .timer-step');
  steps.forEach((step, index) => {
    step.classList.toggle('is-current', index === active && elapsed < recipe.total);
    step.classList.toggle('is-done', index < active || (elapsed >= recipe.total && index <= active));
  });
  if (active !== timer.lastStep && timer.running) {
    const live = $('#timer-live');
    if (live) live.textContent = 'Step ' + (active + 1) + ' of ' + recipe.steps.length + ': ' + recipe.steps[active][1];
    timer.lastStep = active;
  }
  if (elapsed >= recipe.total && timer.running) stopTimer('Time. Finish the recipe and taste the cup.', true);
}

function tick() {
  if (!timer.running) return;
  timer.elapsed += 0.2;
  const recipe = RECIPES[brewMethod];
  if (timer.elapsed >= recipe.total) {
    timer.elapsed = recipe.total;
    paintTimer();
    stopTimer('Time. Finish the recipe and taste the cup.', true);
    return;
  }
  paintTimer();
}

function startTimer() {
  if (timer.running) {
    stopTimer('Paused at ' + formatTime(timer.elapsed) + '.');
    return;
  }
  const recipe = RECIPES[brewMethod];
  if (timer.elapsed >= recipe.total) timer.elapsed = 0;
  timer.running = true;
  timer.lastStep = -1;
  clearInterval(timer.id);
  timer.id = setInterval(tick, 200);
  paintTimer();
  const live = $('#timer-live');
  if (live) live.textContent = 'Timer running for ' + recipe.name + '.';
}

function stopTimer(message, complete) {
  timer.running = false;
  clearInterval(timer.id);
  timer.id = null;
  paintTimer();
  const live = $('#timer-live');
  if (live && message) live.textContent = message;
  if (complete && message) toast(message);
}

function resetTimer() {
  timer.running = false;
  timer.elapsed = 0;
  timer.lastStep = -1;
  clearInterval(timer.id);
  timer.id = null;
  paintTimer();
  const live = $('#timer-live');
  if (live) live.textContent = 'Ready. Select a method above, then start the timer.';
}

function initTimer() {
  const start = $('#timer-start');
  const reset = $('#timer-reset');
  if (start) start.addEventListener('click', startTimer);
  if (reset) reset.addEventListener('click', resetTimer);
  buildTimerSteps();
}

/* ---------- ratio ---------- */
function initRatio() {
  const form = $('#ratio-form');
  if (!form) return;
  const dose = $('#dose-input');
  const ratio = $('#ratio-input');
  const out = $('#water-out');
  const summary = $('#ratio-summary');

  function calc() {
    const d = Math.min(60, Math.max(8, Number(dose.value) || 18));
    const r = Number(ratio.value) || 16;
    if (out) out.textContent = String(Math.round(d * r));
    if (summary) summary.textContent = d + ' g coffee · 1:' + r;
  }

  form.addEventListener('submit', (event) => { event.preventDefault(); calc(); });
  dose.addEventListener('input', calc);
  ratio.addEventListener('change', calc);
  const reset = $('#ratio-reset');
  if (reset) reset.addEventListener('click', () => {
    dose.value = '18';
    ratio.value = '16';
    calc();
  });
  calc();
}

/* ---------- journal filters ---------- */
function initJournal() {
  const buttons = $$('.journal-filter-bar [data-journal-topic]');
  const notes = $$('.journal-note');
  if (!buttons.length || !notes.length) return;
  const count = $('#journal-count');
  const empty = $('#journal-empty');
  const params = new URLSearchParams(location.search);
  const allowed = buttons.map((button) => button.dataset.journalTopic);
  let topic = params.get('topic') || 'all';
  if (!allowed.includes(topic)) topic = 'all';

  function apply(next, updateUrl) {
    if (!allowed.includes(next)) next = 'all';
    topic = next;
    let visible = 0;
    notes.forEach((note) => {
      const show = topic === 'all' || note.dataset.journalTopic === topic;
      note.hidden = !show;
      if (show) visible += 1;
    });
    if (count) count.textContent = String(visible);
    if (empty) empty.hidden = visible !== 0;
    buttons.forEach((button) => {
      const on = button.dataset.journalTopic === topic;
      button.classList.toggle('is-active', on);
      button.setAttribute('aria-pressed', String(on));
    });
    if (updateUrl) {
      const url = new URL(location.href);
      if (topic === 'all') url.searchParams.delete('topic'); else url.searchParams.set('topic', topic);
      history.replaceState(null, '', url.pathname + (url.search ? url.search : ''));
    }
  }

  buttons.forEach((button) => button.addEventListener('click', () => apply(button.dataset.journalTopic, true)));
  apply(topic, false);
}

/* ---------- boot ---------- */
updateBagUI();
updateSubUI();
initCatalog();
initRecipeTabs();
initBrew();
initRatio();
initJournal();
