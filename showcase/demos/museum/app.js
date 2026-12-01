const DEMO_ROOT = document.documentElement.dataset.demoRoot || '';
/* The River Remembers — local-only museum guide, four linked routes */
(function () {
  "use strict";

  const STORE_KEY = "river.guide.v1";
  const MAX_ROUTE = 5;
  const TODAY = "Mon 30 Nov 2026";

  const OBJECTS = {
    vessel: {
      title: "Vessel for a Low Tide",
      accession: "RM.014",
      room: "01", roomName: "Clay",
      meta: "c. 1840 · Earthenware and ash glaze",
      material: "Earthenware, ash glaze",
      dimensions: "31 × 24 × 22 cm",
      condition: "Stable. Two glaze losses at the rim; no active flaking.",
      credit: "Gift of the Ferrer family, 1962",
      note: "A low, open form for holding what the tide leaves behind. The ash glaze pooled at the rim like a second waterline.",
      short: "A low vessel whose uneven rim records the moment the potter stopped.",
      label: [
        "The maker left the rim deliberately uneven. Run a finger along it and the edge rises and falls by almost a centimetre — enough to feel, not enough to see from the doorway.",
        "Ash glaze was gathered from the kiln floor and thrown over the damp clay. It pooled at the rim during firing, leaving a dark line that looks like a second waterline. The vessel was probably used for wet goods: brine, pickles, or the small fish sold at the lower market.",
        "It is displayed at the height of a low table rather than a plinth. The museum wants you to look down into it, the way its first owner would have."
      ],
      quote: "The river is still deciding where the edge should be.",
      transcript: "The maker left the rim uneven. Run a finger along it — the river is still deciding where the edge should be.",
      minutes: 2,
      why: "Begin low. The vessel sets the height of the visit and the habit of looking down.",
      listen: "Stand at the left of the plate. The glaze catches the skylight only when you are below the rim.",
      related: ["pigment", "textile", "rain"],
      provenance: [
        ["c. 1840", "Made in the lower kilns", "Attributed to an unnamed workshop on the south bank, based on the clay body and ash-glaze recipe."],
        ["1871", "First documented", "Listed in a household inventory as “one large brine pot, cracked at the lip”."],
        ["1962", "Entered the collection", "Gift of the Ferrer family, together with three cooking jars and a ledger cloth."],
        ["2018", "Conserved", "Surface cleaned; two loose glaze flakes consolidated with a reversible adhesive. No reconstruction."],
        ["2024", "On view", "Shown in Room 01 at table height, against the north wall."]
      ]
    },
    pigment: {
      title: "Ochre Weather",
      accession: "RM.018",
      room: "01", roomName: "Clay",
      meta: "1998 · Pigment on river paper",
      material: "River sediment, gum arabic, paper",
      dimensions: "62 × 48 cm",
      condition: "Good. Slight tide-line at the lower edge; kept at 45 lux.",
      credit: "Studio gift of the artist, 2015",
      note: "A weather study made from sediment gathered downstream. The surface is less a painting than a sample of the river's colour after rain.",
      short: "A pigment field ground from the riverbank after a week of rain.",
      label: [
        "The artist collected sediment at four points downstream after a week of rain, dried it, and ground it into pigment. The result is not a view of the river but a sample of it: the colour of the bank suspended in gum arabic.",
        "The darker band across the lower third is the second flooding of the season. The artist did not label it. The museum has kept the original studio note, which reads only “after the second water, 14 Sept”.",
        "Look for the pale circles where the paper resisted the pigment. They are not damage. They are the places where the brush was lifted and the river was allowed to stay absent."
      ],
      quote: "What looks like a stain is a small record of where the water had been.",
      transcript: "The artist ground the bank into paint. What looks like a stain is a small record of where the water had been.",
      minutes: 2,
      why: "Move from vessel to surface: the same clay, now ground into colour.",
      listen: "The pigment changes with the hour. At 14:00 the lower band reads warmer than it does at opening.",
      related: ["vessel", "rain", "stone"],
      provenance: [
        ["1998", "Made", "Pigment collected downstream after the September flood and worked on river paper in the artist’s studio."],
        ["1999", "First shown", "Included in a two-room survey of river work at the old customs house."],
        ["2015", "Studio gift", "Given to the museum with the artist’s working notes and four sediment samples."],
        ["2022", "Reframed", "Mounted on an aluminium honeycomb panel with a reversible facing."],
        ["2026", "On view", "Shown in Room 01 under a 45-lux limit."]
      ]
    },
    textile: {
      title: "River Ledger Cloth",
      accession: "RM.027",
      room: "02", roomName: "Water",
      meta: "c. 1912 · Indigo-dyed linen",
      material: "Indigo-dyed linen, cotton thread",
      dimensions: "148 × 92 cm",
      condition: "Fair. Faded fold lines; supported on a padded board.",
      credit: "Purchased from the Bellweather estate, 1978",
      note: "A length of household linen marked with crossing lines. The blue was dipped in river water, then worked into a private account of floods.",
      short: "A household cloth that counted floods in bands of indigo.",
      label: [
        "This is not a decorative textile. The dark bands are a record. Each one marks a season when the river came further into the house than the year before, dyed in indigo mixed with river water.",
        "The cloth was found folded in a cedar chest with a note pinned to the corner: “keep the high years.” The note is lost; the folds remain. You can still see where the linen sat against itself for decades.",
        "The museum has not tried to flatten the cloth completely. A padded board supports the folds so that the memory of storage stays visible."
      ],
      quote: "Count the crossings, not the threads.",
      transcript: "Count the crossings, not the threads. Each dark band records a season when the water came further into the house.",
      minutes: 3,
      why: "Cross into water. The cloth turns a household object into a flood record.",
      listen: "Look at the cloth from the right edge. The indigo shifts from blue to near-black as the light falls.",
      related: ["bell", "vessel", "rain"],
      provenance: [
        ["c. 1912", "Made", "Woven and dyed in a household on the lower river; the maker is not recorded."],
        ["1936", "Flood record", "The highest band is dated by a pinned note to the spring flood of that year."],
        ["1978", "Entered the collection", "Purchased from the Bellweather estate after the house was sold."],
        ["2009", "Stabilised", "Fold lines supported; loose threads couched with dyed silk."],
        ["2025", "Rotated", "Removed from display for six months under the light-rotation schedule."]
      ]
    },
    bell: {
      title: "Tide Bell",
      accession: "RM.042",
      room: "02", roomName: "Water",
      meta: "1926 · Cast bronze",
      material: "Cast bronze, iron bracket",
      dimensions: "28 × 22 × 22 cm",
      condition: "Stable. Clapper missing; surface patina retained.",
      credit: "Transferred from the harbour authority, 1991",
      note: "A small bell cast for a ferry landing. The clapper is missing; the object keeps the shape of a sound rather than the sound itself.",
      short: "A ferry bell with no clapper, kept for the pause it still implies.",
      label: [
        "The bell hung at the north ferry landing for thirty-three years. It was rung by hand when the water was high enough to cancel the crossing, and by the ferryman when the last boat had gone.",
        "The clapper was removed when the landing closed. Without it the bell is silent, but the shape of the mouth still suggests a sound. Visitors often lean toward it, as if the silence were a volume that could be turned up.",
        "The museum has resisted the temptation to supply a recording. The object is about the pause after the bell, not the bell itself."
      ],
      quote: "The ferry is gone, but the pause is still here.",
      transcript: "Listen for the pause after the bell. The ferry is gone, but the pause is still here.",
      minutes: 2,
      why: "Stay in water, but change the sense: from looking to listening.",
      listen: "Wait beside the bell for one full minute. The room’s ventilation becomes the sound the bell no longer makes.",
      related: ["textile", "stone", "rain"],
      provenance: [
        ["1926", "Cast", "Made for the north ferry landing by a foundry in the harbour district."],
        ["1926–1959", "In service", "Rung by hand for high water, fog, and the last crossing of the day."],
        ["1959", "Landing closed", "Clapper removed; the bell was stored by the harbour authority."],
        ["1991", "Transferred", "Accepted into the collection with the original iron bracket."],
        ["2020", "Rehung", "Mounted at ear height so the missing clapper is visible."]
      ]
    },
    stone: {
      title: "Stone Listener",
      accession: "RM.031",
      room: "03", roomName: "Light",
      meta: "Unknown · River stone and iron",
      material: "River stone, wrought iron",
      dimensions: "112 × 58 × 46 cm",
      condition: "Stable. Iron cradle lightly corroded; stone unpainted.",
      credit: "Found in the collection store, 1988",
      note: "A river stone held in a thin iron cradle. Its scale is deliberately awkward: too large for the room, too quiet to compete with it.",
      short: "An over-scale river stone in an iron cradle, displayed at the edge of the room.",
      label: [
        "The stone was dredged from the navigation channel in 1954 and kept by a dockworker for thirty-four years. He called it the listener because people told it things while waiting for the ferry.",
        "The iron cradle is later. It does not hold the stone up; it only keeps the stone from rolling away. There is a difference, and the label wants you to notice it.",
        "The sculpture is placed at the edge of Room 03 so that it catches the skylight from one side. Walk around it slowly. The stone is the same object from every angle, but the room is not."
      ],
      quote: "The cradle does not hold the stone up. It only keeps the stone from rolling away.",
      transcript: "The cradle does not hold the stone up. It only keeps the stone from rolling away. There is a difference.",
      minutes: 3,
      why: "Climb into light. The largest object in the collection is also the quietest.",
      listen: "Stand at the right side of the stone. The skylight warms a strip of iron that is cool everywhere else.",
      related: ["bell", "pigment", "vessel"],
      provenance: [
        ["Unknown", "Formed", "A river stone of uncertain origin, smoothed by the navigation channel."],
        ["1954", "Dredged", "Recovered during channel maintenance and kept by a dockworker."],
        ["1988", "Entered the store", "Found in the collection store without a record; accession number assigned retrospectively."],
        ["2019", "Mounted", "Set in a new wrought-iron cradle modelled on the dockworker’s sketch."],
        ["2024", "On view", "Placed at the edge of Room 03 to catch the skylight."]
      ]
    },
    rain: {
      title: "Rain Measure",
      accession: "RM.055",
      room: "03", roomName: "Light",
      meta: "1964 · Glass, brass, and ink",
      material: "Glass, brass, ink",
      dimensions: "54 × 38 × 12 cm",
      condition: "Good. One tube resealed; original ink lines faint.",
      credit: "Gift of the Civic Survey Office, 2006",
      note: "Two glass tubes set in a brass frame, once used to compare rainfall across a single street. The ink lines have faded into the glass.",
      short: "A two-tube rain gauge built to compare one street with itself.",
      label: [
        "The instrument held two glass tubes a metre apart, one at each end of a narrow street. The survey office used it to argue that rainfall in the city was not one number but a set of local disagreements.",
        "The brass frame is original. The tubes were replaced twice, and the faint ink lines on the left tube were added by a technician who did not trust the printed scale.",
        "The work is displayed near the skylight because the glass needs raking light to be read. Stand slightly to the left and the two tubes overlap into a single column."
      ],
      quote: "The instrument was less interested in the average than in the argument between neighbours.",
      transcript: "The two tubes rarely matched. The instrument was less interested in the average than in the argument between neighbours.",
      minutes: 3,
      why: "End with measurement: the room turns weather into a set of local differences.",
      listen: "Move one step left. The two glass tubes line up and the street becomes a single measure.",
      related: ["stone", "textile", "pigment"],
      provenance: [
        ["1964", "Made", "Built for the Civic Survey Office to compare rainfall at two ends of a street."],
        ["1965", "In survey use", "Deployed for one season; the field notebook records 41 paired readings."],
        ["1983", "Retired", "Replaced by a standard gauge; stored in the survey office basement."],
        ["2006", "Gift", "Transferred to the museum with the field notebook and two spare tubes."],
        ["2021", "Prepared for display", "One tube resealed; original ink lines stabilised behind glass."]
      ]
    }
  };

  const ROOMS = {
    "01": { name: "Clay", line: "Objects that hold, carry, and remember the bank.", copy: "Room 01 is the lowest and warmest room. Its wall is hung close to table height, so the first movement of the visit is downward: into vessels, pigment, and the colour of the bank.", time: "12 min" },
    "02": { name: "Water", line: "Objects that count, cross, and keep time.", copy: "Room 02 is narrower and cooler. The river is heard through a floor grille, and the wall colour shifts toward indigo. The objects here are records of crossing: cloth, bell, and the household account of floods.", time: "15 min" },
    "03": { name: "Light", line: "Objects that measure, wait, and refuse to compete.", copy: "Room 03 sits under a long skylight. The light changes through the day, so the room is hung with objects that can wait: stone, glass, and a measure that was never quite satisfied with one number.", time: "14 min" }
  };

  const TRANSITIONS = {
    "01>02": "Leave the clay through the narrow river corridor. The light drops; the wall turns from ochre to indigo.",
    "02>03": "Climb the three steps into the light room. The river sound fades under the skylight.",
    "03>01": "Return along the north wall. After the white light, the clay reads warmer than it did at the start.",
    "01>03": "Pass the water room without stopping. The jump from clay to light is deliberately abrupt.",
    "03>02": "Step down into the water room. The indigo wall makes the stone’s shadow look heavier.",
    "02>01": "Turn back toward the bank. The clay room is the quietest place to end.",
    "same": "Stay in the same room and let the change of scale do the work."
  };

  const ART = {
    vessel: `<svg viewBox="0 0 300 350" role="img" aria-label="Illustration of an earthenware vessel with an uneven rim"><rect width="300" height="350" fill="#e7dccb"/><ellipse cx="152" cy="300" rx="96" ry="17" fill="#b9a78d" opacity=".55"/><path d="M89 145c-12 35-21 85-7 121 11 28 34 41 69 41s60-14 70-42c12-36 0-84-15-120-12-28-31-39-58-39s-47 12-59 39Z" fill="#b85b3d"/><path d="M111 141c10 25 11 84 2 119-7 27-17 40-31 45 14 9 33 13 53 13 22 0 38-4 52-12-14-8-23-22-29-49-7-37-5-92 5-116" fill="#c97650" opacity=".72"/><ellipse cx="150" cy="137" rx="60" ry="20" fill="#5c3129"/><ellipse cx="150" cy="133" rx="48" ry="13" fill="#d8c1a8"/><path d="M103 190c19 15 34 6 47 17s27 7 42-3M111 242c14-8 28-2 38 5s23 5 36-5" fill="none" stroke="#7b3829" stroke-width="2" opacity=".55"/><path d="M57 95h32M215 84h29M62 272h37" stroke="#8c7b66" stroke-width="1" opacity=".55"/></svg>`,
    pigment: `<svg viewBox="0 0 300 320" role="img" aria-label="Illustration of an ochre pigment field on paper"><rect width="280" height="320" fill="#f0e6d6"/><path d="M24 229c39-19 49-69 81-88s47 29 75 9 37-75 72-84v109c-32 21-39 73-75 87s-51-24-80-2-42 55-73 51Z" fill="#b85b3d" opacity=".83"/><path d="M35 252c28-12 37-52 65-58s47 26 70 8 37-55 65-63" fill="none" stroke="#733826" stroke-width="2" opacity=".65"/><path d="M52 65h112M43 82h78M70 287h105" stroke="#18252b" stroke-width="1" opacity=".5"/><circle cx="219" cy="58" r="7" fill="#2f6373"/></svg>`,
    textile: `<svg viewBox="0 0 210 255" role="img" aria-label="Illustration of an indigo-dyed ledger cloth"><rect width="210" height="255" fill="#2f6373"/><path d="M0 34h210M0 70h210M0 107h210M0 145h210M0 182h210M0 220h210" stroke="#7fa4aa" stroke-width="1" opacity=".3"/><path d="M0 48h210M0 84h210M0 122h210M0 160h210M0 198h210" stroke="#1c4651" stroke-width="1" opacity=".4"/><path d="M11 214c25-29 38 8 59-11s35 9 58-10 43 10 67-8" fill="none" stroke="#e7dccb" stroke-width="2" opacity=".75"/><path d="M21 47c18 24 34-5 52 12s31 5 46 18 34-6 53 9" fill="none" stroke="#b85b3d" stroke-width="1.8" opacity=".8"/><g fill="#d8c1a8" opacity=".7"><circle cx="38" cy="108" r="3"/><circle cx="86" cy="137" r="2"/><circle cx="132" cy="95" r="3"/><circle cx="174" cy="168" r="2"/></g></svg>`,
    bell: `<svg viewBox="0 0 250 300" role="img" aria-label="Illustration of a bronze tide bell with a missing clapper"><rect width="250" height="300" fill="#dfe3dc"/><path d="M76 236c12-24 17-64 17-100 0-46 27-72 62-72s62 26 62 72c0 36 5 76 17 100Z" fill="#9a7e52"/><path d="M93 225c10-28 13-63 13-91 0-44 21-66 49-66 12 0 22 4 30 12-24 2-38 24-38 58 0 36-3 76-12 104Z" fill="#c0a36b" opacity=".75"/><path d="M91 236c32 15 70 15 101 0" fill="none" stroke="#5f4d31" stroke-width="5"/><path d="M155 62c0-20 23-20 23 0" fill="none" stroke="#5f4d31" stroke-width="6"/><circle cx="166" cy="254" r="10" fill="#5f4d31"/><path d="M28 270c22-13 35 11 58-2s37 10 59-2 36 10 69-4" fill="none" stroke="#2f6373" stroke-width="2" opacity=".72"/></svg>`,
    stone: `<svg viewBox="0 0 470 590" role="img" aria-label="Illustration of a large river stone held in a thin iron cradle"><rect width="470" height="590" fill="#3b302b"/><path d="M84 520c8-92 20-164 53-231 17-34 28-72 31-114 2-31 22-57 55-62 36-6 65 14 71 48 5 28 1 55 13 79 28 54 47 155 55 273 3 42-17 62-61 62H129c-31 0-48-18-45-55Z" fill="#7b6a5d"/><path d="M179 268c-2-54 15-98 54-126 30-22 61-17 78 9 14 22 12 52 1 74-15 31-45 45-79 45-24 0-42 12-54 37-8-12-8-26 0-39Z" fill="#9d8c7c" opacity=".78"/><path d="M149 389c25-17 51-16 75-2 33 19 66 18 96 1" fill="none" stroke="#4b3e36" stroke-width="6" opacity=".65"/><path d="M136 458c42-12 77-10 111 2 35 13 70 11 103-4" fill="none" stroke="#4b3e36" stroke-width="4" opacity=".5"/><path d="M174 211c13-19 29-30 48-35M288 205c-9-25-23-38-43-43" fill="none" stroke="#b9a999" stroke-width="2" opacity=".55"/><path d="M101 530h282M128 504h226" stroke="#211c19" stroke-width="7" opacity=".72"/><path d="M120 530l-9 34M382 530l9 34M101 530h282" stroke="#211c19" stroke-width="3" opacity=".55"/><path d="M88 92h54M336 78h47M92 360h39" stroke="#c2b3a6" stroke-width="1" opacity=".3"/></svg>`,
    rain: `<svg viewBox="0 0 310 340" role="img" aria-label="Illustration of a two-tube rain measure in a brass frame"><rect width="310" height="340" fill="#e7e9e2"/><path d="M58 263h180" stroke="#18252b" stroke-width="2"/><path d="M83 263V97h63v166M185 263V143h61v120" fill="none" stroke="#2f6373" stroke-width="3"/><path d="M91 132c12 7 18 17 25 12s13-16 22-9M193 176c9 6 15 15 22 9s12-11 20-5" fill="none" stroke="#b85b3d" stroke-width="2"/><g fill="#b85b3d"><circle cx="49" cy="82" r="3"/><circle cx="251" cy="107" r="3"/><circle cx="228" cy="57" r="2"/><circle cx="64" cy="212" r="2"/></g><path d="M34 300h244" stroke="#18252b" stroke-width="1" opacity=".35"/></svg>`
  };

  function defaultState() {
    return { route: ["vessel", "textile"], saved: [], room: "all", slot: "11:30", confirmed: null, viewed: [] };
  }
  function readStore() {
    const base = defaultState();
    try {
      const raw = JSON.parse(window.localStorage.getItem(STORE_KEY) || "null");
      if (!raw || typeof raw !== "object") return base;
      const route = Array.isArray(raw.route) ? raw.route.filter((id) => OBJECTS[id]).slice(0, MAX_ROUTE) : base.route;
      const saved = Array.isArray(raw.saved) ? raw.saved.filter((id) => OBJECTS[id]) : [];
      const viewed = Array.isArray(raw.viewed) ? raw.viewed.filter((id) => OBJECTS[id]) : [];
      return {
        route,
        saved,
        room: ["all", "01", "02", "03"].includes(raw.room) ? raw.room : "all",
        slot: typeof raw.slot === "string" ? raw.slot : base.slot,
        confirmed: raw.confirmed && typeof raw.confirmed === "object" ? raw.confirmed : null,
        viewed
      };
    } catch (_error) { return base; }
  }
  const state = readStore();
  function saveStore() {
    try { window.localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (_error) { /* local demo only */ }
  }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.from((root || document).querySelectorAll(sel)); }
  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function money() { return ""; }
  function totalMinutes(ids) { return (ids || state.route).reduce((sum, id) => sum + OBJECTS[id].minutes, 0); }
  function roomList(ids) { return [...new Set((ids || state.route).map((id) => OBJECTS[id].room))].sort(); }
  function roomLabel(ids) {
    const rooms = roomList(ids);
    if (!rooms.length) return "no rooms";
    return rooms.map((code) => `${code} ${ROOMS[code].name}`).join(" · ");
  }
  function routeLabel() { return `${state.route.length} of ${MAX_ROUTE} stops`; }
  function updateCounts() {
    $$("[data-route-count]").forEach((node) => { node.textContent = String(state.route.length).padStart(2, "0"); });
    $$("[data-saved-count]").forEach((node) => { node.textContent = String(state.saved.length).padStart(2, "0"); });
  }
  function inRoute(id) { return state.route.includes(id); }
  function isSaved(id) { return state.saved.includes(id); }
  function toggleRoute(id, announce) {
    if (inRoute(id)) {
      state.route = state.route.filter((item) => item !== id);
      state.confirmed = null;
      saveStore(); updateCounts();
      if (announce) announce(`${OBJECTS[id].title} removed. ${state.route.length} stops saved in this browser.`);
      return "removed";
    }
    if (state.route.length >= MAX_ROUTE) {
      if (announce) announce(`This route is full at ${MAX_ROUTE} stops. Remove a stop before adding another object.`, true);
      return "full";
    }
    state.route.push(id);
    state.confirmed = null;
    saveStore(); updateCounts();
    if (announce) announce(`${OBJECTS[id].title} added as stop ${state.route.length}. Saved in this browser only.`);
    return "added";
  }
  function toggleSaved(id) {
    if (isSaved(id)) state.saved = state.saved.filter((item) => item !== id);
    else state.saved.push(id);
    saveStore(); updateCounts();
    return isSaved(id);
  }
  function transitionText(prevId, id) {
    const from = OBJECTS[prevId].room;
    const to = OBJECTS[id].room;
    return TRANSITIONS[`${from}>${to}`] || TRANSITIONS.same;
  }

  /* ---------- shared header/footer ---------- */
  updateCounts();

  /* ---------- home ---------- */
  function initHome() {
    const list = $("#home-route-list");
    if (!list) return;
    list.innerHTML = "";
    if (!state.route.length) {
      list.appendChild(el("p", "route-empty", "No stops yet. Begin with the vessel, or build a walk in the route planner."));
    } else {
      state.route.forEach((id, index) => {
        const object = OBJECTS[id];
        const row = el("a", "route-preview-item");
        row.href = DEMO_ROOT + `/object/stone-listener/?object=${id}`;
        row.append(
          el("span", "no", String(index + 1).padStart(2, "0")),
          (() => { const t = el("span", "title", object.title); t.appendChild(el("small", "", `Room ${object.room} ${object.roomName} · ${object.minutes} min`)); return t; })(),
          el("span", "min", `${object.minutes} min`)
        );
        list.appendChild(row);
      });
    }
    const total = $("#home-route-total");
    if (total) total.textContent = `${totalMinutes()} min`;
    const meta = $("#home-route-meta");
    if (meta) meta.textContent = `${state.route.length} stops · ${roomLabel()}`;
  }

  /* ---------- collection ---------- */
  function initCollection() {
    const wall = $("#gallery-wall");
    if (!wall) return;
    const inspector = $("#inspector");
    const plates = $$(".plate", wall);
    const wraps = $$(".plate-wrap", wall);
    const roomButtons = $$(".filter[data-room]");
    const indexBody = $("#index-body");
    const count = $("#wall-count");
    const search = $("#collection-search");
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    const mobileQuery = window.matchMedia("(max-width: 820px)");
    let selected = state.room === "all" ? "vessel" : (Object.keys(OBJECTS).find((id) => OBJECTS[id].room === state.room) || "vessel");
    let playing = false;
    let progress = 0;
    let timer = null;

    function wrapFor(id) { return wraps.find((wrap) => wrap.dataset.object === id); }
    function visibleWraps() { return wraps.filter((wrap) => !wrap.hidden); }
    function message(text, alert) {
      const node = $("#inspector-message");
      if (!node) return;
      node.textContent = text;
      node.setAttribute("role", alert ? "alert" : "status");
    }
    function stopGuide(reset) {
      if (timer) window.clearInterval(timer);
      timer = null; playing = false;
      const block = $("#guide-block");
      if (block) block.classList.remove("is-playing");
      const button = $("#guide-button");
      if (button) { button.setAttribute("aria-pressed", "false"); button.innerHTML = 'Play simulated guide <span aria-hidden="true">▶</span>'; }
      if (reset) {
        progress = 0;
        const fill = $("#guide-progress-fill"); if (fill) fill.style.width = "0%";
        const status = $("#guide-status"); if (status) status.textContent = `Guide ready · ${OBJECTS[selected].minutes} min`;
      }
    }
    function toggleGuide() {
      if (playing) {
        stopGuide(false);
        const status = $("#guide-status"); if (status) status.textContent = `Guide paused · ${Math.round(progress)}% heard`;
        return;
      }
      if (progress >= 100) { progress = 0; const fill = $("#guide-progress-fill"); if (fill) fill.style.width = "0%"; }
      playing = true;
      const block = $("#guide-block"); if (block) block.classList.add("is-playing");
      const button = $("#guide-button"); if (button) { button.setAttribute("aria-pressed", "true"); button.innerHTML = 'Pause simulated guide <span aria-hidden="true">❚❚</span>'; }
      const status = $("#guide-status"); if (status) status.textContent = `Playing simulated guide · ${OBJECTS[selected].minutes} min`;
      const duration = OBJECTS[selected].minutes * 1300;
      const step = 100 / (duration / 120);
      timer = window.setInterval(() => {
        progress = Math.min(100, progress + step);
        const fill = $("#guide-progress-fill"); if (fill) fill.style.width = `${progress}%`;
        if (progress >= 100) {
          stopGuide(false);
          if (status) status.textContent = `Guide finished · ${OBJECTS[selected].minutes} min`;
          if (button) button.innerHTML = 'Replay simulated guide <span aria-hidden="true">↻</span>';
        }
      }, 120);
    }
    function fillInspector() {
      const object = OBJECTS[selected];
      $("#inspector-accession").textContent = `${object.accession} · ROOM ${object.room} · ${object.roomName.toUpperCase()}`;
      $("#inspector-title").textContent = object.title;
      $("#inspector-meta").textContent = object.meta;
      $("#inspector-note").textContent = object.note;
      $("#guide-transcript").textContent = `“${object.transcript}”`;
      const routeButton = $("#inspector-route");
      routeButton.textContent = inRoute(selected) ? "Remove from route" : "Add to route";
      routeButton.setAttribute("aria-pressed", String(inRoute(selected)));
      const saveButton = $("#inspector-save");
      saveButton.textContent = isSaved(selected) ? "Saved object ✓" : "Save object";
      saveButton.setAttribute("aria-pressed", String(isSaved(selected)));
      const indexSaveButton = $(`#index-body [data-save-index="${selected}"]`);
      if (indexSaveButton) {
        indexSaveButton.textContent = isSaved(selected) ? "Saved ✓" : "Save";
        indexSaveButton.setAttribute("aria-pressed", String(isSaved(selected)));
      }
      $("#inspector-open").href = DEMO_ROOT + `/object/stone-listener/?object=${selected}`;
      const block = $("#guide-block"); if (block) block.classList.remove("is-playing");
      $("#guide-status").textContent = `Guide ready · ${object.minutes} min`;
      $("#guide-progress-fill").style.width = "0%";
    }
    function placeInspector() {
      if (!inspector || inspector.hidden) return;
      const wrap = wrapFor(selected);
      if (!wrap || wrap.hidden) return;
      if (mobileQuery.matches) {
        if (inspector.previousElementSibling !== wrap) wrap.insertAdjacentElement("afterend", inspector);
        inspector.style.left = ""; inspector.style.top = "";
        return;
      }
      if (inspector.parentElement !== wall) wall.appendChild(inspector);
      const wallRect = wall.getBoundingClientRect();
      const plateRect = wrap.getBoundingClientRect();
      const width = inspector.offsetWidth;
      const height = inspector.offsetHeight;
      let left = plateRect.left - wallRect.left + plateRect.width * 0.56;
      let top = plateRect.top - wallRect.top + Math.min(plateRect.height * 0.46, 230);
      left = Math.max(14, Math.min(left, wall.clientWidth - width - 18));
      top = Math.max(18, Math.min(top, Math.max(18, wall.scrollHeight - height - 18)));
      inspector.style.left = `${Math.round(left)}px`;
      inspector.style.top = `${Math.round(top)}px`;
    }
    function setPressed() {
      plates.forEach((plate) => {
        const id = plate.closest(".plate-wrap").dataset.object;
        plate.setAttribute("aria-pressed", String(id === selected));
      });
    }
    function selectObject(id, options) {
      if (!OBJECTS[id]) return;
      selected = id;
      stopGuide(true);
      setPressed();
      fillInspector();
      inspector.hidden = false;
      placeInspector();
      if (options && options.scroll) {
        const wrap = wrapFor(id);
        if (wrap) wrap.scrollIntoView({ behavior: reduceMotion.matches ? "auto" : "smooth", block: "center" });
      }
    }
    function syncFilters() {
      const query = (search.value || "").trim().toLowerCase();
      let visible = 0;
      wraps.forEach((wrap) => {
        const object = OBJECTS[wrap.dataset.object];
        const haystack = `${object.title} ${object.accession} ${object.roomName} ${object.meta} ${object.material}`.toLowerCase();
        const roomOk = state.room === "all" || object.room === state.room;
        const queryOk = !query || haystack.includes(query);
        wrap.hidden = !(roomOk && queryOk);
        if (!wrap.hidden) visible += 1;
      });
      roomButtons.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.room === state.room)));
      if (count) count.textContent = `${String(visible).padStart(2, "0")} object${visible === 1 ? "" : "s"} · ${state.room === "all" ? "full hang" : `Room ${state.room} ${ROOMS[state.room].name}`}`;
      if (indexBody) {
        $$("tr", indexBody).forEach((tr) => {
          const object = OBJECTS[tr.dataset.object];
          const haystack = `${object.title} ${object.accession} ${object.roomName} ${object.meta} ${object.material}`.toLowerCase();
          tr.hidden = !((state.room === "all" || object.room === state.room) && (!query || haystack.includes(query)));
        });
      }
      const selectedWrap = wrapFor(selected);
      if ((!selectedWrap || selectedWrap.hidden) && visible) {
        const first = wraps.find((wrap) => !wrap.hidden);
        if (first) selectObject(first.dataset.object);
      } else if (!inspector.hidden) {
        placeInspector();
      }
    }

    plates.forEach((plate) => {
      plate.addEventListener("click", () => selectObject(plate.closest(".plate-wrap").dataset.object));
    });
    roomButtons.forEach((button) => {
      button.addEventListener("click", () => { state.room = button.dataset.room; saveStore(); syncFilters(); });
    });
    if (search) search.addEventListener("input", syncFilters);
    $("#guide-button").addEventListener("click", toggleGuide);
    $("#inspector-route").addEventListener("click", () => {
      const result = toggleRoute(selected, message);
      if (result !== "full") fillInspector();
      if (result !== "full") message(`${OBJECTS[selected].title} ${result === "added" ? "added to" : "removed from"} the route. ${routeLabel()}.`);
    });
    $("#inspector-save").addEventListener("click", () => {
      const saved = toggleSaved(selected);
      fillInspector();
      message(saved ? `${OBJECTS[selected].title} saved in this browser.` : `${OBJECTS[selected].title} removed from saved objects.`);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !inspector.hidden) {
        event.preventDefault();
        stopGuide(false);
        inspector.hidden = true;
        const plate = plates.find((item) => item.closest(".plate-wrap").dataset.object === selected);
        if (plate) plate.focus({ preventScroll: true });
      }
    });
    const reposition = () => { if (!mobileQuery.matches && inspector.parentElement !== wall) wall.appendChild(inspector); placeInspector(); };
    window.addEventListener("resize", reposition);
    if (mobileQuery.addEventListener) mobileQuery.addEventListener("change", reposition);

    /* index rows */
    Object.keys(OBJECTS).forEach((id) => {
      const object = OBJECTS[id];
      const tr = el("tr");
      tr.dataset.object = id;
      const nameCell = el("td");
      const link = el("a", "obj-link", object.title);
      link.href = DEMO_ROOT + `/object/stone-listener/?object=${id}`;
      nameCell.append(el("span", "obj-no", object.accession), document.createElement("br"), link);
      const roomCell = el("td", "obj-room", `${object.room} · ${object.roomName}`);
      const matCell = el("td", "obj-material", object.material);
      const minCell = el("td", "obj-min", `${object.minutes} min`);
      const saveCell = el("td");
      const save = el("button", "save-button");
      save.type = "button";
      save.dataset.saveIndex = id;
      save.setAttribute("aria-pressed", String(isSaved(id)));
      save.textContent = isSaved(id) ? "Saved ✓" : "Save";
      saveCell.appendChild(save);
      tr.append(nameCell, roomCell, matCell, minCell, saveCell);
      indexBody.appendChild(tr);
    });
    indexBody.addEventListener("click", (event) => {
      const button = event.target.closest("[data-save-index]");
      if (!button) return;
      const id = button.dataset.saveIndex;
      const saved = toggleSaved(id);
      button.setAttribute("aria-pressed", String(saved));
      button.textContent = saved ? "Saved ✓" : "Save";
      if (id === selected) fillInspector();
      message(saved ? `${OBJECTS[id].title} saved in this browser.` : `${OBJECTS[id].title} removed from saved objects.`);
    });

    syncFilters();
    selectObject(selected);
    requestAnimationFrame(placeInspector);
  }

  /* ---------- object ---------- */
  function initObject() {
    const artSlot = $("#object-art");
    if (!artSlot) return;
    const params = new URLSearchParams(window.location.search);
    let id = params.get("object");
    if (!OBJECTS[id]) id = "stone";
    const object = OBJECTS[id];
    if (!state.viewed.includes(id)) { state.viewed.push(id); saveStore(); }

    document.title = `${object.title} · The River Remembers`;
    $("#object-accession").textContent = `${object.accession} · ROOM ${object.room} · ${object.roomName.toUpperCase()}`;
    $("#object-title").textContent = object.title;
    $("#object-meta").textContent = `${object.meta} · ${object.dimensions}`;
    $("#object-note").textContent = object.note;
    artSlot.innerHTML = ART[id];
    $("#object-art-caption-left").textContent = `${object.accession} · ${object.roomName}`;
    $("#object-art-caption-right").textContent = object.material;
    const paragraphs = $$("#object-label p.drop");
    object.label.forEach((text, index) => { if (paragraphs[index]) paragraphs[index].textContent = text; });
    $("#object-quote").textContent = object.quote;
    $("#object-transcript").textContent = `“${object.transcript}”`;
    $("#object-why").textContent = object.why;
    $("#object-listen").textContent = object.listen;

    const spec = [
      ["Accession", object.accession],
      ["Room", `${object.room} · ${object.roomName}`],
      ["Date", object.meta.split(" · ")[0]],
      ["Materials", object.material],
      ["Dimensions", object.dimensions],
      ["Credit", object.credit]
    ];
    const tbody = $("#spec-body");
    tbody.innerHTML = "";
    spec.forEach(([key, value]) => {
      const tr = el("tr");
      tr.append(el("td", "", key), el("td", "", value));
      tbody.appendChild(tr);
    });
    $("#condition-note").textContent = object.condition;

    const timeline = $("#provenance-list");
    timeline.innerHTML = "";
    object.provenance.forEach(([when, title, text]) => {
      const li = el("li");
      li.append(el("span", "when", when), el("span", "dot"));
      const p = el("p");
      p.appendChild(el("strong", "", title));
      p.appendChild(document.createTextNode(text));
      li.appendChild(p);
      timeline.appendChild(li);
    });

    $("#room-name").textContent = `Room ${object.room} · ${object.roomName}`;
    $("#room-line").textContent = ROOMS[object.room].line;
    $("#room-copy").textContent = ROOMS[object.room].copy;
    const neighbours = Object.keys(OBJECTS).filter((other) => other !== id && OBJECTS[other].room === object.room).slice(0, 2);
    const neighbourList = $("#neighbour-list");
    neighbourList.innerHTML = "";
    neighbours.forEach((other) => {
      const a = el("a", "neighbour");
      a.href = DEMO_ROOT + `/object/stone-listener/?object=${other}`;
      const left = el("span", "", OBJECTS[other].title);
      left.appendChild(el("small", "", `${OBJECTS[other].accession} · ${OBJECTS[other].minutes} min`));
      a.append(left, el("span", "", "↗"));
      neighbourList.appendChild(a);
    });

    const related = $("#related-list");
    related.innerHTML = "";
    object.related.forEach((other, index) => {
      const a = el("a", "related-item");
      a.href = DEMO_ROOT + `/object/stone-listener/?object=${other}`;
      a.append(
        el("span", "rel-no", `REL 0${index + 1}`),
        (() => { const t = el("span", "rel-title", OBJECTS[other].title); t.appendChild(el("small", "", `Room ${OBJECTS[other].room} · ${OBJECTS[other].roomName}`)); return t; })(),
        el("span", "rel-why", index === 0 ? "Shares a material vocabulary." : index === 1 ? "Answers the object’s scale." : "Turns the same question toward weather."),
        el("span", "rel-go", "↗")
      );
      related.appendChild(a);
    });

    const ids = Object.keys(OBJECTS);
    const index = ids.indexOf(id);
    const prev = ids[(index - 1 + ids.length) % ids.length];
    const next = ids[(index + 1) % ids.length];
    const prevLink = $("#object-prev");
    prevLink.href = DEMO_ROOT + `/object/stone-listener/?object=${prev}`;
    prevLink.textContent = `← ${OBJECTS[prev].title}`;
    const nextLink = $("#object-next");
    nextLink.href = DEMO_ROOT + `/object/stone-listener/?object=${next}`;
    nextLink.textContent = `${OBJECTS[next].title} →`;

    const routeButton = $("#object-route");
    const saveButton = $("#object-save");
    function syncActions() {
      routeButton.textContent = inRoute(id) ? "Remove from route" : "Add to route";
      routeButton.setAttribute("aria-pressed", String(inRoute(id)));
      saveButton.textContent = isSaved(id) ? "Saved object ✓" : "Save object";
      saveButton.setAttribute("aria-pressed", String(isSaved(id)));
    }
    syncActions();
    routeButton.addEventListener("click", () => {
      const result = toggleRoute(id, (text, alert) => { const node = $("#object-message"); node.textContent = text; node.setAttribute("role", alert ? "alert" : "status"); });
      if (result === "full") return;
      syncActions();
    });
    saveButton.addEventListener("click", () => {
      const saved = toggleSaved(id);
      syncActions();
      $("#object-message").textContent = saved ? `${object.title} saved in this browser.` : `${object.title} removed from saved objects.`;
    });

    /* simulated guide */
    let playing = false, progress = 0, timer = null;
    const block = $("#object-guide");
    const button = $("#object-guide-button");
    const status = $("#object-guide-status");
    const fill = $("#object-guide-fill");
    function reset(resetProgress) {
      if (timer) window.clearInterval(timer);
      timer = null; playing = false;
      block.classList.remove("is-playing");
      button.setAttribute("aria-pressed", "false");
      button.innerHTML = 'Play simulated guide <span aria-hidden="true">▶</span>';
      if (resetProgress) { progress = 0; fill.style.width = "0%"; status.textContent = `Guide ready · ${object.minutes} min`; }
    }
    button.addEventListener("click", () => {
      if (playing) { reset(false); status.textContent = `Guide paused · ${Math.round(progress)}% heard`; return; }
      if (progress >= 100) { progress = 0; fill.style.width = "0%"; }
      playing = true; block.classList.add("is-playing");
      button.setAttribute("aria-pressed", "true");
      button.innerHTML = 'Pause simulated guide <span aria-hidden="true">❚❚</span>';
      status.textContent = `Playing simulated guide · ${object.minutes} min`;
      const duration = object.minutes * 1400;
      const step = 100 / (duration / 120);
      timer = window.setInterval(() => {
        progress = Math.min(100, progress + step);
        fill.style.width = `${progress}%`;
        if (progress >= 100) { reset(false); status.textContent = `Guide finished · ${object.minutes} min`; button.innerHTML = 'Replay simulated guide <span aria-hidden="true">↻</span>'; }
      }, 120);
    });
    window.addEventListener("pagehide", () => { if (timer) window.clearInterval(timer); });
  }

  /* ---------- route ---------- */
  function initRoute() {
    const list = $("#route-list");
    if (!list) return;
    const slots = $$(".slot[data-slot]");
    const chapterList = $("#chapter-list");

    function message(text, alert) {
      const node = $("#ticket-status");
      node.textContent = text;
      node.setAttribute("role", alert ? "alert" : "status");
      node.classList.toggle("is-confirmed", !alert && /saved|confirmed/i.test(text));
    }
    function renderRoute() {
      list.innerHTML = "";
      if (!state.route.length) {
        list.appendChild(el("p", "route-empty", "The route is empty. Add a first stop below, or return to the collection and choose an object."));
      } else {
        state.route.forEach((id, index) => {
          const object = OBJECTS[id];
          const row = el("div", "route-stop");
          const title = el("div", "stop-title", object.title);
          title.appendChild(el("small", "", `Room ${object.room} ${object.roomName} · ${object.minutes} min · ${object.accession}`));
          const tools = el("div", "stop-tools");
          const up = el("button", "icon-button", "↑"); up.type = "button"; up.dataset.move = `up`; up.dataset.index = String(index);
          up.setAttribute("aria-label", `Move ${object.title} earlier`); up.disabled = index === 0;
          const down = el("button", "icon-button", "↓"); down.type = "button"; down.dataset.move = `down`; down.dataset.index = String(index);
          down.setAttribute("aria-label", `Move ${object.title} later`); down.disabled = index === state.route.length - 1;
          const remove = el("button", "icon-button", "×"); remove.type = "button"; remove.dataset.move = `remove`; remove.dataset.index = String(index);
          remove.setAttribute("aria-label", `Remove ${object.title} from route`);
          tools.append(up, down, remove);
          row.append(el("span", "stop-no", String(index + 1).padStart(2, "0")), title, tools);
          list.appendChild(row);
        });
      }
      const suggestions = $("#suggest-row");
      suggestions.innerHTML = "";
      const available = Object.keys(OBJECTS).filter((id) => !state.route.includes(id));
      if (available.length && state.route.length < MAX_ROUTE) {
        available.slice(0, 4).forEach((id) => {
          const button = el("button", "suggest", `+ ${OBJECTS[id].title}`);
          button.type = "button"; button.dataset.add = id;
          suggestions.appendChild(button);
        });
      }
      const total = totalMinutes();
      $("#route-total").textContent = `${total} min`;
      $("#route-count").textContent = `${state.route.length} / ${MAX_ROUTE}`;
      $("#route-rooms").textContent = roomLabel();
      $("#route-summary").textContent = state.route.length
        ? `${state.route.length} stops across ${roomList().length} room${roomList().length === 1 ? "" : "s"}. Allow ${total + 8} minutes including room changes.`
        : "No stops selected. A short route can be two objects and twenty minutes.";

      if (chapterList) {
        chapterList.innerHTML = "";
        if (!state.route.length) {
          chapterList.appendChild(el("p", "route-empty", "Chapters appear as soon as the route has a first stop."));
        } else {
          state.route.forEach((id, index) => {
            const object = OBJECTS[id];
            const chapter = el("div", "chapter");
            chapter.appendChild(el("span", "ch-no", String(index + 1).padStart(2, "0")));
            const copy = el("div");
            const h3 = el("h3", "", object.title);
            h3.appendChild(el("small", "", `Room ${object.room} · ${object.roomName} · ${object.accession}`));
            copy.append(h3);
            if (index === 0) copy.appendChild(el("p", "", `Start here. ${object.why} ${object.listen}`));
            else copy.appendChild(el("p", "", `${transitionText(state.route[index - 1], id)} ${object.why}`));
            chapter.appendChild(copy);
            const meta = el("div", "ch-meta");
            meta.appendChild(el("strong", "", `${object.minutes} min`));
            meta.appendChild(el("span", "", index === 0 ? `Enter at ${state.slot}` : `After ${totalMinutes(state.route.slice(0, index))} min`));
            chapter.appendChild(meta);
            chapterList.appendChild(chapter);
          });
        }
      }
      renderTicket();
    }
    function renderTicket() {
      $("#ticket-count").textContent = `${String(state.route.length).padStart(2, "0")} / ${String(MAX_ROUTE).padStart(2, "0")}`;
      $("#ticket-duration").textContent = `${totalMinutes()} min`;
      $("#ticket-slot").textContent = state.slot;
      $("#ticket-date").textContent = TODAY;
      $("#ticket-rooms").textContent = roomLabel();
      const mini = $("#ticket-stops");
      mini.innerHTML = "";
      if (!state.route.length) {
        mini.appendChild(el("li", "", "No stops yet."));
      } else {
        state.route.forEach((id, index) => {
          const li = el("li");
          li.append(el("span", "", String(index + 1).padStart(2, "0")), el("span", "", OBJECTS[id].title));
          mini.appendChild(li);
        });
      }
      const ref = $("#ticket-ref");
      if (state.confirmed && state.confirmed.ref) {
        ref.hidden = false;
        ref.textContent = `Plan ${state.confirmed.ref} · saved ${new Date(state.confirmed.at).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}`;
        $("#confirm-ticket").textContent = "Reconfirm plan";
      } else {
        ref.hidden = true;
        ref.textContent = "";
        $("#confirm-ticket").textContent = "Confirm this plan";
      }
      const confirmed = Boolean(state.confirmed);
      $("#ticket-status").classList.toggle("is-confirmed", confirmed);
      if (confirmed) $("#ticket-status").textContent = "This plan is saved in this browser only. No museum booking was created.";
    }
    function syncSlots() {
      slots.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.slot === state.slot)));
    }
    slots.forEach((button) => {
      button.addEventListener("click", () => {
        state.slot = button.dataset.slot;
        state.confirmed = null;
        saveStore(); syncSlots(); renderRoute();
        message(`Entry time ${state.slot} selected. Confirm the plan to keep it in this browser.`);
      });
    });
    list.addEventListener("click", (event) => {
      const button = event.target.closest("[data-move]");
      if (!button) return;
      const index = Number(button.dataset.index);
      const action = button.dataset.move;
      if (action === "remove") state.route.splice(index, 1);
      if (action === "up" && index > 0) [state.route[index - 1], state.route[index]] = [state.route[index], state.route[index - 1]];
      if (action === "down" && index < state.route.length - 1) [state.route[index + 1], state.route[index]] = [state.route[index], state.route[index + 1]];
      state.confirmed = null;
      saveStore(); updateCounts(); renderRoute();
      message("Route updated. Saved in this browser only.");
    });
    $("#suggest-row").addEventListener("click", (event) => {
      const button = event.target.closest("[data-add]");
      if (!button) return;
      toggleRoute(button.dataset.add, message);
      renderRoute();
    });
    $("#confirm-ticket").addEventListener("click", () => {
      if (!state.route.length) {
        message("Add at least one stop before confirming the plan.", true);
        $("#suggest-row").scrollIntoView({ behavior: "smooth", block: "center" });
        return;
      }
      const ref = `RR-${state.slot.replace(":", "")}-${state.route.length}${state.route.map((id) => OBJECTS[id].accession.slice(-2)).join("")}`;
      state.confirmed = { ref, at: Date.now(), slot: state.slot, stops: [...state.route] };
      saveStore(); renderRoute();
    });
    $("#clear-route").addEventListener("click", () => {
      state.route = [];
      state.confirmed = null;
      saveStore(); updateCounts(); renderRoute();
      message("Route cleared. Nothing is booked or sent.", false);
      $("#clear-route").focus();
    });
    syncSlots();
    renderRoute();
  }

  const page = document.body.dataset.page;
  if (page === "home") initHome();
  if (page === "collection") initCollection();
  if (page === "object") initObject();
  if (page === "route") initRoute();
})();
