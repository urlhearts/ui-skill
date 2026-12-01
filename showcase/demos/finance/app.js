const DEMO_ROOT = document.documentElement.dataset.demoRoot || '';
(() => {
  "use strict";

  const INCOME = 4950;
  const FIXED = 2060;
  const BUFFER = 500;
  const BASE_PLAN = { groceries: 430, eating: 180, transport: 130, home: 190, personal: 110, other: 90 };
  const PLAN_KEY = "tandem.plan.v1";
  const REVIEW_KEY = "tandem.reviews.v1";
  const DEFAULT_UNREVIEWED = new Set(["tx-1040", "tx-1034", "tx-1021"]);
  const toast = document.querySelector("#site-status");
  let toastTimer = 0;

  const TX = [
    ["tx-1042", "30 NOV", "Mon 30 November", "Good Neighbour Bakery", "Saturday bread · contactless", "groceries", "Card", -8.4, "A weekly bread stop. The card line settles immediately."],
    ["tx-1041", "29 NOV", "Sun 29 November", "Northline Rail", "Leeds → Manchester · return", "transport", "Card", -31.8, "Booked in advance. The return leg is included in this one charge."],
    ["tx-1040", "28 NOV", "Sat 28 November", "Loom & Larder", "Dinner for two · split later", "eating", "Card", -68, "Expected £34 reimbursement is not counted until it arrives."],
    ["tx-1039", "27 NOV", "Fri 27 November", "Harbour Energy", "Monthly direct debit", "home", "Current", -96, "Known fixed cost. It is not part of the flexible Home budget."],
    ["tx-1038", "26 NOV", "Thu 26 November", "Salary / Fieldnote Studio", "November income", "income", "Current", 4950, "The one expected income line for November."],
    ["tx-1037", "25 NOV", "Wed 25 November", "Green Market", "Weekly shop", "groceries", "Current", -74.2, "The larger of two November grocery shops."],
    ["tx-1036", "25 NOV", "Wed 25 November", "Metro Pass", "Monthly city travel", "transport", "Card", -58, "Covers buses and the tram inside the city zone."],
    ["tx-1035", "25 NOV", "Wed 25 November", "Paper Crane", "Notebook and printer ink", "personal", "Card", -24.5, "A work expense that will be claimed back separately."],
    ["tx-1034", "24 NOV", "Tue 24 November", "Gable & Co.", "Annual boiler service", "home", "Current", -180, "Paid from the winter buffer rather than the flexible Home line."],
    ["tx-1033", "24 NOV", "Tue 24 November", "Corner Pharmacy", "Prescription", "personal", "Card", -12.4, "A regular monthly cost, smaller than planned."],
    ["tx-1032", "24 NOV", "Tue 24 November", "Slow Rise", "Coffee and pastry", "eating", "Card", -9.6, "A café stop between two meetings."],
    ["tx-1031", "22 NOV", "Sun 22 November", "Riverside Market", "Fruit, eggs, and cheese", "groceries", "Card", -36.7, "A top-up shop, not the main weekly grocery run."],
    ["tx-1030", "22 NOV", "Sun 22 November", "Northline Rail", "Leeds → York", "transport", "Card", -18.4, "One-day visit. The ticket was bought on the day."],
    ["tx-1029", "22 NOV", "Sun 22 November", "Ridge Books", "Two paperbacks", "personal", "Card", -21, "One book is a gift and should arguably sit under Other."],
    ["tx-1028", "22 NOV", "Sun 22 November", "The Blue Door", "Sunday lunch", "eating", "Card", -42.5, "Two people, one shared starter."],
    ["tx-1027", "20 NOV", "Fri 20 November", "Fieldnote Studio", "Travel reimbursement", "income", "Current", 84.2, "A reimbursement, not new income. It is shown separately so the plan is not inflated."],
    ["tx-1026", "20 NOV", "Fri 20 November", "Harbour Energy", "Extra electricity top-up", "home", "Current", -24, "A cold snap pushed the meter above the usual weekly amount."],
    ["tx-1025", "20 NOV", "Fri 20 November", "City Cycles", "Brake pads and fitting", "transport", "Card", -38, "Safety repair. The bike is the main commute."],
    ["tx-1024", "20 NOV", "Fri 20 November", "Little Fern", "Plant and potting soil", "home", "Card", -17.5, "Small home purchase from the planned Home line."],
    ["tx-1023", "18 NOV", "Wed 18 November", "Ridge Books", "Annual magazine renewal", "personal", "Card", -42, "Expected annual charge. It was not included in the monthly plan."],
    ["tx-1022", "18 NOV", "Wed 18 November", "Green Market", "Weekly shop", "groceries", "Current", -82.6, "The first large grocery shop of the month."],
    ["tx-1021", "18 NOV", "Wed 18 November", "The Lantern", "Dinner with Sam", "eating", "Card", -56, "The restaurant added a service charge that was not obvious on the menu."],
    ["tx-1020", "18 NOV", "Wed 18 November", "Metro Pass", "Top-up", "transport", "Card", -20, "A small top-up after an extra journey."],
    ["tx-1019", "15 NOV", "Sun 15 November", "Good Neighbour Bakery", "Bread and coffee beans", "groceries", "Card", -14.8, "Beans count as groceries in this demo; coffee out does not."],
    ["tx-1018", "15 NOV", "Sun 15 November", "Loom & Larder", "Lunch", "eating", "Card", -28.5, "A planned lunch after a studio visit."],
    ["tx-1017", "15 NOV", "Sun 15 November", "Northline Rail", "Leeds → Sheffield", "transport", "Card", -22.1, "Advance ticket for a project meeting."],
    ["tx-1016", "15 NOV", "Sun 15 November", "Harbour Energy", "Monthly direct debit", "home", "Current", -96, "Known fixed cost. Recorded here for a complete ledger."],
    ["tx-1015", "12 NOV", "Thu 12 November", "Green Market", "Weekly shop", "groceries", "Current", -69.3, "A smaller shop after using the freezer."],
    ["tx-1014", "12 NOV", "Thu 12 November", "Corner Pharmacy", "Allergy tablets", "personal", "Card", -8.9, "A small repeat purchase."],
    ["tx-1013", "12 NOV", "Thu 12 November", "Slow Rise", "Coffee", "eating", "Card", -4.8, "One coffee, no food."],
    ["tx-1012", "12 NOV", "Thu 12 November", "City Cycles", "Tube and tyre", "transport", "Card", -18, "A puncture repair on the commute bike."],
    ["tx-1011", "10 NOV", "Tue 10 November", "Riverside Market", "Weekly shop", "groceries", "Card", -63.4, "Mostly vegetables, rice, and household basics."],
    ["tx-1010", "10 NOV", "Tue 10 November", "The Blue Door", "Birthday dinner", "eating", "Card", -62, "A planned celebration from the Eating out line."],
    ["tx-1009", "10 NOV", "Tue 10 November", "Northline Rail", "Leeds → Manchester", "transport", "Card", -19.2, "A single ticket for a client meeting."],
    ["tx-1008", "08 NOV", "Sun 8 November", "Loom & Larder", "Brunch", "eating", "Card", -26.5, "A weekend brunch, already covered by the budget."],
    ["tx-1007", "08 NOV", "Sun 8 November", "Green Market", "Top-up shop", "groceries", "Card", -31.8, "Milk, fruit, and cleaning supplies."],
    ["tx-1006", "08 NOV", "Sun 8 November", "Ridge Books", "Notebook", "personal", "Card", -9.5, "A small stationery purchase."],
    ["tx-1005", "05 NOV", "Thu 5 November", "Harbour Energy", "Electricity direct debit", "home", "Current", -96, "Known fixed cost. Included for completeness."],
    ["tx-1004", "05 NOV", "Thu 5 November", "Green Market", "First November shop", "groceries", "Current", -88.1, "A larger shop to restock the pantry."],
    ["tx-1003", "05 NOV", "Thu 5 November", "Slow Rise", "Coffee and cake", "eating", "Card", -11.2, "A short break between calls."],
    ["tx-1002", "03 NOV", "Tue 3 November", "Gable & Co.", "Boiler filter", "home", "Card", -34, "Small part ordered before the annual service."],
    ["tx-1001", "03 NOV", "Tue 3 November", "City Cycles", "Monthly bike service", "transport", "Card", -28, "A routine service, planned in the transport line."]
  ].map(([id, shortDate, fullDate, merchant, note, category, account, amount, detail]) => ({ id, shortDate, fullDate, merchant, note, category, account, amount, detail }));

  const CATEGORY_LABELS = { groceries: "Groceries", eating: "Eating out", transport: "Transport", home: "Home", personal: "Personal", other: "Other", income: "Income" };

  function announce(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 2600);
  }

  function readJson(key, fallback) {
    try {
      const value = JSON.parse(window.localStorage.getItem(key) || "null");
      return value && typeof value === "object" ? value : fallback;
    } catch (_error) { return fallback; }
  }

  function writeJson(key, value) {
    try { window.localStorage.setItem(key, JSON.stringify(value)); } catch (_error) { /* local only */ }
  }

  function money(value, decimals = false) {
    const formatted = Math.abs(value).toLocaleString("en-GB", { minimumFractionDigits: decimals ? 2 : 0, maximumFractionDigits: decimals ? 2 : 0 });
    return `${value < 0 ? "−" : ""}£${formatted}`;
  }

  function readPlan() {
    const saved = readJson(PLAN_KEY, null);
    const plan = { ...BASE_PLAN };
    if (saved && saved.lines && typeof saved.lines === "object") {
      Object.keys(BASE_PLAN).forEach((key) => {
        const value = Number(saved.lines[key]);
        if (Number.isFinite(value)) plan[key] = value;
      });
    }
    return plan;
  }

  function flexTotal(plan) { return Object.values(plan).reduce((sum, value) => sum + Number(value || 0), 0); }
  function safeToSpend(plan) { return INCOME - FIXED - flexTotal(plan) - BUFFER; }

  function readReviews() { return readJson(REVIEW_KEY, {}); }
  function isReviewed(id, reviews = readReviews()) { return Object.prototype.hasOwnProperty.call(reviews, id) ? Boolean(reviews[id]) : !DEFAULT_UNREVIEWED.has(id); }
  function reviewedCount(reviews = readReviews()) { return TX.filter((tx) => isReviewed(tx.id, reviews)).length; }

  function updateReviewCounts() {
    const reviews = readReviews();
    const count = TX.length - reviewedCount(reviews);
    document.querySelectorAll("[data-review-count]").forEach((node) => { node.textContent = String(count); });
    document.querySelectorAll("[data-review-total]").forEach((node) => { node.textContent = String(TX.length); });
    return count;
  }

  function updateSavedNumber() {
    const safe = safeToSpend(readPlan());
    const withPound = money(safe);
    const bare = withPound.replace("£", "");
    document.querySelectorAll("[data-s2s-hero], [data-s2s-inline]").forEach((node) => { node.textContent = bare; });
    document.querySelectorAll("#eq-safe").forEach((node) => { node.textContent = withPound; });
  }

  let activeCategory = "all";
  let searchTerm = "";
  let onlyUnreviewed = false;

  function filterTx() {
    const query = searchTerm.trim().toLowerCase();
    return TX.filter((tx) => {
      if (activeCategory !== "all" && tx.category !== activeCategory) return false;
      if (onlyUnreviewed && isReviewed(tx.id)) return false;
      if (query && !`${tx.merchant} ${tx.note} ${CATEGORY_LABELS[tx.category]} ${tx.account}`.toLowerCase().includes(query)) return false;
      return true;
    });
  }

  function buildRow(tx, reviews) {
    const row = document.createElement("article");
    row.className = "tx-row";
    row.id = tx.id;
    row.dataset.category = tx.category;
    row.dataset.reviewed = String(isReviewed(tx.id, reviews));

    const main = document.createElement("div");
    main.className = "tx-main";

    const toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "tx-toggle";
    toggle.setAttribute("aria-expanded", "false");
    toggle.setAttribute("aria-controls", `${tx.id}-detail`);
    toggle.innerHTML = `<span class="tx-date">${tx.shortDate}</span><span class="merchant"><span><strong>${tx.merchant}</strong><small>${tx.note}</small></span></span><span class="tx-category">${CATEGORY_LABELS[tx.category]}</span>`;

    const amount = document.createElement("span");
    amount.className = `tx-amount${tx.amount > 0 ? " plus" : ""}`;
    amount.textContent = money(tx.amount, true);

    const review = document.createElement("button");
    review.type = "button";
    review.className = "review-tick";
    review.setAttribute("aria-pressed", String(isReviewed(tx.id, reviews)));
    review.setAttribute("aria-label", `${isReviewed(tx.id, reviews) ? "Mark unreviewed" : "Mark reviewed"}: ${tx.merchant}`);
    review.textContent = isReviewed(tx.id, reviews) ? "Reviewed" : "Review";

    const detail = document.createElement("div");
    detail.className = "tx-detail";
    detail.id = `${tx.id}-detail`;
    detail.hidden = true;
    detail.innerHTML = `<dl><div><dt>Account</dt><dd>${tx.account}</dd></div><div><dt>Category</dt><dd>${CATEGORY_LABELS[tx.category]}</dd></div><div><dt>Status</dt><dd class="review-note">${isReviewed(tx.id, reviews) ? "Reviewed" : "Needs a glance"}</dd></div></dl><p>${tx.detail}</p>`;

    main.append(toggle, amount, review);
    row.append(main, detail);

    toggle.addEventListener("click", () => {
      const open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      detail.hidden = open;
      row.classList.toggle("is-open", !open);
    });

    review.addEventListener("click", () => {
      const next = !isReviewed(tx.id);
      const state = readReviews();
      state[tx.id] = next;
      writeJson(REVIEW_KEY, state);
      updateReviewCounts();
      renderLedger(false);
      announce(`${tx.merchant} marked ${next ? "reviewed" : "unreviewed"}.`);
    });
    return row;
  }

  function renderLedger(updateSummary = true) {
    const root = document.querySelector("#ledger-root");
    if (!root) return;
    const rows = filterTx();
    const reviews = readReviews();
    root.innerHTML = "";
    const groups = new Map();
    rows.forEach((tx) => {
      if (!groups.has(tx.fullDate)) groups.set(tx.fullDate, []);
      groups.get(tx.fullDate).push(tx);
    });
    groups.forEach((items, date) => {
      const section = document.createElement("section");
      section.className = "ledger-day";
      const head = document.createElement("div");
      head.className = "ledger-day-head";
      head.innerHTML = `<h2>${date}</h2><span>${items.length} line${items.length === 1 ? "" : "s"}</span><span>${money(items.filter((tx) => tx.amount < 0).reduce((sum, tx) => sum + Math.abs(tx.amount), 0), true)} outflow</span>`;
      section.append(head);
      items.forEach((tx) => section.append(buildRow(tx, reviews)));
      root.append(section);
    });
    const empty = document.querySelector("#ledger-empty");
    if (empty) empty.hidden = rows.length !== 0;
    if (updateSummary) {
      const showing = document.querySelector("#ledger-showing");
      const total = document.querySelector("#ledger-total");
      const summary = document.querySelector("#filter-summary");
      if (showing) showing.textContent = String(rows.length);
      if (total) total.textContent = money(rows.filter((tx) => tx.amount < 0).reduce((sum, tx) => sum + Math.abs(tx.amount), 0), true);
      if (summary) summary.textContent = `Showing ${rows.length} of ${TX.length} lines · ${CATEGORY_LABELS[activeCategory] || "All categories"}${onlyUnreviewed ? " · unreviewed only" : ""}`;
    }
    updateReviewCounts();
  }

  function initLedger() {
    const root = document.querySelector("#ledger-root");
    if (!root) return;
    const params = new URLSearchParams(window.location.search);
    if (CATEGORY_LABELS[params.get("category")]) activeCategory = params.get("category");
    const search = document.querySelector("#ledger-search");
    const filterButton = document.querySelector("#review-filter");
    const visibleButton = document.querySelector("#review-visible");
    const clear = document.querySelector("#clear-filters");

    function syncFilterButtons() {
      document.querySelectorAll("[data-category]").forEach((button) => {
        const active = button.getAttribute("data-category") === activeCategory;
        button.classList.toggle("is-active", active);
        button.setAttribute("aria-pressed", String(active));
      });
      filterButton.setAttribute("aria-pressed", String(onlyUnreviewed));
      filterButton.textContent = onlyUnreviewed ? "Showing unreviewed" : "Only unreviewed";
    }

    document.querySelectorAll("[data-category]").forEach((button) => {
      button.addEventListener("click", () => {
        activeCategory = button.getAttribute("data-category");
        syncFilterButtons();
        renderLedger();
      });
    });
    search.addEventListener("input", () => {
      searchTerm = search.value;
      renderLedger();
    });
    filterButton.addEventListener("click", () => {
      onlyUnreviewed = !onlyUnreviewed;
      syncFilterButtons();
      renderLedger();
    });
    visibleButton.addEventListener("click", () => {
      const rows = filterTx();
      if (!rows.length) { announce("There are no visible lines to review."); return; }
      const reviews = readReviews();
      rows.forEach((tx) => { reviews[tx.id] = true; });
      writeJson(REVIEW_KEY, reviews);
      updateReviewCounts();
      renderLedger(false);
      announce(`${rows.length} visible line${rows.length === 1 ? "" : "s"} marked reviewed.`);
    });
    clear.addEventListener("click", () => {
      activeCategory = "all";
      searchTerm = "";
      onlyUnreviewed = false;
      if (search) search.value = "";
      syncFilterButtons();
      renderLedger();
    });
    syncFilterButtons();
    renderLedger();

    window.setTimeout(() => {
      const hash = window.location.hash.replace("#", "");
      if (!hash) return;
      const row = document.getElementById(hash);
      if (!row) return;
      const toggle = row.querySelector(".tx-toggle");
      if (toggle && toggle.getAttribute("aria-expanded") === "false") toggle.click();
      row.scrollIntoView({ block: "center" });
    }, 60);
  }

  function currentPlanFromInputs() {
    const plan = {};
    Object.keys(BASE_PLAN).forEach((key) => {
      const input = document.querySelector(`[data-budget="${key}"]`);
      plan[key] = input ? Number(input.value) : BASE_PLAN[key];
    });
    return plan;
  }

  function syncPlanUI(plan) {
    Object.entries(plan).forEach(([key, value]) => {
      const input = document.querySelector(`[data-budget="${key}"]`);
      const output = document.querySelector(`[data-output="${key}"]`);
      if (input) input.value = String(value);
      if (output) output.textContent = money(value);
    });
    const flex = flexTotal(plan);
    const safe = safeToSpend(plan);
    const flexNode = document.querySelector("#eq-flex");
    const safeNodes = [document.querySelector("#eq-safe"), ...document.querySelectorAll("[data-s2s-inline]")];
    if (flexNode) flexNode.textContent = money(flex);
    safeNodes.forEach((node) => { if (node) node.textContent = money(safe); });
    return { flex, safe };
  }

  function markDraft() {
    const status = document.querySelector("#plan-status");
    const saveStatus = document.querySelector("#save-status");
    const dot = document.querySelector(".draft-dot");
    if (status) status.textContent = "Draft · not saved";
    if (saveStatus) saveStatus.textContent = "Unsaved changes";
    if (dot) dot.classList.remove("saved");
  }

  function initPlan() {
    const form = document.querySelector("#budget-form");
    if (!form) return;
    let scenarioSnapshot = null;
    syncPlanUI(readPlan());
    const saved = readJson(PLAN_KEY, null);
    const status = document.querySelector("#plan-status");
    const dot = document.querySelector(".draft-dot");
    if (saved && status) {
      status.textContent = `Saved locally · ${saved.savedAt ? new Date(saved.savedAt).toLocaleDateString("en-GB", { day: "2-digit", month: "short" }) : "this browser"}`;
      if (dot) dot.classList.add("saved");
    }
    document.querySelectorAll("[data-budget]").forEach((input) => {
      input.addEventListener("input", () => {
        const numbers = syncPlanUI(currentPlanFromInputs());
        markDraft();
        const scenario = document.querySelector("#scenario-result");
        if (scenario && !scenario.hidden) {
          const safe = document.querySelector("#scenario-safe");
          if (safe) safe.textContent = money(numbers.safe);
        }
      });
    });
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const plan = currentPlanFromInputs();
      const savedAt = new Date().toISOString();
      writeJson(PLAN_KEY, { lines: plan, savedAt });
      const statusNode = document.querySelector("#plan-status");
      const saveStatus = document.querySelector("#save-status");
      const dotNode = document.querySelector(".draft-dot");
      if (statusNode) statusNode.textContent = `Saved locally · ${new Date(savedAt).toLocaleDateString("en-GB", { day: "2-digit", month: "short" })}`;
      if (saveStatus) saveStatus.textContent = "Saved in this browser. Nothing was sent.";
      if (dotNode) dotNode.classList.add("saved");
      updateSavedNumber();
      announce("Plan saved locally. The overview will use this safe-to-spend figure.");
    });
    document.querySelector("#reset-plan").addEventListener("click", () => {
      syncPlanUI(BASE_PLAN);
      markDraft();
      announce("Plan reset to the November starting point. Save to keep it.");
    });
    const scenarioButton = document.querySelector("#scenario-button");
    scenarioButton.addEventListener("click", () => {
      const result = document.querySelector("#scenario-result");
      if (!scenarioSnapshot) {
        scenarioSnapshot = currentPlanFromInputs();
        const cut = {};
        Object.entries(scenarioSnapshot).forEach(([key, value]) => { cut[key] = Math.max(20, Math.round((value * 0.85) / 10) * 10); });
        const numbers = syncPlanUI(cut);
        scenarioButton.textContent = "Reset scenario";
        if (result) result.hidden = false;
        const scenarioSafe = document.querySelector("#scenario-safe");
        const tradeoff = document.querySelector("#tradeoff-safe");
        if (scenarioSafe) scenarioSafe.textContent = money(numbers.safe);
        if (tradeoff) tradeoff.textContent = `${money(safeToSpend(scenarioSnapshot))} → ${money(numbers.safe)}`;
        markDraft();
        announce("15% scenario applied. The plan is still a draft.");
      } else {
        syncPlanUI(scenarioSnapshot);
        scenarioSnapshot = null;
        scenarioButton.textContent = "Apply 15% cut";
        if (result) result.hidden = true;
        markDraft();
        announce("Scenario cleared. Your unsaved plan is back.");
      }
    });
  }

  updateSavedNumber();
  updateReviewCounts();
  initLedger();
  initPlan();
})();
