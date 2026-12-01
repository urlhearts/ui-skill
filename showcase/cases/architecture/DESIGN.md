# Harrow Field — Design System

> A four-route architecture practice site: a dusk model-room overview, a filterable transformation index, a full Calder House dossier with switchable drawings, and a studio inquiry desk with a persistent project shortlist. Demo only, no backend.

## Direction

- **Direction**: Product Pedestal × Quiet Luxury
- **Thesis**: Use the “open plinth with fragments of the product floating behind it” silhouette to carry Archive Grid, with the primary content set as the operable main object, then unify type, material, and state feedback through Quiet Luxury.
- **Tradeoff**: Limit decorative treatments so the structural pattern serves the visitor's task.
- **Fit**: 1.0

## Pattern Composition

- **Anchor pattern**: archive-grid
- **Support patterns**: real-estate-listing, indexed-catalog
- **Design principles**: material-metaphor, single-primary-axis, content-density-rhythm
- **Style capsule**: quiet-luxury
- **Negative pattern**: no pattern reproduction

### Template Fingerprint Composition

- **Fingerprints**: tf-021, tf-140, tf-025
- **Composition family**: product-pedestal
- **Composition signature**: product-pedestal / dusk model room / floating plan fragments / one oversized project plate
- **Silhouette**: an open charcoal plinth holds a bone project plate while plan fragments, material chips, and project labels float behind it and one drawing crops the page edge
- **Anchor object**: the oversized project plate and its plan-line fragments
- **Spatial system**: one continuous model-room horizon; a vertical index rail sits left, the project plate crosses the centre, and the shortlist slip hangs below the plinth
- **Overlap strategy**: the shortlist slip overlaps the plinth edge; material chips pin onto the plate; project type runs across the drawing rather than sitting in a caption box
- **Depth strategy**: shallow model shadows, thin wireframe plan lines, and one lifted paper plate; no uniform card shadow
- **Shape grammar**: sawn plate corners, circular column markers, thin drafting lines, stamped labels, and clipped plan fragments
- **Material transitions**: charcoal felt to bone paper to rust card to moss stone to one copper line
- **Visual motifs**: model plinth, plan-line fragments, index rail, material chip, stamped project label, shortlist slip
- **Motion composition**: a short plate settle after saving a project; drawing tabs cross-fade only when motion is allowed; reduced motion makes every change immediate

**Structural breaks (must be implemented in DOM and layout)**

- the project plate crosses the vertical index rail
- the shortlist slip hangs past the plinth's lower edge
- a material chip overlaps the page edge on work and project routes

- **Anti-rectangular constraint**: No equal-width project cards, no full-bleed stock-photo hero, no rectangle sidebar plus detail panel; recolouring a card grid would not satisfy this composition.
- **No fake non-rectangularity**: Uniform radii, uniform shadows, recoloring, or added gradients do not count as a non-rectangular composition. DOM, contour, overflow, and overlap relationships must change.
- **Originality boundary**: Visual fingerprints provide abstract spatial composition only. Do not inherit the source template's copy, brand, palette tokens, assets, component tree, or code.

## Information Architecture

- **Practice position** — Make adaptive reuse feel like a design position, not a sustainability badge.; objects: practice statement, method principle, material decision; actions: read manifesto, scan method
- **Work index** — Let six projects be compared by existing condition, typology, scale, and status.; objects: project, typology, location, status; actions: filter, compare, open dossier
- **Project dossier** — Give one project the depth of a real case study with facts, story, drawings, and materials.; objects: project fact, chapter, drawing, material; actions: read, switch drawing, inspect material
- **Studio practice** — Explain the people, process, press, and working room behind the projects.; objects: person, process step, press item; actions: meet people, follow process, read press
- **Shortlist and inquiry** — Carry saved projects across routes into a local inquiry receipt without losing context.; objects: saved project, inquiry draft, receipt; actions: save, restore, submit locally

## Site Map

| Page | Route | Role | Sections | Links |
|---|---|---|---:|---|
| Harrow Field — Buildings that keep their memory | `/` | editorial overview | 5 | Work index — Six transformations, Calder House — A brick warehouse, opened twice, Studio — Six people, one long table |
| Work index — Six transformations | `/work/` | filterable project index | 4 | Harrow Field — Buildings that keep their memory, Calder House — A brick warehouse, opened twice, Studio — Six people, one long table |
| Calder House — A brick warehouse, opened twice | `/projects/calder-house/` | project dossier | 5 | Harrow Field — Buildings that keep their memory, Work index — Six transformations, Studio — Six people, one long table |
| Studio — Six people, one long table | `/studio/` | practice and contact | 5 | Harrow Field — Buildings that keep their memory, Work index — Six transformations, Calder House — A brick warehouse, opened twice |

**Shared shell**

- Shared masthead with brand, four routes, and a local-demo badge on every page.
- Shared footer with practice address, open-studio date, and the same four-route navigation.
- Shared model-room tokens: charcoal field, bone plates, rust shortlist, moss material chips, copper rules.

**Cross-page states**

- Saved projects live in localStorage under harrowfield.shortlist.v1 and appear on every route.
- The Calder House dossier can arrive with a saved state and carries the project into the inquiry form.
- Work filters persist in the query string and survive reload.
- The studio inquiry receipt stores locally with the shortlist and chosen project attached.

### Page Contracts

### P1 — Harrow Field — Buildings that keep their memory (`/`)

- **Navigation label**: Index
- **Page role**: editorial overview
- **Purpose**: Introduce the practice through three real transformations, its material method, and a live project shortlist that carries into the work index.
- **Required sections**:
  - `home-opening` **A practice for buildings that already exist** (primary) — State the adaptive-reuse position and expose the live shortlist count before any generic hero. Content: practice statement / saved project / inquiry draft. Actions: read manifesto / scan selected work / open shortlist.
  - `home-selected` **Three transformations, three kinds of restraint** (primary) — Show three projects with different typologies, each as an asymmetric plate rather than an equal portfolio card. Content: project / location / year / status. Actions: open project dossier / save to shortlist.
  - `home-method` **What we keep** (support) — Explain retain, reveal, and reuse with concrete decisions so the studio reads as a method, not a mood. Content: method principle / material decision / drawing note. Actions: read approach / open studio.
  - `home-note` **From the model room** (support) — Give the practice a current pulse: an open-studio date, a recent award, and one live question the studio is working through. Content: studio note / open studio date / award. Actions: plan a visit / read studio.
  - `home-shortlist` **Your project shortlist** (support) — Carry saved projects from overview to work index and into an inquiry without pretending anything was sent. Content: saved project / shortlist note / inquiry draft. Actions: review shortlist / begin inquiry.
- **Links to**: Work index — Six transformations, Calder House — A brick warehouse, opened twice, Studio — Six people, one long table

### P2 — Work index — Six transformations (`/work/`)

- **Navigation label**: Work
- **Page role**: filterable project index
- **Purpose**: Let a potential client compare six projects by typology, scale, and status, save a shortlist, and open the fullest project dossier.
- **Required sections**:
  - `work-opening` **Six sites, six existing conditions** (primary) — Frame the index around what was already there, with a filter rail that changes the visible set in place. Content: project / existing condition / typology. Actions: filter by typology / clear filters.
  - `work-index` **Project index** (primary) — Present all six projects as staggered rows that pair a drawing fragment with a factual project record. Content: project / location / year / area / status / typology. Actions: compare projects / save project / open dossier.
  - `work-shortlist` **Shortlist tray** (support) — Keep saved projects visible while browsing and let the visitor remove them or carry them to an inquiry. Content: saved project / shortlist note / comparison count. Actions: remove project / review shortlist / start inquiry.
  - `work-reading` **How we read a site** (support) — Explain the three survey questions that decide whether a project is worth taking on. Content: survey question / decision / example project. Actions: read criteria / open example.
- **Links to**: Harrow Field — Buildings that keep their memory, Calder House — A brick warehouse, opened twice, Studio — Six people, one long table

### P3 — Calder House — A brick warehouse, opened twice (`/projects/calder-house/`)

- **Navigation label**: Calder House
- **Page role**: project dossier
- **Purpose**: Give one project the depth of a real dossier: facts, before/after story, switchable drawings, material board, related work, and an inquiry tied to this project.
- **Required sections**:
  - `project-opening` **Calder House, before anything else** (primary) — Open on the building plate and the hard facts a client needs before reading the story. Content: project / location / year / area / status / budget band. Actions: save project / jump to drawings.
  - `project-story` **Two openings, one warehouse** (primary) — Tell the transformation in four chapters, each tied to a physical move rather than a marketing adjective. Content: chapter / existing condition / material move / outcome. Actions: read chapters / open material board.
  - `project-drawings` **Drawing rail** (primary) — Let the visitor switch between plan, section, and elevation without leaving the dossier. Content: floor plan / section / elevation / drawing note. Actions: switch drawing / read note.
  - `project-materials` **Material board** (support) — Show five reused or low-carbon materials with where they came from and what they do. Content: material / source / application / finish. Actions: inspect material / compare palette.
  - `project-related` **Next project / start a conversation** (support) — Connect the dossier to two related transformations and a project-specific inquiry that stores locally. Content: related project / inquiry draft / contact detail. Actions: open related project / begin inquiry / save draft.
- **Links to**: Harrow Field — Buildings that keep their memory, Work index — Six transformations, Studio — Six people, one long table

### P4 — Studio — Six people, one long table (`/studio/`)

- **Navigation label**: Studio
- **Page role**: practice and contact
- **Purpose**: Explain who the practice is, how it works, what it has published, and how to start an inquiry with the shortlist attached.
- **Required sections**:
  - `studio-opening` **One long table, six disciplines** (primary) — Describe the studio as a working room with architects, a conservation lead, and a maker rather than an anonymous team. Content: practice / studio table / discipline. Actions: read studio / meet people.
  - `studio-people` **People at the table** (primary) — Introduce six people with roles and the specific part of the work they own. Content: person / role / focus / years. Actions: read profile / start inquiry.
  - `studio-process` **From survey to site** (primary) — Show the five-step process with deliverables and client decisions at each step. Content: process step / deliverable / client decision. Actions: follow process / open inquiry.
  - `studio-press` **Published and recognised** (support) — List four real-sounding but fictional press items and awards that support the method without inflating claims. Content: press item / publication / year / topic. Actions: read item / download note.
  - `studio-inquiry` **Inquiry desk** (primary) — Collect the minimum useful project brief, show validation, and save a local receipt with the shortlist attached. Content: inquiry / contact detail / saved project / receipt. Actions: write inquiry / attach shortlist / save locally.
- **Links to**: Harrow Field — Buildings that keep their memory, Work index — Six transformations, Calder House — A brick warehouse, opened twice

### Content Inventory

| Entity | Type | Minimum examples | Required fields |
|---|---|---:|---|
| `projects` | adaptive-reuse project | 6 | name / location / year / area / typology / status / existing condition / summary |
| `drawings` | architectural drawing | 9 | project / drawing type / scale / note / SVG geometry |
| `materials` | material sample | 7 | name / source / application / finish / carbon note |
| `people` | studio person | 6 | name / role / focus / years / contact |
| `process-steps` | process step | 5 | name / duration / deliverable / client decision |
| `press-items` | press or award item | 4 | title / publication / year / topic / link label |

## Visual System

### Palette

| Role | Value |
|---|---|
| charcoal | `#171815 — model-room field, navigation, and primary text on paper` |
| bone | `#E7E1D3 — project plates, reading surfaces, and reversed text` |
| rust | `#C35A38 — shortlist, active drawing, focus ring, and inquiry accent` |
| moss | `#6E7B5B — material chips and quiet metadata` |
| copper | `#B18A5A — rules, drawing highlights, and one hover line` |
| smoke | `#8D8A80 — secondary notes and disabled states` |

### Typography

| Role | Specification |
|---|---|
| display | Helvetica Neue / Arial Black, 54–132px, tight grotesque for project names and model-room statements |
| body | Charter / Iowan Old Style / Georgia, 16–18px, editorial reading for project stories |
| meta | SFMono-Regular / Menlo, 10–12px, uppercase for project numbers, areas, and drawing scales |

- **Concept**: A dusk model room where existing buildings are measured, cut open, and reassembled on a plinth; the website behaves like a working surface covered in plates, plan fragments, and shortlist slips.
- **Shape language**: Sawn plate corners, circular column markers, drafting lines, stamped labels, clipped plan fragments, and one slip that hangs below the model.
- **Imagery strategy**: No stock photography. Original CSS gradients and inline SVG only: axonometric brick volumes, plan-line fragments, section cuts, material swatches, and project-specific geometry.
- **Motion strategy**: One 180ms plate settle on selection, a 120ms drawing cross-fade, and no ambient movement; reduced motion removes all transforms and transitions.

## Layout

- **Opening**: The home page opens inside a dusk model room: a bone project plate rests on a charcoal plinth, plan fragments float behind it, and the live shortlist count sits on the drawing rail rather than in a hero badge.
- **Primary reading axis**: A vertical project-index rail on the left anchors the page while an oversized project plate crosses the centre and the shortlist slip hangs below its lower edge.
- **Navigation**: A shared four-route masthead and footer appear on every page. The home page uses a model-room plinth, work uses a staggered index ledger, the dossier uses a drawing rail, and studio uses a long-table plan; navigation never turns the site into one scroll.
- **Rhythm**: Oversized project name, dense factual strip, one quiet material note, then a drawing that breaks the column; no repeated equal cards.
- **Counterpoint**: A rust shortlist slip overlaps the plinth and extends below the composition, while a material chip clips the right page edge on work and project routes.
- **Mobile transformation**: The plinth becomes a stacked model tray, the project rail becomes numbered rows, the drawing tabs stay horizontal with a scroll affordance, and the shortlist/inquiry slip follows the project facts. All four routes remain directly addressable without horizontal page overflow.

## Components and States

- **Project plate**: Opens the dossier and exposes a separate shortlist toggle without nesting one button inside another link.; states: default / hover / focus / saved / pressed
- **Shortlist toggle**: Adds or removes a project in localStorage and updates every visible shortlist count and slip.; states: unsaved / saved / loading / error / restored
- **Drawing rail tabs**: Switches plan, section, and elevation with aria-selected and a text label; the drawing note changes with the geometry.; states: default / hover / focus / selected / empty
- **Typology filter**: Filters the six project rows and announces the visible count; clearing returns all projects.; states: default / hover / focus / selected / empty
- **Inquiry desk**: Validates name, email, project type, and message; success is a local receipt with the shortlist attached, never a claim of delivery.; states: empty / editing / error / loading / success / saved draft

## Interaction and Motion

- **filter-work**: Choose a typology in the work index → The six project rows filter in place; the count and empty state update, and the URL keeps the filter query.. Keyboard: Tab to each filter button and activate with Enter or Space; focus stays on the active filter.. Reduced motion: Rows change instantly with no slide or fade..
- **save-project**: Toggle a project's shortlist button → The project appears in the shortlist slip, counts update, and the choice survives navigation and reload.. Keyboard: Enter or Space toggles; aria-pressed reflects the saved state and a status message announces the change.. Reduced motion: No plate settle or slip lift; the state changes through text, border, and fill..
- **switch-drawing**: Choose plan, section, or elevation → The inline SVG and its note change, and the URL hash records the selected drawing.. Keyboard: Tab to the tab list and use Left/Right arrows or Enter; aria-selected and focus stay in sync.. Reduced motion: The drawing swaps immediately without a cross-fade..
- **send-inquiry**: Submit the studio inquiry form → Missing fields produce an inline error summary; valid input shows a local receipt with the shortlist and chosen project.. Keyboard: Enter submits; on error focus moves to the summary; Escape returns from the receipt to editing.. Reduced motion: The receipt appears without a slide or spinner; loading is a text status..

## Responsive Behavior

- **Breakpoints**: wide: 1180px and up: project plate, index rail, and shortlist slip share a model-room stage; mid: 720–1179px: the plate spans the column and the shortlist slip sits below-right; narrow: below 720px: model tray, numbered project rows, and a full-width shortlist/inquiry slip
- **Priorities**: project identity and status; shortlist state and next action; facts and drawings; materials and related work; studio contact
- **Navigation strategy**: The masthead keeps the brand, four route links, and a compact demo badge on narrow screens; no menu hides a route.

## Accessibility

- **Contrast**: Bone on charcoal and charcoal on bone exceed 7:1; rust is used with text and borders, never as the only selected signal.
- **Keyboard**: Every control is a native button, link, input, or textarea; drawing tabs use a roving tabindex; focus order follows reading order.
- **Focus**: A 3px rust outline with 3px offset remains visible on charcoal, bone, and material chips.
- **Semantics**: Landmarks, one h1 per route, labelled sections, fieldsets, aria-live status, and an error summary describe the shortlist and inquiry flows.
- **Motion**: prefers-reduced-motion removes plate settles, cross-fades, and transitions while preserving immediate state text.
- **Touch targets**: Interactive targets are at least 44x44px, including shortlist toggles and drawing tabs.

## Content and Assets

- **Voice**: Precise, materially specific, and unhurried. Every claim names a building move, a material, or a decision; never use luxury adjectives without evidence.
- **Demo-data note**: All projects, people, press items, and inquiries are fictional demonstrations. Saving a shortlist or inquiry stores a record in this browser only; nothing is emailed or sent to a practice.
- **Asset constraints**: Original inline SVG, CSS gradients, and generated geometric artwork only; no template assets or stock photography.

## Acceptance Snapshot

- AC-BUILD [build] The site is served from site/index.html with no build dependency.
- AC-RUNTIME [build] Every route loads without console errors, page errors, or failed requests.
- AC-KEYBOARD [keyboard] All visible interactive controls are reachable by Tab with visible focus.
- AC-RESPONSIVE [responsive] Neither the desktop nor the mobile viewport has horizontal overflow.
- AC-MOTION [motion] Reduced-motion users receive complete content without ongoing animation.
- AC-NAMES [accessibility] Every visible interactive control has an accessible name.
- AC-LANGUAGE [accessibility] The output is English-dominant and uses lang=en.
- AC-INTERACTION [interaction] A visitor can filter six projects, save a shortlist, open the Calder House dossier, switch drawings, reload, and submit a local inquiry with the shortlist attached.
- AC-PAGES [content] Every one of the four routes contains at least three substantive sections with project-specific content, and the work index, dossier, and studio each have a distinct role.
- AC-COVERAGE [navigation] All four declared routes load successfully and expose a main landmark.
- AC-NAV [navigation] Every route shares the same complete primary navigation to all four routes.
- AC-LINKS [navigation] Every internal link resolves without a broken route.
- AC-VISUAL [visual] The model-room plinth, staggered project index, drawing rail, and long-table studio keep a non-rectangular architectural identity in both viewports.
- AC-NOBOX [visual] No route reduces the primary content to an equal-card grid; the project plate, index rail, and shortlist slip carry the composition.
