const DEMO_ROOT = document.documentElement.dataset.demoRoot || '';
(() => {
  "use strict";

  const STORAGE = "harrowfield.shortlist.v1";
  const REQUESTS = "harrowfield.inquiries.v1";
  const PROJECTS = {
    "calder-house": { name: "Calder House", meta: "Leeds · 2025 · Adaptive reuse" },
    "foundry-yard": { name: "Foundry Yard", meta: "Sheffield · 2024 · Civic" },
    "quarry-school": { name: "Quarry School", meta: "Derbyshire · 2026 · Education" },
    "maltings": { name: "Maltings", meta: "Wakefield · 2023 · Housing" },
    "signal-house": { name: "Signal House", meta: "Huddersfield · 2022 · Civic" },
    "ash-store": { name: "Ash Store", meta: "Halifax · 2021 · Adaptive reuse" }
  };
  const DRAWING_NOTES = {
    plan: "Plan: the new rooms sit at the ends; the mezzanine frames the central room.",
    section: "Section: the roof light follows the old crane rail. The mezzanine is a free-standing frame.",
    elevation: "Elevation: the brick façade stays closed. The only new line is the roof light."
  };

  const toast = document.querySelector("#site-status");
  let toastTimer = 0;

  function announce(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 2600);
  }

  function readList() {
    try {
      const value = JSON.parse(window.localStorage.getItem(STORAGE) || "[]");
      return Array.isArray(value) ? value.filter((id) => PROJECTS[id]) : [];
    } catch (_error) {
      return [];
    }
  }

  function writeList(list) {
    try { window.localStorage.setItem(STORAGE, JSON.stringify([...new Set(list)])); } catch (_error) { /* local only */ }
  }

  function renderShortlist() {
    const list = readList();
    document.querySelectorAll("[data-save-project]").forEach((button) => {
      const id = button.getAttribute("data-save-project");
      const saved = list.includes(id);
      button.setAttribute("aria-pressed", String(saved));
      if (button.classList.contains("save-large")) {
        button.textContent = saved ? "Saved to shortlist" : "Save to shortlist";
      } else if (button.textContent.trim() === "Save" || button.textContent.trim() === "Saved") {
        button.textContent = saved ? "Saved" : "Save";
      } else {
        button.textContent = saved ? "Saved to shortlist" : "Save to shortlist";
      }
    });
    document.querySelectorAll("[data-shortlist-count]").forEach((node) => { node.textContent = String(list.length); });
    document.querySelectorAll("[data-shortlist-plural]").forEach((node) => { node.textContent = list.length === 1 ? "" : "s"; });
    document.querySelectorAll("[data-shortlist-list]").forEach((container) => {
      container.innerHTML = "";
      if (!list.length) {
        const empty = document.createElement("li");
        empty.className = "empty-line";
        empty.textContent = container.closest("#inquiry")
          ? "No projects saved yet. Shortlisted projects are not required to send an inquiry."
          : "Nothing saved yet. Use “Save to shortlist” on any project.";
        container.append(empty);
        return;
      }
      list.forEach((id) => {
        const item = document.createElement("li");
        const label = document.createElement("span");
        label.textContent = PROJECTS[id].name;
        const remove = document.createElement("button");
        remove.type = "button";
        remove.textContent = "Remove";
        remove.setAttribute("aria-label", `Remove ${PROJECTS[id].name} from shortlist`);
        remove.addEventListener("click", () => {
          writeList(readList().filter((savedId) => savedId !== id));
          renderShortlist();
          announce(`${PROJECTS[id].name} removed from shortlist.`);
        });
        item.append(label, remove);
        container.append(item);
      });
    });
  }

  function toggleProject(id) {
    if (!PROJECTS[id]) return;
    const list = readList();
    const saved = list.includes(id);
    writeList(saved ? list.filter((savedId) => savedId !== id) : [...list, id]);
    renderShortlist();
    announce(saved ? `${PROJECTS[id].name} removed from shortlist.` : `${PROJECTS[id].name} saved in this browser.`);
  }

  function initFilters() {
    const index = document.querySelector("#project-index");
    if (!index) return;
    const rows = [...index.querySelectorAll("[data-project-row]")];
    const status = document.querySelector("#filter-status");
    const empty = document.querySelector("#work-empty");
    document.querySelectorAll("[data-filter]").forEach((button) => {
      button.addEventListener("click", () => {
        const filter = button.getAttribute("data-filter");
        let visible = 0;
        rows.forEach((row) => {
          const show = filter === "all" || row.getAttribute("data-type") === filter;
          row.hidden = !show;
          if (show) visible += 1;
        });
        document.querySelectorAll("[data-filter]").forEach((item) => {
          const active = item === button;
          item.classList.toggle("is-active", active);
          item.setAttribute("aria-pressed", String(active));
        });
        if (status) status.textContent = `Showing ${visible} of ${rows.length} projects.`;
        if (empty) empty.hidden = visible !== 0;
      });
    });
  }

  function initDrawings() {
    const tabs = [...document.querySelectorAll("[data-drawing]")];
    if (!tabs.length) return;
    const panels = [...document.querySelectorAll(".drawing")];
    const note = document.querySelector("#drawing-note");
    tabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        const key = tab.getAttribute("data-drawing");
        tabs.forEach((item) => {
          const selected = item === tab;
          item.setAttribute("aria-selected", String(selected));
          item.tabIndex = selected ? 0 : -1;
        });
        panels.forEach((panel) => { panel.hidden = panel.id !== `drawing-${key}`; });
        if (note) note.textContent = DRAWING_NOTES[key] || "";
      });
      tab.addEventListener("keydown", (event) => {
        if (!["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(event.key)) return;
        event.preventDefault();
        const index = tabs.indexOf(tab);
        const direction = ["ArrowRight", "ArrowDown"].includes(event.key) ? 1 : -1;
        const next = tabs[(index + direction + tabs.length) % tabs.length];
        next.focus();
        next.click();
      });
    });
  }

  function validEmail(value) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
  }

  function initInquiry() {
    const form = document.querySelector("#inquiry-form");
    if (!form) return;
    const error = document.querySelector("#form-error");
    const status = document.querySelector("#inquiry-status");
    const receipt = document.querySelector("#inquiry-receipt");
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const data = new FormData(form);
      const name = String(data.get("name") || "").trim();
      const email = String(data.get("email") || "").trim();
      const message = String(data.get("message") || "").trim();
      const type = String(data.get("type") || "Not sure yet");
      const problems = [];
      if (!name) problems.push("Add your name.");
      if (!validEmail(email)) problems.push("Add a valid email address.");
      if (!message) problems.push("Add a sentence about what you are trying to keep.");
      if (problems.length) {
        error.hidden = false;
        error.textContent = problems.join(" ");
        status.textContent = "Not saved yet.";
        const first = form.querySelector("[name]:invalid, [name='name']");
        if (first) first.focus();
        return;
      }
      error.hidden = true;
      const shortlist = readList();
      const code = `HF-${String(Date.now()).slice(-6)}`;
      const record = { code, name, email, message, type, shortlist, savedAt: new Date().toISOString() };
      try {
        const prior = JSON.parse(window.localStorage.getItem(REQUESTS) || "[]");
        window.localStorage.setItem(REQUESTS, JSON.stringify([record, ...(Array.isArray(prior) ? prior : [])].slice(0, 8)));
      } catch (_error) { /* local only */ }
      status.textContent = "Local receipt saved. Nothing was emailed.";
      if (receipt) {
        receipt.hidden = false;
        receipt.innerHTML = "";
        const title = document.createElement("strong");
        title.textContent = `Local inquiry ${code}`;
        const copy = document.createElement("p");
        copy.textContent = `${name}, your brief for “${type}” is saved in this browser${shortlist.length ? ` with ${shortlist.length} shortlisted project${shortlist.length === 1 ? "" : "s"}` : ""}. This is a demonstration receipt, not a sent inquiry.`;
        receipt.append(title, copy);
        receipt.setAttribute("tabindex", "-1");
        receipt.focus();
      }
      announce("Local inquiry saved. Nothing was sent.");
    });
  }

  document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-save-project]");
    if (button) toggleProject(button.getAttribute("data-save-project"));
  });

  renderShortlist();
  initFilters();
  initDrawings();
  initInquiry();
})();
