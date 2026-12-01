const DEMO_ROOT = document.documentElement.dataset.demoRoot || '';
(() => {
  "use strict";

  const STORAGE_KEY = "asterlane.booking.v1";
  const DEPARTMENTS = {
    "primary-care": {
      label: "Primary care",
      duration: "20 min",
      days: ["mon", "tue", "wed"],
      clinicians: [
        { id: "maya-chen", name: "Dr. Maya Chen", note: "Long-term conditions · English & Mandarin" },
        { id: "idris-bello", name: "Dr. Idris Bello", note: "Same-week concerns · English" }
      ]
    },
    pediatrics: {
      label: "Pediatrics",
      duration: "30 min",
      days: ["mon", "wed"],
      clinicians: [{ id: "sofia-alvarez", name: "Dr. Sofia Alvarez", note: "Children 0–16 · English & Spanish" }]
    },
    "womens-health": {
      label: "Women’s health",
      duration: "30 min",
      days: ["tue", "wed"],
      clinicians: [{ id: "nia-okafor", name: "Dr. Nia Okafor", note: "Life-stage care · English" }]
    },
    physiotherapy: {
      label: "Physiotherapy",
      duration: "40 min",
      days: ["tue", "wed"],
      clinicians: [{ id: "tomas-reed", name: "Tomás Reed", note: "Movement & recovery · English & Portuguese" }]
    },
    "community-support": {
      label: "Community support",
      duration: "30 min",
      days: ["tue", "wed"],
      clinicians: [{ id: "leila-khan", name: "Leila Khan", note: "Social prescribing · English & Urdu" }]
    }
  };

  const DAYS = {
    mon: { label: "Mon 30 Nov", short: "Mon 30 Nov", times: ["08:40", "09:20", "10:00", "11:40", "13:10", "14:30", "15:00", "16:30"] },
    tue: { label: "Tue 01 Dec", short: "Tue 01 Dec", times: ["08:40", "09:20", "10:00", "11:40", "13:10", "14:30", "15:00", "16:30"] },
    wed: { label: "Wed 02 Dec", short: "Wed 02 Dec", times: ["09:20", "10:00", "11:40", "13:10", "14:30", "15:00", "16:30"] }
  };

  const TAKEN = {
    "primary-care": { mon: ["10:00", "14:30"], tue: ["08:40"], wed: ["11:40"] },
    pediatrics: { mon: ["09:20"], wed: ["13:10"] },
    "womens-health": { tue: ["10:00"], wed: ["14:30"] },
    physiotherapy: { tue: ["11:40"], wed: ["15:00"] },
    "community-support": { tue: ["13:10"], wed: ["09:20"] }
  };

  function readStoredBooking() {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (_error) {
      return {};
    }
  }

  function writeStoredBooking(booking) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(booking));
    } catch (_error) {
      /* Local storage may be unavailable; the page still works for this visit. */
    }
  }

  function departmentOf(key) {
    return DEPARTMENTS[key] || DEPARTMENTS["primary-care"];
  }

  function clinicianOf(departmentKey, clinicianId) {
    const team = departmentOf(departmentKey);
    return team.clinicians.find((person) => person.id === clinicianId) || team.clinicians[0];
  }

  function updateHomeSummary() {
    const slots = [...document.querySelectorAll("[data-booking-summary]")];
    if (!slots.length) return;
    const booking = readStoredBooking();
    const team = booking.department ? departmentOf(booking.department) : null;
    const person = booking.department ? clinicianOf(booking.department, booking.clinician) : null;
    const day = booking.day && DAYS[booking.day] ? DAYS[booking.day] : null;
    slots.forEach((node) => {
      const key = node.getAttribute("data-booking-summary");
      if (key === "department") node.textContent = team ? team.label : "Not chosen yet";
      if (key === "time") node.textContent = day && booking.time ? `${day.short} · ${booking.time}` : "Choose a time";
      if (key === "clinician") node.textContent = person ? person.name : "Any available";
      if (key === "status") node.textContent = booking.code ? `Slip ${booking.code} · saved locally` : "Demo only · saved locally";
    });
  }

  function initBookingPage() {
    const form = document.querySelector("#booking-form");
    const departmentSelect = document.querySelector("#department-select");
    const clinicianSelect = document.querySelector("#clinician-select");
    const slotGrid = document.querySelector("#slot-grid");
    const scheduleStatus = document.querySelector("#schedule-status");
    const confirmButton = document.querySelector("#confirm-button");
    const receipt = document.querySelector("#receipt");
    const formError = document.querySelector("#form-error");
    const submitStatus = document.querySelector("#submit-status");
    if (!form || !departmentSelect || !clinicianSelect || !slotGrid) return;

    const params = new URLSearchParams(window.location.search);
    const stored = readStoredBooking();
    const state = {
      department: DEPARTMENTS[params.get("department")] ? params.get("department") : (DEPARTMENTS[stored.department] ? stored.department : "primary-care"),
      clinician: "",
      day: DAYS[params.get("day")] ? params.get("day") : (DAYS[stored.day] ? stored.day : "mon"),
      filter: "all",
      time: params.get("time") || stored.time || "",
      code: stored.code || ""
    };
    state.clinician = clinicianOf(state.department, params.get("clinician") || stored.clinician).id;
    if (!departmentOf(state.department).days.includes(state.day)) state.day = departmentOf(state.department).days[0];
    if (!DAY_POOL()[state.day].includes(state.time)) state.time = "";

    function DAY_POOL() {
      return Object.fromEntries(Object.entries(DAYS).map(([key, value]) => [key, value.times]));
    }

    function persist() {
      writeStoredBooking({
        department: state.department,
        clinician: state.clinician,
        day: state.day,
        time: state.time,
        code: state.code,
        name: readStoredBooking().name || "",
        notes: readStoredBooking().notes || ""
      });
    }

    function fillDepartments() {
      departmentSelect.innerHTML = "";
      Object.entries(DEPARTMENTS).forEach(([key, team]) => {
        const option = document.createElement("option");
        option.value = key;
        option.textContent = `${team.label} · ${team.duration}`;
        option.selected = key === state.department;
        departmentSelect.append(option);
      });
    }

    function fillClinicians() {
      const team = departmentOf(state.department);
      clinicianSelect.innerHTML = "";
      team.clinicians.forEach((person) => {
        const option = document.createElement("option");
        option.value = person.id;
        option.textContent = `${person.name} · ${person.note}`;
        option.selected = person.id === state.clinician;
        clinicianSelect.append(option);
      });
    }

    function renderDays() {
      document.querySelectorAll(".day-tab").forEach((button) => {
        const day = button.getAttribute("data-day");
        const available = departmentOf(state.department).days.includes(day);
        button.disabled = !available;
        button.setAttribute("aria-pressed", String(day === state.day));
        button.title = available ? "" : `${departmentOf(state.department).label} is not available on this day in the demo`;
      });
    }

    function renderFilters() {
      document.querySelectorAll(".filter-button").forEach((button) => {
        button.setAttribute("aria-pressed", String(button.getAttribute("data-filter") === state.filter));
      });
    }

    function isTaken(day, time) {
      return Boolean((TAKEN[state.department] && TAKEN[state.department][day] || []).includes(time));
    }

    function visibleTimes() {
      const all = DAYS[state.day].times;
      if (state.filter === "morning") return all.filter((time) => Number(time.slice(0, 2)) < 12);
      if (state.filter === "afternoon") return all.filter((time) => Number(time.slice(0, 2)) >= 12);
      return all;
    }

    function renderSlots() {
      slotGrid.innerHTML = "";
      const times = visibleTimes();
      if (!times.length) {
        const empty = document.createElement("p");
        empty.className = "status-line";
        empty.textContent = "No times match this filter. Show all times to see the full demo day.";
        slotGrid.append(empty);
        scheduleStatus.textContent = "No times match this filter.";
        return;
      }
      times.forEach((time) => {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "slot";
        button.textContent = time;
        button.setAttribute("aria-pressed", String(time === state.time));
        button.disabled = isTaken(state.day, time);
        if (button.disabled) button.setAttribute("aria-label", `${time}, already taken in the demo`);
        button.addEventListener("click", () => {
          state.time = time;
          state.code = "";
          persist();
          renderSlots();
          renderChoices();
          scheduleStatus.textContent = `${DAYS[state.day].short} at ${time} selected. Add your details to keep the demo slip.`;
          const nameInput = document.querySelector("#patient-name");
          if (nameInput) nameInput.focus();
        });
        slotGrid.append(button);
      });
      scheduleStatus.textContent = `${departmentOf(state.department).label} · ${DAYS[state.day].short} · ${times.length} demo times shown.`;
    }

    function renderChoices() {
      const team = departmentOf(state.department);
      const person = clinicianOf(state.department, state.clinician);
      document.querySelectorAll("[data-choice]").forEach((node) => {
        const key = node.getAttribute("data-choice");
        if (key === "department") node.textContent = team.label;
        if (key === "clinician") node.textContent = person.name;
        if (key === "time") node.textContent = state.time ? `${DAYS[state.day].short} · ${state.time}` : "Choose a slot";
      });
      confirmButton.disabled = !state.time;
      submitStatus.textContent = state.time ? "Ready to keep the demo slip. Your details stay in this browser." : "Choose a demo time to continue.";
    }

    function resetErrors() {
      formError.hidden = true;
      ["#patient-name", "#patient-email", "#demo-consent"].forEach((selector) => {
        const input = document.querySelector(selector);
        if (input) input.removeAttribute("aria-invalid");
      });
    }

    function showError(message, focusTarget) {
      formError.textContent = message;
      formError.hidden = false;
      if (focusTarget) focusTarget.setAttribute("aria-invalid", "true");
      formError.focus();
    }

    departmentSelect.addEventListener("change", () => {
      state.department = departmentSelect.value;
      state.clinician = departmentOf(state.department).clinicians[0].id;
      state.time = "";
      state.code = "";
      if (!departmentOf(state.department).days.includes(state.day)) state.day = departmentOf(state.department).days[0];
      persist();
      fillClinicians();
      renderDays();
      renderSlots();
      renderChoices();
    });

    clinicianSelect.addEventListener("change", () => {
      state.clinician = clinicianSelect.value;
      state.time = "";
      state.code = "";
      persist();
      renderSlots();
      renderChoices();
    });

    document.querySelectorAll(".day-tab").forEach((button) => {
      button.addEventListener("click", () => {
        const day = button.getAttribute("data-day");
        if (!departmentOf(state.department).days.includes(day)) return;
        state.day = day;
        state.time = "";
        state.code = "";
        persist();
        renderDays();
        renderSlots();
        renderChoices();
      });
    });

    document.querySelectorAll(".filter-button").forEach((button) => {
      button.addEventListener("click", () => {
        state.filter = button.getAttribute("data-filter") || "all";
        renderFilters();
        renderSlots();
      });
    });

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      resetErrors();
      const nameInput = document.querySelector("#patient-name");
      const emailInput = document.querySelector("#patient-email");
      const consent = document.querySelector("#demo-consent");
      const name = nameInput.value.trim();
      const email = emailInput.value.trim();
      const emailValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
      const problems = [];
      if (!state.time) problems.push("Choose a demo time.");
      if (!name) {
        problems.push("Add the name for the slip.");
        nameInput.setAttribute("aria-invalid", "true");
      }
      if (!emailValid) {
        problems.push("Add a valid email for the demo slip.");
        emailInput.setAttribute("aria-invalid", "true");
      }
      if (!consent.checked) problems.push("Confirm that you understand this is a demonstration.");
      if (problems.length) {
        showError(problems.join(" "), !name ? nameInput : (!emailValid ? emailInput : null));
        return;
      }

      const person = clinicianOf(state.department, state.clinician);
      const code = `AL-${String(3100 + Math.floor(Math.random() * 780))}`;
      confirmButton.disabled = true;
      confirmButton.querySelector(".confirm-label").textContent = "Saving demo slip…";
      submitStatus.textContent = "Saving the demonstration slip in this browser.";

      window.setTimeout(() => {
        state.code = code;
        const existing = readStoredBooking();
        writeStoredBooking({ ...existing, department: state.department, clinician: state.clinician, day: state.day, time: state.time, code, name, notes: document.querySelector("#patient-notes").value.trim() });
        document.querySelector("#receipt-code").textContent = code;
        document.querySelector("#receipt-department").textContent = departmentOf(state.department).label;
        document.querySelector("#receipt-clinician").textContent = person.name;
        document.querySelector("#receipt-time").textContent = `${DAYS[state.day].label} · ${state.time}`;
        document.querySelector("#receipt-name").textContent = name;
        form.hidden = true;
        receipt.hidden = false;
        receipt.focus();
        confirmButton.querySelector(".confirm-label").textContent = "Keep this demo slip";
        submitStatus.textContent = "Demo slip kept in this browser only.";
        renderChoices();
      }, window.matchMedia("(prefers-reduced-motion: reduce)").matches ? 60 : 480);
    });

    document.querySelector("#edit-booking").addEventListener("click", () => {
      receipt.hidden = true;
      form.hidden = false;
      state.code = "";
      persist();
      resetErrors();
      confirmButton.disabled = !state.time;
      document.querySelector("#patient-name").focus();
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !receipt.hidden) {
        receipt.hidden = true;
        form.hidden = false;
        state.code = "";
        persist();
        resetErrors();
        confirmButton.disabled = !state.time;
        document.querySelector("#patient-name").focus();
      }
    });

    fillDepartments();
    fillClinicians();
    renderDays();
    renderFilters();
    renderSlots();
    renderChoices();
    persist();
  }

  updateHomeSummary();
  initBookingPage();
})();
