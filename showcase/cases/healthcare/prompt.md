# Build Prompt: Aster Lane Clinic

## Brief

Implement the following product as a runnable front-end experience:

- **Project**: Aster Lane Clinic
- **Summary**: A four-route community-clinic site: a living noticeboard overview, a care-team directory, a practical visit-planning guide, and a booking desk whose chosen team, clinician, and demo time persist across pages. Demo only, no backend.
- **User request**: 做一个社区诊所的在线预约网站，让附近居民选择科室和医生、看到可约时段并确认预约，界面安静清楚。
- **Interface language**: en
- **Primary job**: 选择科室和医生、查看时段并确认预约
- **Audience**: 附近居民

Implement only the complete experience implied by the request. Clearly label demo data as demo data; when no real backend exists, keep submissions in the local session only and never fake a server success.

## Confidence and Direction

- **Confidence**: level `high`, score `1.0`; dimensions: subject: explicit; product_form: explicit; audience: explicit; primary_job: explicit; core_objects: explicit; state_model: assumed; constraints: explicit.
- **Reversible assumptions**: 预约仅做本地演示确认，不接入真实排班系统
- **Selected direction**: Poster Stack × Pastel Soft Tech
- **Design thesis**: Use the “three overlapping poster planes at different angles” silhouette to carry Booking Calendar, with the primary content set as the operable main object, then unify type, material, and state feedback through Pastel Soft Tech.
- **Tradeoff**: Limit decorative treatments so the structural pattern serves the visitor's task.
- **Negative-pattern risk**: None recorded.

If implementation reveals a conflict between assumptions and content, preserve the information architecture and accessibility, fix the local composition first, and do not replace it with a generic marketing template.

## Information Architecture

### Clinic overview

- Purpose: Orient a neighbour quickly: what the clinic is like, which care team fits, and what is happening this week.
- Content objects: care team, service, clinician, weekly notice
- Available actions: scan services, meet clinicians, open booking
- Priority: primary

### Care directory

- Purpose: Explain each service and clinician in depth so the visitor can choose with confidence rather than guess.
- Content objects: service detail, clinician profile, availability, care handover principle
- Available actions: compare services, request clinician, carry choice to booking
- Priority: primary

### Visit planning

- Purpose: Reduce arrival anxiety with concrete guidance on timing, documents, access, transport, interpreters, and support.
- Content objects: arrival step, checklist item, transport route, access note, faq
- Available actions: read steps, check what to bring, plan access
- Priority: support

### Booking desk

- Purpose: Turn a care choice into a complete local demo appointment with visible selection, validation, and a persistent slip.
- Content objects: appointment slot, patient detail, confirmation code, next-step note
- Available actions: choose slot, enter details, confirm locally, edit slip
- Priority: primary

### Cross-page appointment state

- Purpose: Keep the chosen care team, clinician, day, time, and slip consistent as the visitor moves between overview, directory, planning, and booking.
- Content objects: selected service, selected clinician, selected time, saved slip
- Available actions: restore selection, review on overview, deep-link into booking
- Priority: support

## Layout and Composition

### Spatial Composition

- **Fingerprints**: tf-092, tf-006, tf-013
- **Composition family**: poster-stack
- **Composition signature**: poster-stack / care-schedule wall / three clipped posters at different angles / live time ribbon and confirmation slip
- **Silhouette**: three clipped poster planes fan across a pale clinic wall while a live appointment ribbon cuts through the composition and the confirmation slip hangs past the lower edge
- **Anchor object**: the live week-of-care ribbon and the confirmation slip
- **Spatial system**: one continuous angled poster wall; department, clinician, date, and time share a single reading path rather than isolated panels
- **Overlap strategy**: the clinician poster overlaps the department poster; the selected-time slip overlaps the schedule ribbon and extends beyond the poster edge
- **Depth strategy**: shallow paper layers, a cut-through live window, one lifted slip, and no uniform card shadow
- **Shape grammar**: clipped paper corners, rounded pills, hand-drawn connector arcs, folded tabs, and a stamp-like confirmation badge
- **Material transitions**: warm paper to pale enamel to apricot ink to one translucent reception-glass strip
- **Visual motifs**: clinic-hours poster, week ribbon, time pills, care path, paper tab, confirmation stamp
- **Motion composition**: a brief settle of poster layers after selection; slot selection lifts the slip 4px; reduced motion removes transforms and transitions

### Structural Breaks

- The live time ribbon runs across two poster planes instead of sitting inside one panel.
- The confirmation slip extends beyond the right and bottom poster edges.
- One clinician note tag overlaps the week ribbon and remains readable.

### Layout Rules

- **Opening**: The page opens directly on the care wall: a large editorial statement sits beside three overlapping poster planes, with live time pills already visible above the fold.
- **Primary reading axis**: A horizontal week ribbon runs through the middle of the angled posters, from department to clinician to date to time, then folds into the confirmation slip.
- **Navigation**: A shared four-route masthead and footer sit on every page. The overview uses poster shortcuts, the care page uses a service ledger, the visit page uses an arrival timeline, and the booking page uses a live week ribbon; navigation never collapses the site into one scroll.
- **Rhythm**: Large editorial statement, dense time ribbon, then one quiet guidance strip; no repeated equal cards.
- **Counterpoint**: The apricot confirmation slip overlaps the pale schedule poster and breaks its lower-right edge.
- **Regions**:
- `region`: identity, section jumps, demo status; priority —.
- `region`: calm promise and immediate task orientation; priority —.
- `region`: department, clinician, date, and live time selection; priority —.
- `region`: review, validation, local confirmation; priority —.
- `region`: arrival and access guidance; priority —.

The visual fingerprint must enter the DOM structure and geometry, not just the color scheme:

1. Implement the silhouette and anchor object first, then place the title, filters, and actions; do not build a generic grid and decorate it afterward.
2. Let at least one real content object span columns, break its container, clip, or overlap; that behavior must carry information or interaction, not serve as background decoration.
3. The primary task must not be carried entirely by an equal-width card grid or a conventional table; list and catalog structures must use a reading pattern consistent with the composition signature (tracks, folded sheets, specimen racks, routes, floating islands, and so on).
4. Uniform radii, uniform shadows, recoloring, or gradients do not achieve a non-rectangular composition. If the main structure is still a rectangular sidebar + table + card form, the contract is not met.
5. Mobile must recompose the spatial relationships, not simply stack the desktop columns into one rectangular column.

Do not implement the layout as a generic header + hero + three feature cards. Regions must have real content and task relationships.

## Visual Direction

- **Visual concept**: A quiet community noticeboard reimagined as a living schedule: printed clinic posters overlap like notices pinned for neighbors, but the time ribbon is digital and operable.
- **Shape language**: Clipped poster corners, rotated layers, pill-shaped time controls, tab-like clinician notes, and one stamp-like confirmation seal.
- **Imagery strategy**: No stock photography. Original CSS and inline SVG only: abstract clinic-hour marks, a paper path, and a soft reception-glass wash.
- **Motion strategy**: Motion is limited to layer settling and state lifts; there is no ambient looping animation.
- **Color constraints**: porcelain: #F2EFE7 — page field and quiet breathing room; ink: #20352E — primary text and hard rules; sage: #9CB8A4 — schedule plane, selected states, and care navigation; apricot: #E9A178 — urgent accent, focus ring, and confirmation slip; glass: #D9E8E2 — translucent live window and separators
- **Typography constraints**: display: Iowan Old Style / Charter / Georgia, 48–92px, low-contrast serif for a human, non-clinical voice; body: Avenir Next / system sans, 16–18px, generous line-height for clear reading; meta: SFMono-Regular / Menlo, 10–12px, uppercase for hours, codes, and labels

The visual direction must hold through type, material, scale, and one thematic metaphor; do not place every item in the same rounded glass card, and do not use color as the only state signal.

## Content Model

- **Voice**: Warm, plain, and precise. Say what can be booked and what remains a local demo; avoid medical promises and false urgency.
- **Demo-data note**: All clinicians, times, and confirmations are demonstration data. Confirming stores a local record in this browser only and does not contact a clinic.
- **Content objects**:
- `appointment-1` (appointment slot) — clinician: Dr. Mina Okafor; department: Primary care; date: Mon 30 Nov; time: 10:40; duration: 20 min; mode: In person
- `appointment-2` (appointment slot) — clinician: Dr. Ellis Park; department: Pediatrics; date: Tue 01 Dec; time: 15:00; duration: 30 min; mode: In person
- `booking-1` (local confirmation) — code: AL-3071; status: Held in this browser only; patient: Demo visitor; note: No message sent to the clinic

### Content Inventory

These counts are build minimums, not decoration suggestions. Catalog, detail, and task pages must reuse the same content entities instead of inventing unrelated token samples on each page.

| Entity | Type | Minimum examples | Required fields |
|---|---|---:|---|
| `services` | care service | 6 | name / audience / duration / available days / description / clinician |
| `clinicians` | clinician | 6 | name / role / special interest / languages / available days / booking link |
| `slots` | demo appointment slot | 23 | day / time / department / clinician / taken state |
| `notices` | clinic notice | 6 | title / body / timing / action |
| `visit-steps` | visit guidance item | 14 | step or item / detail / access relevance / related route |
| `faqs` | care or visit question | 8 | question / answer / page / related service |

All user-facing copy, data, images, graphics, and illustrations must be original or explicitly licensed. Do not copy any template's source copy, brand, distinctive layout, palette, or assets.

## Stack and Variables

- **Stack**: Static HTML5, CSS, and vanilla JavaScript; no external runtime or assets
- **Suggested files**: site/index.html, site/care/index.html, site/visit/index.html, site/book/index.html, site/styles.css, site/app.js
- **Build/run**: No build step. Serve the site/ directory over HTTP with python3 -m http.server.
- **Replaceable variables**:
- `[CLINIC_NAME]`: Displayed clinic brand; default: Aster Lane Clinic
- `[SCHEDULE_WINDOW]`: Demo scheduling horizon; default: 30 Nov–02 Dec 2026
- `[DEMO_STATUS]`: Honest local-demo disclosure; default: Demo scheduling · saved in this browser only

Manage color, type, spacing, radii, and motion duration with centralized tokens (CSS custom properties or an equivalent mechanism). Use semantic variable names; do not scatter magic numbers.

## Pages and Sections

This is a complete **4-page connected site**, not one landing page with in-page anchors. Build every route in the table; every page needs at least three substantive sections, and each section needs real content objects, a clear purpose, and executable actions. A single long home page, a mobile view, or a state layer does not replace the other routes.

| Page | Route | Role | Sections | Links |
|---|---|---|---:|---|
| Clinic overview · Care with room to breathe | `/` | A living noticeboard that introduces the clinic, previews real demo times, routes visitors to the right care team, and reflects any saved booking. | 5 | Care & team · Five teams under one roof, Plan a visit · The visit starts before the door, Book an appointment · Find a time that fits |
| Care & team · Five teams under one roof | `/care/` | A detailed service and clinician directory that shares the paper-ledger visual language while giving each care team a distinct reason to choose it. | 5 | Clinic overview · Care with room to breathe, Plan a visit · The visit starts before the door, Book an appointment · Find a time that fits |
| Plan a visit · The visit starts before the door | `/visit/` | A calm, practical visit guide arranged as an arrival timeline, checklist board, transport notes, and support strips. | 6 | Clinic overview · Care with room to breathe, Care & team · Five teams under one roof, Book an appointment · Find a time that fits |
| Book an appointment · Find a time that fits | `/book/` | A booking desk built around a live week ribbon, a paper details panel, and a receipt that appears as a physical slip rather than a generic success toast. | 4 | Clinic overview · Care with room to breathe, Care & team · Five teams under one roof, Plan a visit · The visit starts before the door |

### Shared Shell

- Shared masthead with brand, four primary routes, and local-demo badge on every page.
- Shared footer with address, hours, access link, and the same four-route navigation.
- Shared paper-noticeboard visual tokens: warm stock, green ink, sage and apricot accents, serif display, mono metadata.

Every page reuses the same header, primary navigation, footer, and demo-data notice. The current page must have a perceptible selected navigation state, and mobile navigation must reach every page rather than only returning home.

### Page-by-Page Contract

### P1 — Clinic overview · Care with room to breathe (`/`)

- **Navigation label**: Clinic
- **Page role**: A living noticeboard that introduces the clinic, previews real demo times, routes visitors to the right care team, and reflects any saved booking.
- **Purpose**: Let a neighbour understand the clinic and start the right journey within one screen, then continue into richer service, visit, and booking pages.
- **Required sections**:
  - `opening` **Poster-stack opening** (primary) — Introduce the clinic and show a real week ribbon beside three overlapping paper posters. Content: clinic promise / demo time / care team shortcut / saved slip summary. Actions: open booking / meet care teams / follow a demo time.
  - `notices` **This week’s notices** (support) — Surface new-patient, vaccination, and interpreter information that changes what a visitor should do next. Content: new-patient note / vaccination note / interpreter note. Actions: read notice / plan visit.
  - `services` **Service ledger** (primary) — Compare all five care teams in a dense editorial ledger with audience, duration, and a route into detail. Content: service name / audience / duration / description. Actions: compare services / open care detail.
  - `people` **Clinician glimpse** (support) — Put familiar faces and languages beside the services so care feels personal before booking. Content: clinician / role / special interest / availability. Actions: meet clinicians.
  - `rhythm` **Clinic rhythm** (support) — Explain the clinic’s continuity promise and practical opening hours without turning the page into a generic about section. Content: clinic story / opening hours / address. Actions: read story / plan visit.
- **Links to**: Care & team · Five teams under one roof, Plan a visit · The visit starts before the door, Book an appointment · Find a time that fits

### P2 — Care & team · Five teams under one roof (`/care/`)

- **Navigation label**: Care & team
- **Page role**: A detailed service and clinician directory that shares the paper-ledger visual language while giving each care team a distinct reason to choose it.
- **Purpose**: Help visitors compare services, understand handover and continuity, and carry a specific team or clinician into booking.
- **Required sections**:
  - `care-hero` **Care-team finder** (primary) — Map common concerns to the five teams and set expectations for first-visit length. Content: concern / care team / duration. Actions: scan finder / open booking.
  - `services-detail` **Service ledger** (primary) — Describe every service with real eligibility, timing, and availability detail rather than marketing labels. Content: service / description / days / duration / clinician. Actions: compare services / book a service.
  - `clinicians` **Clinician directory** (primary) — Introduce six clinicians with special interests, languages, and a direct booking action. Content: clinician / role / focus / language / availability. Actions: read profile / book with clinician.
  - `handover` **How the team works** (support) — Explain continuity, consent, and handover so the visitor knows what happens between appointments. Content: handover principle / shared record / interpreter promise / follow-up. Actions: read principle.
  - `care-faq` **Choosing care questions** (support) — Answer the practical doubts that stop people from booking the right team. Content: faq / continuity answer / interpreter answer / access answer. Actions: open answer.
- **Links to**: Clinic overview · Care with room to breathe, Plan a visit · The visit starts before the door, Book an appointment · Find a time that fits

### P3 — Plan a visit · The visit starts before the door (`/visit/`)

- **Navigation label**: Plan a visit
- **Page role**: A calm, practical visit guide arranged as an arrival timeline, checklist board, transport notes, and support strips.
- **Purpose**: Give visitors everything they need to arrive on time, bring the right things, and ask for adjustments without friction.
- **Required sections**:
  - `visit-hero` **Visit at a glance** (primary) — Put address, entrance, transport, and arrival time together before the detailed guidance. Content: address / entrance note / bus route / arrival time. Actions: jump to arrival / book visit.
  - `arrival` **Arrival timeline** (primary) — Walk through check-in, waiting, and consultation so the visit has a predictable shape. Content: arrival step / waiting note / consultation note. Actions: read steps.
  - `what-to-bring` **What to bring** (primary) — Offer a forgiving checklist for the patient and for someone attending on their behalf. Content: checklist item / medication note / carer note. Actions: scan checklist.
  - `access` **Access and transport** (primary) — Explain step-free access, buses, cycling, parking, and reception hours with concrete detail. Content: access note / transport route / opening hours. Actions: plan route / check hours.
  - `support` **Extra support** (support) — Make interpreter, vaccination, and quiet-hour options visible without requiring a special request page. Content: interpreter note / vaccination walk-in / quiet hour. Actions: read support option.
  - `visit-faq` **Visit questions** (support) — Resolve lateness, companions, quiet space, and demo-slip questions at the point of need. Content: faq / lateness answer / companion answer / demo answer. Actions: open answer.
- **Links to**: Clinic overview · Care with room to breathe, Care & team · Five teams under one roof, Book an appointment · Find a time that fits

### P4 — Book an appointment · Find a time that fits (`/book/`)

- **Navigation label**: Book
- **Page role**: A booking desk built around a live week ribbon, a paper details panel, and a receipt that appears as a physical slip rather than a generic success toast.
- **Purpose**: Let the visitor choose a team, clinician, and demo time, validate details, and keep a local confirmation slip that remains available across the site.
- **Required sections**:
  - `book-hero` **Choice-so-far slip** (primary) — Reflect department, clinician, and time immediately, including values arriving from links or local storage. Content: care team / clinician / time / demo status. Actions: review selection / open visit guide.
  - `appointment` **Schedule and details** (primary) — Combine day tabs, filtered time slots, clinician choice, patient details, validation, and the confirmation receipt. Content: day / slot / clinician / patient detail / confirmation code. Actions: choose day / filter time / choose slot / submit / edit.
  - `after-booking` **What happens next** (support) — Explain confirmation, reminder, and change behaviour even though the demo ends at the local slip. Content: confirmation step / reminder step / change step. Actions: read next steps.
  - `book-help` **Phone and access help** (support) — Offer a non-form path for interpreter, carer, and uncertainty cases. Content: reception hours / phone note / urgent-care note. Actions: call reception / read visit guide.
- **Links to**: Clinic overview · Care with room to breathe, Care & team · Five teams under one roof, Plan a visit · The visit starts before the door

### Cross-page States

- Care team, clinician, day, and time are stored in localStorage under asterlane.booking.v1 and can arrive through query parameters.
- The home page slip summarises the latest chosen team, time, and confirmation code.
- The care directory deep-links each clinician into the booking desk with department and clinician preselected.
- The booking slip survives reload and can be reopened from the overview, while every route remains directly addressable.

Pages must form a continuous task: index to detail, detail to task, task back to context. Preserve filters, selected objects, form drafts, and local receipts where applicable; direct deep links and refreshes must still render real content. Do not substitute a modal or accordion for a catalog, detail, explanation, or task page that deserves its own route.

Every section must keep semantic markup and a comprehensible heading hierarchy in the DOM. Delete sections that lack real content instead of filling them with decoration.

## Component States

- **Department poster tabs** (`department-poster`): states default, hover, focus, pressed, selected; Filters the clinician list and updates the live schedule without losing the current date when possible.
- **Clinician note tabs** (`clinician-notes`): states default, hover, focus, selected, disabled; Changes who the time ribbon belongs to and exposes plain-language availability notes.
- **Week and time ribbon** (`time-ribbon`): states default, hover, focus, selected, disabled, empty; Days and times form one connected ribbon; selecting a time updates the confirmation slip and enables the main action.
- **Confirmation slip** (`confirmation-slip`): states empty, ready, error, loading, success, editing; Shows the selected appointment, validates name and email locally, then reveals a clear demo confirmation.

## Interactions

- **filter-care**: Choose a department or clinician → The live ribbon updates to matching dates and times; aria-pressed reflects the active choice.. Keyboard: Tab to each button and activate with Enter or Space; arrow keys are not required because controls are ordinary buttons.; reduced motion: Updates immediately with no settling transform when reduced motion is requested..
- **choose-time**: Choose a time pill → The confirmation slip updates with clinician, date, and time, and the confirm button becomes enabled.. Keyboard: Tab to the time and press Enter or Space; focus remains on the selected pill.; reduced motion: No lift or transition; the selected state changes through text, border, and fill..
- **confirm-booking**: Submit the confirmation slip → Missing details produce an inline error summary; valid details show a local-only confirmation code after a short loading state.. Keyboard: Enter submits; on error, focus moves to the error summary; Escape returns from success to edit mode.; reduced motion: Loading uses a text status rather than a spinner animation when reduced motion is on..

## Responsive Behavior

- **Breakpoints**: wide: 1180px and up: three angled posters with overlapping slip; mid: 720–1179px: two poster planes with the slip below-right; narrow: below 720px: vertically unfolded care sequence and horizontally scrollable time ribbon
- **Mobile priorities**: selected time and clinician first; available dates next; department filter and guidance after; confirmation slip always reachable without hunting through a menu
- **Navigation translation**: The masthead keeps only brand, demo status, and a jump to the confirmation slip on narrow screens.
- Keep the interface readable and operable at widths of at least 1440px and 390px. Do not require horizontal scrolling to complete the primary task (content strips may be designed separately, but must have an alternative path).

## Accessibility

- **Contrast**: All text combinations meet 4.5:1 for body size and 3:1 for large text; selected slot is marked by text and border, not colour alone.
- **Keyboard**: Every control is a native button, input, or link; focus order follows care selection, time selection, then confirmation.
- **Focus**: A 3px apricot outline with 3px offset remains visible on paper and enamel surfaces.
- **Semantics**: Landmarks, headings, fieldsets, labels, aria-live status, and an error summary describe the booking flow.
- **Motion**: prefers-reduced-motion removes transforms and spinner animation while retaining immediate status text.
- **Touch targets**: Interactive targets are at least 44×44px, including time pills and tabs.

## Assets

- Original inline SVG and CSS geometry only; no template assets, stock photography, or external fonts.

Do not introduce unauthorized remote images, fonts, or icons. Prefer original CSS/SVG, code-drawn graphics, and clearly licensed self-hosted fonts. Every icon needs an accessible name or a decorative marker.

## Build and Verification

1. Build or start the page: `No build step. Serve the site/ directory over HTTP with python3 -m http.server.`. Record the actual command and output directory; never mark an unexecuted step as passed.
2. Run the browser audit from the project root; replace `--site` if the output is not in `site/`:

```bash
python3 "$SKILL_DIR/scripts/audit_site.py" \
  --site site \
  --spec .ui-skill/design-spec.json \
  --out verification/report.json \
  --screenshots verification/screenshots
```

3. Automated verification passes only when all of the following hold:
   - the audit command exits with code 0;
   - `verification/report.json` has `summary.failed == 0`;
   - `verification/report.json` has `checks.runtime_clean == true`;
   - `checks.page_coverage`, `checks.page_content_depth`, `checks.shared_navigation`, and `checks.no_broken_links` are all true;
   - every route has desktop and mobile screenshots, and the root route's compatibility `desktop.png` and `mobile.png` screenshots exist.
4. Navigate all primary actions from the start of the page by keyboard; check focus visibility, focus order, error recovery, and reduced motion; also verify the applicable default, loading, empty, error, and success states.
5. Inspect the desktop 1440×900 and mobile 390×844 screenshots and record the visual review. `manual` and `visual_review` must not be converted into automatic passes; if the screenshots were not inspected, write “visual review pending”.

## Acceptance Criteria

Composition acceptance must cover at least: the first viewport makes the “three clipped poster planes fan across a pale clinic wall while a live appointment ribbon cuts through the composition and the confirmation slip hangs past the lower edge” silhouette legible; at least one real content object spans columns, breaks its container, clips, or overlaps; the primary task is not carried only by an equal-width card grid or a conventional table; non-rectangular composition is not faked with uniform radii and shadows: No equal-width department cards, no rectangle-sidebar-plus-form, no ordinary table; recoloring rounded cards would not satisfy this composition..

| ID | Category | Criterion | Check | Evidence |
|---|---|---|---|---|
| AC-BUILD | build | The site is served from site/index.html with no build dependency. | build | Static HTML, CSS, and JavaScript load over HTTP. |
| AC-RUNTIME | build | The page loads without console errors, page errors, or failed requests. | runtime_clean | Browser audit checks runtime_clean. |
| AC-KEYBOARD | keyboard | All visible interactive controls are reachable by Tab with visible focus. | keyboard_focus | Browser keyboard audit. |
| AC-RESPONSIVE | responsive | Neither desktop nor mobile viewport has horizontal overflow. | no_horizontal_overflow | Browser viewport audit. |
| AC-MOTION | motion | Reduced-motion users receive complete content without ongoing animation. | reduced_motion | Browser reduced-motion audit. |
| AC-NAMES | accessibility | Every visible interactive control has an accessible name. | interactive_names | Browser accessibility-name audit. |
| AC-LANGUAGE | accessibility | The output is English-dominant and uses lang="en". | language_lock | Browser language-ratio audit. |
| AC-INTERACTION | interaction | A visitor can choose a care team, clinician, day, and time, submit valid details, receive a local receipt, and see the choice reflected on the overview after navigation. | manual | Interaction record plus desktop and mobile screenshots of the booking receipt and overview summary. |
| AC-PAGES | content | Every one of the four routes contains at least three substantive sections with real clinic content, and each page has a distinct role rather than repeating the overview. | page_content_depth | Per-route substantive-section counts and main-text length in the audit report. |
| AC-COVERAGE | navigation | All four declared routes load successfully and expose a main landmark. | page_coverage | Route statuses and main-landmark checks in the audit report. |
| AC-NAV | navigation | Every route shares the same complete primary navigation to all four routes. | shared_navigation | Per-route visible navigation link sets in the audit report. |
| AC-LINKS | navigation | Every internal link and content deep link resolves without a broken route. | no_broken_links | HTTP probe results for every discovered internal path. |
| AC-VISUAL | visual | The poster-stack overview, ledger care page, timeline visit page, and week-ribbon booking page keep a non-rectangular, paper-led identity in both viewports. | visual_review | Desktop and mobile screenshots for every route, manually reviewed. |
| AC-NOBOX | visual | No route reduces the primary content to an equal-card grid; booking is carried by a staggered schedule and paper slip, not a sidebar-plus-form template. | manual | Manual composition review against layout.composition and per-route screenshots. |

## Don'ts

- Do not collapse the site into one long homepage or repeat the same overview sections under four route names.
- Do not turn the three opening posters into equal-width feature cards.
- Do not use a rectangular sidebar plus a form as the primary booking surface.
- Do not replace the care directory, visit guide, or booking desk with modal dialogs.
- Do not claim a real appointment was sent or held by the clinic.
- Do not lose a chosen team, clinician, or time when the visitor changes route or reloads.
- Do not use red/green alone to mark availability.

- Do not treat this prompt as an instruction to reproduce a source template; pattern cards and visual fingerprints provide abstract design constraints only.
- Do not hide a still-rectangular structure behind uniform radii, shadows, recoloring, gradients, or decorative illustration.
- Do not let the primary task collapse into header + equal-width card grid/table + rectangular sidebar + rectangular form.
- Do not fill unresolved design problems with placeholder headings, meaningless decoration, or fake data.
- Do not make "multiple pages" by duplicating the same home page under different titles; every page must carry a different information role and task.
- Do not claim the build passed acceptance before browser verification is complete.
