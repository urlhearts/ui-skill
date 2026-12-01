# Northline Cold Chain Desk — Design System

> A dense, precise cold-chain investigation desk where one reefer container, its route ribbon, temperature trail, and evidence tags share a single operational stage. Demo data only.

## Direction

- **Direction**: Product Pedestal × Control Room
- **Thesis**: Use the “asymmetric pedestal with spec fragments orbiting the object” silhouette to carry Control Desk, with the primary content set as the operable main object, then unify type, material, and state feedback through Control Room.
- **Tradeoff**: Limit decorative treatments so the structural pattern serves the visitor's task.
- **Fit**: 1.0

## Pattern Composition

- **Anchor pattern**: control-desk
- **Support patterns**: venue-map, triage-queue
- **Design principles**: progressive-disclosure, state-visibility, status-not-by-color
- **Style capsule**: control-room
- **Negative pattern**: no pattern reproduction

### Template Fingerprint Composition

- **Fingerprints**: tf-251, tf-012, tf-014
- **Composition family**: product-pedestal
- **Composition signature**: product-pedestal / asymmetric reefer plinth / route tape and temperature trail / evidence fragments crossing the stage
- **Silhouette**: a large cutaway reefer sits on an off-axis steel plinth while a route ribbon slices beneath it, a temperature trail crosses its face, and evidence tags escape the frame
- **Anchor object**: the selected reefer container with its temperature trail and route stops
- **Spatial system**: one continuous investigation stage; the manifest rack is a narrow load rail, not a navigation sidebar, and the route and temperature share the same stop positions
- **Overlap strategy**: the temperature plot crosses the reefer face; the dossier sheet overlaps the right side of the plot; evidence tags break past the plinth boundary
- **Depth strategy**: hard flat planes, one deeply cut container body, one floating callout, and almost no ambient shadow
- **Shape grammar**: steel ribs, 0–2px rules, cut-corner evidence tags, perforated rulers, and rectangular route stops with one clipped delay stamp
- **Material transitions**: brushed steel to freezer frost to safety orange to translucent diagnostic glass
- **Visual motifs**: reefer ribs, route tape, temperature trail, manifest strip, evidence tag, shift stamp
- **Motion composition**: selected route pins may settle once; chart and status updates are direct text changes. Reduced motion removes all transitions and pulse effects

**Structural breaks (must be implemented in DOM and layout)**

- The temperature trail overlays the reefer container instead of living in a separate chart card.
- The evidence dossier extends over the stage frame and covers part of the plot.
- Route tape cuts beneath the plinth and continues past the right edge.

- **Anti-rectangular constraint**: No KPI card row, no card-with-chart-and-table dashboard, no rectangular sidebar; box shadows and recolouring do not create this composition.
- **No fake non-rectangularity**: Uniform radii, uniform shadows, recoloring, or added gradients do not count as a non-rectangular composition. DOM, contour, overflow, and overlap relationships must change.
- **Originality boundary**: Visual fingerprints provide abstract spatial composition only. Do not inherit the source template's copy, brand, palette tokens, assets, component tree, or code.

## Information Architecture

- **Cold corridor overview** — Give a shift lead one operational view of active loads, the highest-risk reefer, and the evidence that needs attention next.; objects: active load, exception queue, priority reefer, shift note; actions: scan exceptions, open dossier, read shift notes
- **Load manifest** — Compare all six reefers by lane, product, reading, delay, tolerance band, and local inspection note without reducing them to identical cards.; objects: container, lane, product, temperature tolerance, local check; actions: search, filter by state, compare routes, open dossier
- **Reefer dossier** — Investigate one load stop by stop, aligning the route, temperature trace, evidence confidence, handling decision, and a local inspection note.; objects: route stop, temperature trace, evidence event, handling decision, inspection note; actions: select stop, read evidence, log local check, switch load
- **Reading method** — Explain how the desk separates measured observation, inferred cause, and decided action, and where the demo's authority ends.; objects: evidence layer, escalation level, demo limit, question; actions: read ladder, check limits, return to dossier
- **Cross-page load and check state** — Keep the selected load, chosen stop, and local checks consistent across overview, manifest, dossier, and method links.; objects: selected load, selected stop, local check, deep link; actions: restore state, deep-link a load, clear a check

## Site Map

| Page | Route | Role | Sections | Links |
|---|---|---|---:|---|
| Cold corridor overview · Find the break in the cold | `/` | The shift lead's opening view: the active exception queue, one reefer presented as an evidence exhibit, the shift reading, and a direct path into the dossier. | 5 | Load manifest · The whole cold corridor, Reefer dossier · NL-2841 stop by stop, Reading method · Measured is not inferred |
| Load manifest · The whole cold corridor | `/loads/` | A dense manifest and corridor board for comparing six reefers, reading product tolerance, and reviewing local checks before opening a dossier. | 6 | Cold corridor overview · Find the break in the cold, Reefer dossier · NL-2841 stop by stop, Reading method · Measured is not inferred |
| Reefer dossier · NL-2841 stop by stop | `/loads/nl-2841/` | The investigation workspace for one reefer: selectable route stops, a temperature trace, an evidence sheet, handling decisions, local check history, and load switching. | 6 | Cold corridor overview · Find the break in the cold, Load manifest · The whole cold corridor, Reading method · Measured is not inferred |
| Reading method · Measured is not inferred | `/method/` | The explanatory page for the desk's evidence model: three evidence layers, a short escalation ladder, explicit demo limits, and operator questions. | 6 | Cold corridor overview · Find the break in the cold, Load manifest · The whole cold corridor, Reefer dossier · NL-2841 stop by stop |

**Shared shell**

- Shared operations masthead with Northline brand, four primary routes, demo badge, shift label, and UTC window on every page.
- Shared dark footer with the same four routes, fictional-data disclosure, shift, date, and no-dispatch statement.
- Shared cold-steel visual tokens: night field, brushed steel panels, freezer frost text, ice route marks, safety-orange evidence, condensed display type, and mono readings.

**Cross-page states**

- The selected reefer is read from the ?load= query string first, then northline.desk.v1 in localStorage; direct links and refresh restore the same dossier.
- The chosen route stop is stored per load in localStorage, so the temperature readout, evidence note, and handling context return after reload.
- Local inspection notes are stored under northline.desk.v1 and appear in the manifest checks section, the dossier history, and the overview priority queue.
- Every route remains directly addressable; no catalog, detail, explanation, or task is hidden behind a modal or accordion.

### Page Contracts

### P1 — Cold corridor overview · Find the break in the cold (`/`)

- **Navigation label**: Overview
- **Page role**: The shift lead's opening view: the active exception queue, one reefer presented as an evidence exhibit, the shift reading, and a direct path into the dossier.
- **Purpose**: Orient the operator in the cold corridor within one screen and make the next investigation obvious without turning the page into a KPI dashboard.
- **Required sections**:
  - `corridor-hero` **Priority load opening** (primary) — Introduce the desk with the highest-risk reefer, its peak reading, setpoint, delay, and route window already visible. Content: priority reefer / peak reading / setpoint / delay / route summary. Actions: open dossier / survey loads / read evidence.
  - `exception-queue` **Exception queue** (primary) — Order active loads by exception age and keep stable loads visible so the whole corridor stays in view. Content: container / lane / product / reading / delay / state. Actions: open load / compare exceptions.
  - `investigation-exhibit` **Reefer investigation exhibit** (primary) — Show the selected container as a cutaway exhibit with the temperature trail crossing its body, route stops beneath it, and an evidence tag outside the frame. Content: reefer cutaway / temperature trail / route stop / evidence tag. Actions: inspect exhibit / read evidence / open method.
  - `shift-reading` **Shift reading** (support) — Record what this shift has learned in short operational notes tied to loads, stops, times, and actions rather than a wall of metrics. Content: shift note / timeline event / stable load / recovery observation. Actions: read timeline / compare loads.
  - `corridor-cta` **Enter the dossier** (support) — Move the visitor from overview into the priority load with an honest statement of what the demo does and does not do. Content: next action / local-only note. Actions: enter dossier.
- **Links to**: Load manifest · The whole cold corridor, Reefer dossier · NL-2841 stop by stop, Reading method · Measured is not inferred

### P2 — Load manifest · The whole cold corridor (`/loads/`)

- **Navigation label**: Loads
- **Page role**: A dense manifest and corridor board for comparing six reefers, reading product tolerance, and reviewing local checks before opening a dossier.
- **Purpose**: Let an operator search, filter, and compare the full corridor while preserving lane, product, reading, delay, and tolerance context in one reading order.
- **Required sections**:
  - `manifest-intro` **Manifest introduction** (primary) — State the desk rule that a load is not its status chip and preview the corridor counts. Content: desk rule / corridor count / priority shortcut. Actions: open priority dossier / read thresholds.
  - `manifest-list` **Searchable load manifest** (primary) — Provide six manifest strips with container, lane, product, unit note, temperature, setpoint, delay, state, and a link into the dossier. Content: container / lane / product / unit / temperature / delay / state. Actions: search / filter / open dossier.
  - `corridor-board` **Corridor route board** (primary) — Place all six routes on one horizontal field with four stops each and an orange peak node so exceptions can be compared spatially. Content: route / stop / peak node / state. Actions: compare routes / locate peak.
  - `tolerance-ledger` **Tolerance band ledger** (primary) — Explain that the same degree means different things by product, with target band, peak, time outside band, and reading status. Content: product band / peak reading / time outside / reading status. Actions: compare tolerance / read exception.
  - `local-checks` **Local inspection checks** (support) — List every inspection note saved in this browser, with load and reference, so local work is visible from the manifest. Content: inspection note / load reference / saved time. Actions: review checks.
  - `manifest-cta` **Open the evidence** (support) — Send the visitor into the dossier with a reminder that route, reading, and local check stay together. Content: next action / local-only note. Actions: open NL-2841.
- **Links to**: Cold corridor overview · Find the break in the cold, Reefer dossier · NL-2841 stop by stop, Reading method · Measured is not inferred

### P3 — Reefer dossier · NL-2841 stop by stop (`/loads/nl-2841/`)

- **Navigation label**: Dossier
- **Page role**: The investigation workspace for one reefer: selectable route stops, a temperature trace, an evidence sheet, handling decisions, local check history, and load switching.
- **Purpose**: Support a real investigation from route stop to evidence to decision to local note, with the selected load and stop surviving refresh and deep links.
- **Required sections**:
  - `dossier-hero` **Selected load header** (primary) — Name the load, lane, product, route window, state, delay, peak reading, setpoint, unit, and required action. Content: container / lane / product / peak / setpoint / unit / delay. Actions: read evidence / return to manifest.
  - `investigation-stage` **Stop-by-stop investigation stage** (primary) — Align selectable route stops, the cutaway reefer, the temperature trace, the current stop readout, and the evidence sheet in one continuous stage. Content: route stop / temperature trace / measured reading / evidence event / confidence. Actions: select stop / read evidence / log local check.
  - `handling-decision` **Handling decision** (primary) — Separate required checks, recovery review, conditional release, and local-only behaviour into explicit next actions. Content: decision / condition / state / demo boundary. Actions: review decision.
  - `check-history` **Check history** (support) — Show every local inspection note for this load with reference, time, note, and a clear action. Content: inspection note / reference / time. Actions: review check / clear check.
  - `other-loads` **Other loads in the corridor** (support) — Switch to a nearby reefer without losing the shape of the investigation or the stored session state. Content: other load / lane / reading / state. Actions: switch load.
  - `dossier-cta` **Read the method** (support) — Close the dossier by pointing to how measured facts and inferred causes are kept apart. Content: method link / decision reminder. Actions: read method.
- **Links to**: Cold corridor overview · Find the break in the cold, Load manifest · The whole cold corridor, Reading method · Measured is not inferred

### P4 — Reading method · Measured is not inferred (`/method/`)

- **Navigation label**: Method
- **Page role**: The explanatory page for the desk's evidence model: three evidence layers, a short escalation ladder, explicit demo limits, and operator questions.
- **Purpose**: Teach the reading method so the status language on the overview, manifest, and dossier can be interpreted honestly.
- **Required sections**:
  - `method-hero` **Evidence-first opening** (primary) — State the difference between measured, inferred, and decided before showing any load-specific conclusion. Content: evidence rule / layer count / demo disclaimer. Actions: see it on a load / compare manifest.
  - `three-layers` **Three evidence layers** (primary) — Define observation, hypothesis, and next action with concrete cold-chain examples. Content: observation / hypothesis / decision. Actions: read layer.
  - `escalation-ladder` **Escalation ladder** (primary) — Explain four escalation levels from inside band through brief recovery, peak above band, and no recovery. Content: level / condition / state / action. Actions: read level / compare load.
  - `demo-limits` **What the demo cannot know** (support) — Name the absence of live telemetry, dispatch, cargo diagnosis, weather feeds, and account sync. Content: demo limit / authority boundary. Actions: open demo dossier.
  - `operator-questions` **Operator questions** (support) — Answer why the trace sits on the reefer, why colour is not enough, how load switching works, and what session-only means. Content: question / answer. Actions: read answer.
  - `method-cta` **Return to the load** (support) — Close by returning the reader to the dossier where the method can be applied. Content: next action. Actions: enter dossier.
- **Links to**: Cold corridor overview · Find the break in the cold, Load manifest · The whole cold corridor, Reefer dossier · NL-2841 stop by stop

### Content Inventory

| Entity | Type | Minimum examples | Required fields |
|---|---|---:|---|
| `loads` | reefer load | 6 | container / lane / product / pallets / setpoint / reading / status / delay / unit |
| `route-stops` | route stop | 24 | time / place / area / temperature / state / tag / note |
| `events` | temperature or delay event | 6 | title / time / stop / rise / confidence / cause |
| `tolerance-bands` | product tolerance band | 6 | product / target band / peak / time outside / reading |
| `checks` | local inspection note | 4 | load / reference / stop / note / created time |
| `faqs` | operator question | 5 | question / answer / related route |

## Visual System

### Palette

| Role | Value |
|---|---|
| night | `#10171B — page field and deep equipment shadow` |
| steel | `#27343A — hard panels and route rails` |
| frost | `#D8ECE8 — cold text, plotted readings, and freezer glass` |
| ice | `#78BFC0 — route and stable signal` |
| safety | `#FF6A2B — excursion, delay evidence, and focus` |
| paper | `#EDF3F0 — dossier sheet and bright readable labels` |

### Typography

| Role | Specification |
|---|---|
| display | DIN Condensed / Arial Narrow fallback, 44–86px, dense industrial display |
| body | IBM Plex Sans / system sans, 14–17px, compact but readable |
| meta | IBM Plex Mono / SFMono-Regular, 9–12px, tabular readings and codes |

- **Concept**: A refrigerated container opened like an evidence exhibit: the route is a strip of tape, the temperature history is a live trace across the steel body, and incident tags orbit the load instead of becoming another dashboard card.
- **Shape language**: Hard steel edges, cut-corner tags, perforated rulers, slotted route stops, and one clipped orange delay stamp.
- **Imagery strategy**: No stock imagery or maps. Original CSS and SVG only: a reefer cutaway, route geometry, frost gradients, and instrument marks.
- **Motion strategy**: Only direct state replacement and one small pin settle; no looping pulse or fake live ticker.

## Layout

- **Opening**: The overview opens on an active load: a narrow exception queue, a large cutaway reefer on an off-axis steel plinth, and a temperature trail that already crosses the object; the manifest and dossier become real routes rather than sections of one page.
- **Primary reading axis**: A left-to-right causal axis moves from origin through cold hub, door event, and destination; the temperature trail sits directly above that same route.
- **Navigation**: A compact operations masthead and a filterable manifest rack replace conventional dashboard tabs and a sidebar menu.
- **Rhythm**: Dense load rack, wide continuous investigation stage, then a compact evidence dossier that overlaps the stage edge.
- **Counterpoint**: Safety-orange evidence tags and the delay stamp break the cool steel field; the dossier sheet cuts over the temperature plot.
- **Mobile transformation**: The manifest rack becomes a horizontal load filmstrip; the route turns vertical, the temperature trail aligns to the same stops, and evidence expands beneath each stop.

## Components and States

- **Manifest load rack**: Search and at-risk filtering update the list; each item is a compact manifest strip rather than a metric card.; states: default / hover / focus / selected / filtered / empty
- **Route and event stops**: Selecting a stop aligns the temperature trace and updates the evidence dossier with that point in the journey.; states: default / hover / focus / selected / warning / disabled
- **Temperature trail**: Shows readings against the setpoint and exposes a text summary for screen readers; selection reveals the corresponding cause evidence.; states: stable / watch / excursion / selected / reduced
- **Evidence dossier**: Combines measured events, delay evidence, and a required dispatch note; actions remain local and are labelled as demo-only.; states: default / expanded / error / loading / success

## Interaction and Motion

- **filter-loads**: Search the manifest or choose At risk → The rack narrows to matching loads or shows a clear empty state; selection remains inside the filtered set.. Keyboard: Type in the search field, Tab to the filter button, and activate with Enter or Space.. Reduced motion: Rows appear immediately with no slide or stagger..
- **select-load**: Choose a manifest strip → The reefer, route, temperature trail, and evidence dossier all update to the selected load.. Keyboard: Tab to the load button and press Enter or Space; aria-current marks the active load.. Reduced motion: No pin drop or stage transition; content and selected attributes change at once..
- **inspect-event**: Choose a route event stop → The plot highlights that point and the dossier explains the measured event and delay evidence.. Keyboard: Use Tab to reach route buttons and Enter or Space to select.. Reduced motion: The matching evidence appears without chart animation..
- **log-check**: Submit the dispatch note → An empty note shows an inline error; a non-empty note shows a local-only logged state after brief loading.. Keyboard: Enter submits; focus moves to error summary or success heading; Escape collapses the dossier.. Reduced motion: Loading is announced as text; no spinner rotation is shown..

## Responsive Behavior

- **Breakpoints**: wide: 1280px and up: manifest rail plus wide reefer investigation stage; mid: 820–1279px: manifest rack above a compressed stage with dossier sheet overlapping; narrow: below 820px: horizontal load filmstrip, vertical route, stacked event evidence
- **Priorities**: selected load and excursion state first; route stop and temperature evidence next; manifest search and local action after; full textual detail remains available without hover
- **Navigation strategy**: The masthead condenses to brand, shift marker, and demo status; in-page jumps are removed in favour of the visible load filmstrip.

## Accessibility

- **Contrast**: Body text meets 4.5:1 and large readouts meet 3:1; status is always paired with a word and icon shape.
- **Keyboard**: Native search, buttons, and textarea controls preserve logical order; route stops are reachable without pointer hover.
- **Focus**: A 3px safety-orange focus ring and 2px light inset remain visible against steel and frost.
- **Semantics**: The reefer stage has a labelled figure, the route is a list of buttons, and the temperature summary is available as text.
- **Motion**: Reduced motion removes pin drops, transitions, and all ambient pulse or blinking.
- **Touch targets**: Manifest and route controls are at least 44×44px and remain separated at small widths.

## Content and Assets

- **Voice**: Operational, exact, and calm. Separate measured facts from inferred causes and demonstration status.
- **Demo-data note**: All loads, routes, temperatures, and events are demonstration data. Logging or escalating changes the browser session only and does not dispatch a real operational message.
- **Asset constraints**: Original inline SVG and CSS geometry only; no template assets, stock photography, or external fonts.

## Acceptance Snapshot

- AC-BUILD [build] The site is served from site/index.html with no build dependency.
- AC-RUNTIME [build] Every route loads without console errors, page errors, or failed requests.
- AC-KEYBOARD [keyboard] All visible interactive controls are reachable by Tab with visible focus.
- AC-RESPONSIVE [responsive] Neither desktop nor mobile viewport has horizontal overflow on any route.
- AC-MOTION [motion] Reduced-motion users receive complete content without ongoing animation.
- AC-NAMES [accessibility] Every visible interactive control has an accessible name.
- AC-LANGUAGE [accessibility] The output is English-dominant and uses lang="en" on every route.
- AC-INTERACTION [interaction] An operator can search the manifest, filter to excursions, open a dossier, switch loads, choose a route stop, log a valid local check, reload and recover it, and clear it.
- AC-PAGES [content] Every one of the four routes contains at least three substantive sections with real cold-chain content, and each page has a distinct role rather than repeating the overview.
- AC-COVERAGE [navigation] All four declared routes load successfully and expose a main landmark.
- AC-NAV [navigation] Every route shares the same complete primary navigation to all four routes.
- AC-LINKS [navigation] Every internal link and load deep link resolves without a broken route.
- AC-VISUAL [visual] The cutaway reefer, route tape, temperature trail, evidence sheet, and corridor board keep a non-rectangular operational identity in both viewports.
- AC-NOBOX [visual] No route reduces the primary task to an equal-card grid, KPI row, ordinary dashboard table, or rectangle sidebar plus form.
