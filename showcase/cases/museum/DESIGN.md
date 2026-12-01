# The River Remembers — Design System

> A complete four-route museum guide built around a salon-style hanging of six river objects: the exhibition explains the three-room sequence, the collection wall supports search, filtering, a paper inspector and a full index, each object has its own label/provenance/room page, and the route planner turns the collection into an editable local visit. Demo only.

## Direction

- **Direction**: Salon Hang × Risograph Print
- **Thesis**: Use the “gallery-white wall with object plates at different scales, one crop touching the page edge” silhouette to carry Chapter Path, making “zoomable object photography and a floor-plan-like viewing sequence” the operable main object, then unify type, material, and state feedback through Risograph Print.
- **Tradeoff**: Limit decorative treatments so the structural pattern serves the visitor's task.
- **Fit**: 0.676

## Pattern Composition

- **Anchor pattern**: chapter-path
- **Support patterns**: gallery-wall, venue-map
- **Design principles**: honest-demo, responsive-recomposition, task-first
- **Style capsule**: risograph-print
- **Negative pattern**: no pattern reproduction

### Template Fingerprint Composition

- **Fingerprints**: tf-180, tf-007, tf-018
- **Composition family**: salon-hang
- **Composition signature**: salon-hang / gallery-white wall / radical scale jumps and a hand-drawn route / one crop bleeding off the page edge
- **Silhouette**: five object plates hang at radically different scales on a warm gallery wall while a hand-drawn visit route threads below them and one sculpture crop bleeds off the right edge
- **Anchor object**: the zoomable object plates and the visit-route spine
- **Spatial system**: a shared gallery baseline with deliberate scale jumps and wide pauses; room changes rehang the wall rather than swapping equal cards
- **Overlap strategy**: the object inspector overlaps the selected plate; the route ticket cuts across the lower caption field; captions sit at uneven distances
- **Depth strategy**: flat gallery light plus one deep object crop; hairline frames and no stacked card shadow
- **Shape grammar**: square plates, hairline frames, round room tags, hand-drawn route line, and a clipped ticket edge
- **Material transitions**: gallery white to clay red to ink blue to a deep object shadow
- **Visual motifs**: object plates, hairline frames, floating captions, route line, room tags, route ticket
- **Motion composition**: a short plate scale and opacity change on selection or audio state; no ambient movement; reduced motion removes all transitions

**Structural breaks (must be implemented in DOM and layout)**

- The large stone sculpture plate is cropped by the right viewport edge.
- The object inspector overlaps the selected plate instead of occupying a separate sidebar.
- The route ticket cuts across the caption baseline and extends beyond the wall frame.

- **Anti-rectangular constraint**: No three-column equal-width object card grid, no generic hero with collection cards, no rectangular left sidebar; a different palette would not fix a uniform grid.
- **No fake non-rectangularity**: Uniform radii, uniform shadows, recoloring, or added gradients do not count as a non-rectangular composition. DOM, contour, overflow, and overlap relationships must change.
- **Originality boundary**: Visual fingerprints provide abstract spatial composition only. Do not inherit the source template's copy, brand, palette tokens, assets, component tree, or code.

## Information Architecture

- **Gallery wall** — Browse objects by room through a single varied wall rather than a uniform collection grid.; objects: object plate, room, caption, collection period; actions: filter room, select object, zoom plate
- **Object inspector** — Read curatorial notes, see scale and material, and play a simulated audio guide for the selected object.; objects: object record, curatorial note, audio guide, room; actions: read, play guide, add to route, close
- **Visit route** — Shape and review a short ordered walk through the selected rooms and objects.; objects: route stop, room sequence, estimated time; actions: add stop, remove stop, clear route

## Site Map

| Page | Route | Role | Sections | Links |
|---|---|---|---:|---|
| The River Remembers · Exhibition | `/` | Orient the visitor in the exhibition: the three-room sequence, a preview of the radical-scale salon hang, the current local route, and practical visit facts. | 6 | Collection wall · The River Remembers, Stone Listener · The River Remembers, Visit route · The River Remembers |
| Collection wall · The River Remembers | `/collection/` | The complete collection wall: all six objects on one salon hanging, with room filters, search, a paper inspector, simulated guide, saved objects, and a full index table. | 7 | The River Remembers · Exhibition, Stone Listener · The River Remembers, Visit route · The River Remembers |
| Stone Listener · The River Remembers | `/object/stone-listener/` | A deep object record for any of the six objects via ?object=: large plate, full label, specimen table, condition, provenance timeline, room context, listening prompt, related objects and previous/next links. | 7 | The River Remembers · Exhibition, Collection wall · The River Remembers, Visit route · The River Remembers |
| Visit route · The River Remembers | `/route/` | An editable local visit plan: add, remove and reorder up to five objects, choose an entry slot, read chapter transitions, review practical facts, and confirm a paper ticket reference. | 7 | The River Remembers · Exhibition, Collection wall · The River Remembers, Stone Listener · The River Remembers |

**Shared shell**

- Shared museum masthead with brand, four primary routes, room opening hours, demo-guide disclosure, and live local route/saved counts on every page.
- Shared museum footer with the same four routes, fictional-collection disclosure, and local-session note.
- Shared visual grammar: warm gallery white, ink black, clay red, river blue, display serif, mono labels, paper slips, pencil route lines, and radically varied plate scales.

**Cross-page states**

- The object page reads ?object=vessel|pigment|textile|bell|stone|rain; every plate, index row, related link, and neighbour link uses the same route plus query string.
- The route, saved objects, entry slot, confirmation reference, and viewed-object list are stored under river.guide.v1 in localStorage and restored after reload.
- Adding or removing an object on the collection inspector, object page, or route planner updates the shared route count and the same local route.
- Saving an object on the collection wall or object page updates the full index and the shared saved count.
- Every route remains directly addressable; no object label, provenance record, room context, or route chapter is hidden behind a modal or accordion.

### Page Contracts

### P1 — The River Remembers · Exhibition (`/`)

- **Navigation label**: Exhibition
- **Page role**: Orient the visitor in the exhibition: the three-room sequence, a preview of the radical-scale salon hang, the current local route, and practical visit facts.
- **Purpose**: Make the exhibition's argument and the six-object scale visible before asking the visitor to browse, while keeping a direct path into the collection and route.
- **Required sections**:
  - `opening` **Exhibition opening** (primary) — Introduce the three-room exhibition, its scale, and the free drop-in visit with an asymmetric editorial hero. Content: exhibition title / room count / duration / entry price. Actions: enter collection / plan visit.
  - `room-ledger` **Three-room ledger** (primary) — Explain Clay, Water, and Light as a designed sequence with object counts, temperature, light, and duration. Content: room / sequence / object count / duration / atmosphere. Actions: open collection.
  - `featured-hang` **Featured salon hang** (primary) — Preview four plates at deliberately different scales with a curator slip and a pencil route line. Content: object plate / curator note / pencil route / scale jump. Actions: open object / open wall.
  - `route-preview` **Current route preview** (primary) — Show the locally saved route and its total duration, with a direct path to editing it. Content: route stop / duration / room sequence. Actions: edit route / open object.
  - `reading-room` **Reading room and practical notes** (support) — Explain the reading room, room climate, free entry, and the demo's limits. Content: visit fact / climate note / demo limit / quotation. Actions: read notes.
  - `home-cta` **Route closing** (support) — Close by returning the visitor to the route planner with an honest local-only statement. Content: next action / local-only note. Actions: plan route.
- **Links to**: Collection wall · The River Remembers, Stone Listener · The River Remembers, Visit route · The River Remembers

### P2 — Collection wall · The River Remembers (`/collection/`)

- **Navigation label**: Collection
- **Page role**: The complete collection wall: all six objects on one salon hanging, with room filters, search, a paper inspector, simulated guide, saved objects, and a full index table.
- **Purpose**: Let the visitor compare objects at different scales and reach every object's full page without hiding the collection behind a modal or a grid of equal cards.
- **Required sections**:
  - `collection-hero` **Collection opening** (primary) — Frame the wall as a complete six-object hang and state the scale principle. Content: collection title / object count / light limits. Actions: browse wall / open route.
  - `salon-wall` **Salon wall and paper inspector** (primary) — Show six plates at varied sizes with room filters, search, selection, simulated guide, save, and route actions in one place. Content: object plate / room / caption / inspector note / guide transcript. Actions: filter room / search / select object / play guide / add to route / save object / open full page.
  - `collection-index` **Full object index** (primary) — Provide a complete table of every object with room, material, guide duration, save state, and a link to the full page. Content: accession / object title / room / material / guide duration. Actions: open object / save object.
  - `hang-principles` **Hang principles** (support) — Explain scale-before-taxonomy, varied viewing distance, colour coding, and the rule that no object is hidden behind a card. Content: design principle / rationale. Actions: read principle.
  - `conservation` **Conservation facts** (support) — Ground the display in realistic light, humidity, temperature, and handling constraints. Content: lux limit / humidity / temperature / handling rule. Actions: read fact.
  - `visitor-questions` **Visitor questions** (support) — Answer ticket, duration, audio, and non-grid questions with concrete answers. Content: question / answer. Actions: read answer.
  - `collection-cta` **Object closing** (support) — Send the visitor to a full object page with label, provenance, room context, and listening prompt. Content: next action. Actions: open object.
- **Links to**: The River Remembers · Exhibition, Stone Listener · The River Remembers, Visit route · The River Remembers

### P3 — Stone Listener · The River Remembers (`/object/stone-listener/`)

- **Navigation label**: One object
- **Page role**: A deep object record for any of the six objects via ?object=: large plate, full label, specimen table, condition, provenance timeline, room context, listening prompt, related objects and previous/next links.
- **Purpose**: Demonstrate that object detail is a real page with substantial curatorial content, not a modal, accordion, or two-line caption.
- **Required sections**:
  - `object-hero` **Object plate and guide** (primary) — Present the object at large scale with accession, title, date, material, dimensions, route/save actions, and a simulated guide. Content: object art / accession / title / date / material / dimensions / guide duration. Actions: play guide / add to route / save object / back to wall.
  - `object-label` **Curatorial label and specimen record** (primary) — Give a three-paragraph label, quotation, factual specimen table, credit, and condition note. Content: label paragraph / quotation / specimen field / condition. Actions: read label.
  - `provenance` **Provenance timeline** (primary) — Trace five recorded moments from making or discovery through display. Content: date / event / description. Actions: read timeline.
  - `room-context` **Room context** (primary) — Explain the object's room, its light and climate, and two neighbouring objects. Content: room / room copy / neighbour. Actions: open neighbour.
  - `listening-prompt` **Listening prompt** (support) — Offer a specific place to stand, a question to hold, and a full transcript. Content: listening prompt / reason / transcript. Actions: read prompt / play guide.
  - `related-objects` **Related objects and sequence** (support) — Link to three related objects and provide previous/next navigation across all six. Content: related object / relation reason / previous / next. Actions: open related / go previous / go next.
  - `object-cta` **Return to collection** (support) — Close the object page by returning to the wall or the route. Content: next action. Actions: back to collection.
- **Links to**: The River Remembers · Exhibition, Collection wall · The River Remembers, Visit route · The River Remembers

### P4 — Visit route · The River Remembers (`/route/`)

- **Navigation label**: Visit route
- **Page role**: An editable local visit plan: add, remove and reorder up to five objects, choose an entry slot, read chapter transitions, review practical facts, and confirm a paper ticket reference.
- **Purpose**: Make the route a real task page with ordering, timing, transitions, and local persistence rather than a decorative ticket on the home page.
- **Required sections**:
  - `route-hero` **Route opening** (primary) — State the five-stop limit, full-collection duration, and local-only nature of the plan. Content: stop limit / duration / local-only note. Actions: build route / browse objects.
  - `route-builder` **Route builder and ticket** (primary) — Add, remove and reorder stops while a paper ticket reflects count, duration, rooms and stop order. Content: route stop / suggestion / ticket field / confirmation reference. Actions: add stop / reorder / remove stop / confirm plan / clear route.
  - `entry-slots` **Entry time selection** (primary) — Choose one of four demonstration entry times and update chapter timings. Content: time slot / light note. Actions: select slot.
  - `chapters` **Chapter-by-chapter walk** (primary) — Explain each stop, the transition from the previous room, and cumulative timing. Content: chapter / object / room transition / duration. Actions: read chapter.
  - `practical-facts` **Practical visit facts** (support) — Cover access, cloakroom, light adaptation, noise, and demo limits. Content: access fact / cloakroom / light / noise / demo limit. Actions: read fact.
  - `room-sequence` **Room sequence** (support) — Repeat the low-cool-bright sequence with object counts and durations for route planning. Content: room / atmosphere / duration / object count. Actions: open collection.
  - `route-cta` **Route closing** (support) — Close with the local-plan promise and a path back to choosing objects. Content: next action / local-only note. Actions: choose object.
- **Links to**: The River Remembers · Exhibition, Collection wall · The River Remembers, Stone Listener · The River Remembers

### Content Inventory

| Entity | Type | Minimum examples | Required fields |
|---|---|---:|---|
| `objects` | museum object | 6 | accession / title / room / date / material / dimensions / condition / credit / label / provenance / listening prompt |
| `room-contexts` | object room context | 6 | room / light / climate / atmosphere / object count / duration / neighbour objects |
| `route-stops` | saved route stop | 5 | object / order / room / duration / transition |
| `provenance-events` | provenance event | 30 | date / event / description / object |
| `visitor-questions` | visitor question | 8 | question / answer / related route |
| `entry-slots` | demonstration entry slot | 4 | time / light note / availability statement |

## Visual System

### Palette

| Role | Value |
|---|---|
| gallery | `#F4F0E8 — wall field and quiet negative space` |
| ink | `#18252B — text, route line, and hairline frames` |
| clay | `#B85B3D — selected object and room accents` |
| river | `#2F6373 — route spine, audio state, and links` |
| shadow | `#3B302B — deep object crop and tactile contrast` |

### Typography

| Role | Specification |
|---|---|
| display | Cormorant Garamond / Iowan Old Style / Georgia, 46–104px, curatorial but not precious |
| body | Avenir Next / system sans, 16–18px, clear museum labels and notes |
| meta | SFMono-Regular / Menlo, 10–12px, accession numbers, rooms, and route timing |

- **Concept**: A contemporary salon hang where the wall is both exhibition and floor plan: plates are artworks, their uneven spacing is the hang, and the route line behaves like a pencil mark on the gallery guide.
- **Shape language**: Square and slightly over-scale plates, hairline frames, round room chips, a wavering route line, and one ticket with a clipped corner.
- **Imagery strategy**: No external images. Original inline SVG/CSS artworks only: abstract ceramic vessel, river textile, stone figure, pigment field, and a deep cropped sculpture.
- **Motion strategy**: Short, purposeful plate and inspector transitions only; no ambient drifting, parallax, or auto-advancing carousel.

## Layout

- **Opening**: The exhibition title sits at the edge of a large gallery wall; four object plates of different scales are visible immediately, and the selected plate is already tied to the route line.
- **Primary reading axis**: A left-to-right viewing sequence moves through rooms 01–03, while a hand-drawn route line threads beneath the plates and rises into the route ticket.
- **Navigation**: A narrow room index and a small masthead replace a conventional collection sidebar; the route ticket remains visible as the visit is assembled.
- **Rhythm**: Over-scale object, quiet pause, small textile, medium ceramic, deep crop; captions float at uneven distances to preserve the salon rhythm.
- **Counterpoint**: One sculpture plate bleeds off the right edge and the inspector sheet overlaps the selected plate instead of opening in a separate column.
- **Mobile transformation**: The wall becomes a staggered hanging sequence with varied widths and offsets; the route ticket docks at the bottom, and the inspector unfolds in place beneath the chosen object.

## Components and States

- **Room index**: Rehangs the wall to one room or the full collection while preserving the current selection when possible.; states: default / hover / focus / selected / disabled
- **Object plate**: Selects an object, opens an overlapping inspector, and exposes the object caption and zoom state.; states: default / hover / focus / selected / filtered
- **Object inspector**: Shows curatorial details and a simulated audio guide, and adds or removes the object from the route.; states: default / loading / playing / paused / error / added
- **Visit route ticket**: Lists ordered stops with remove controls and a total time; refuses a fifth stop with a clear error.; states: empty / populated / full / error / saved

## Interaction and Motion

- **filter-room**: Choose a room in the room index → The wall rehangs to that room and captions/route line update without changing the route already built.. Keyboard: Tab to each room button and press Enter or Space; aria-pressed announces the active room.. Reduced motion: Plates swap immediately without scale or fade transitions..
- **open-object**: Select an object plate → The inspector overlaps the plate, shows the object record, and exposes Play guide and Add to route.. Keyboard: Tab to the plate and press Enter or Space; focus moves to the inspector heading; Escape closes it.. Reduced motion: The inspector appears without zoom or slide..
- **play-guide**: Play or pause the audio guide → A brief loading state becomes a visible playing/paused status with transcript and local-demo note.. Keyboard: Enter or Space toggles playback state; the control has an accessible name that reflects the current state.. Reduced motion: The progress indicator stays static and the status changes by text only..
- **build-route**: Add or remove an object from the route → The ticket updates in order with a total time; a fifth stop shows a full-route error and focuses the message.. Keyboard: Enter or Space adds; route stop remove buttons are reachable by Tab and labelled with the object name.. Reduced motion: Route updates without reorder animation..

## Responsive Behavior

- **Breakpoints**: wide: 1200px and up: salon wall with overlapping inspector and lower route ticket; mid: 760–1199px: three plates rehang with a compact route strip; narrow: below 760px: staggered single-column hanging sequence, route ticket docked at the bottom
- **Priorities**: selected object and route continuity first; room browsing next; audio and curatorial details after; route ticket always reachable without opening a menu
- **Navigation strategy**: The masthead condenses to brand, exhibition status, and a All rooms / 01–03 room strip; no off-canvas sidebar.

## Accessibility

- **Contrast**: Body text meets 4.5:1 on gallery white; clay and river accents are paired with labels and shapes.
- **Keyboard**: Room buttons, plates, inspector controls, and route removals follow a logical order and use native controls.
- **Focus**: A 3px river-blue focus ring with 3px offset remains visible on white and clay.
- **Semantics**: The wall is a labelled list of object buttons; the inspector is a labelled region with a heading and live status.
- **Motion**: Reduced motion removes all plate, inspector, audio, and route transitions; no content depends on motion.
- **Touch targets**: Plates and route controls have at least a 44×44px effective target, including small caption links.

## Content and Assets

- **Voice**: Curious, restrained, and specific. Treat objects as evidence and the visitor as a thoughtful observer; label audio and route saving as local demo behaviour.
- **Demo-data note**: All six objects, three rooms, audio states, provenance records, and route plans are fictional demonstration data. The audio guide is simulated; the route and saved objects are stored only in this browser's localStorage and no booking is created.
- **Asset constraints**: Original inline SVG and CSS geometry only; no template assets, stock photography, or external fonts.

## Acceptance Snapshot

- AC-BUILD [build] The site is served from site/index.html with no build dependency.
- AC-RUNTIME [build] The page loads without console errors, page errors, or failed requests.
- AC-INTERACTION [interaction] The primary workflow can be completed with visible state feedback.
- AC-KEYBOARD [keyboard] All visible interactive controls are reachable by Tab with visible focus.
- AC-RESPONSIVE [responsive] Neither desktop nor mobile viewport has horizontal overflow.
- AC-MOTION [motion] Reduced-motion users receive complete content without ongoing animation.
- AC-NAMES [accessibility] Every visible interactive control has an accessible name.
- AC-LANGUAGE [accessibility] The output is English-dominant and uses lang="en".
- AC-VISUAL [visual] The distinctive spatial composition and anchor object are visible in both viewports.
- AC-NOBOX [visual] The primary task is not carried by an equal-card grid, ordinary table, or rectangle sidebar plus form.
- AC-COVERAGE [navigation] All four declared routes are built, directly addressable, and reachable from the shared navigation.
- AC-DEPTH [content] Every route has at least three substantive sections and at least 700 characters of visible main content.
- AC-SHAREDNAV [navigation] Every route exposes the same four primary navigation destinations.
- AC-LINKS [navigation] All internal links and object query-string links resolve without 404 responses.
