---
name: ui-skill
description: Use when a user asks to design or build a website, web app, landing page, portfolio, dashboard, interactive experience, or UI from a short product idea, especially when the result needs a reusable design rationale, a structured build prompt, and a browser-tested, English-first multi-page frontend.
metadata:
  short-description: From one idea to a designed, tested interface
  version: "1.1.1"
---

# UI Skill

Turn a one-sentence request into an interface that is reasoned, buildable, and verifiable. The point is not to pick a template, but to:

1. parse the request into judgeable design constraints;
2. retrieve and combine structures and principles from the distilled knowledge cards;
3. write the information architecture, layout, visual direction, state, interaction, responsive, and acceptance contracts;
4. implement the site against that contract;
5. leave evidence from a real browser.

## Knowledge boundary

At runtime the skill reads five layers of distilled knowledge:

- `knowledge/patterns.json`: 39 structural pattern cards;
- `knowledge/principles.json`: 12 design principle cards;
- `knowledge/styles.json`: 14 style capsules;
- `knowledge/negative-patterns.json`: 12 negative patterns;
- `knowledge/template-fingerprints.json`: 303 visual fingerprints, one per source template.

The 303 template bodies (`DESIGN.md`, `prompt.md`, README, brand assets) **never enter runtime**, and you must not search the original `templates/` to "find references". The template library is not discarded: every template is distilled into a retrievable visual fingerprint that fully participates in direction retrieval and spatial composition.

- Fingerprints describe only spatial silhouette, anchor object, overlap/depth, shape grammar, material, typographic behavior, visual motif, and anti-patterns; they contain no template copy, brand, palette values, images, or code.
- Pattern cards decide task structure and information priority; fingerprints decide spatial composition. The two must be combined, and a fingerprint is never a template to replicate.
- Multiple candidate directions must first differ in `composition_family`, `silhouette`, and structural breaks, not be the same layout in different colors.
- `provenance/` exists only for development-time source tracking and never participates in generation.
- License and attribution are described in `NOTICE.md`.

## Workflow

### 1. Parse the request

Read `references/brief-spec.md`. Keep the user's exact words in `request`, record the seven dimensions as `{value, status, evidence}`, and produce English facet tags for retrieval. If the user explicitly says "directions only / concepts first / don't build the site", also write `delivery: {mode: "directions", evidence: <quote>}`; this is a delivery choice, not low confidence. Write to the working directory first:

```text
.ui-skill/brief.json
```

Do not invent a product form, audience, or core task the user did not provide. Reversible inferences are `inferred`; assumptions taken to keep moving are `assumed` and must be listed in `assumptions`.

Interface language defaults to English: whether the request is written in Chinese or English, default to `language: "en"`, and write page copy, data, states, dates, ARIA, and error messages in English. Only when the user explicitly says "中文 / 中文版 / 用中文 / Chinese" do you write `zh-CN` and cite the user's words in `project.language_evidence`; only an explicit "bilingual" request produces `zh-CN+en`. The original request stays verbatim in `request`. `language_intent` is an automatic audit gate: English is the default, and Chinese or bilingual output must be triggered by explicit words; dropping a few Chinese words into the page cannot bypass it.

The `language` in `.ui-skill/directions.json` is the effective interface language, and the DesignSpec must carry the same value. The retrieval layer ignores a `zh-CN` declaration that has no user quote or `language_evidence` behind it and falls back to English, so a Chinese request is never misread as a Chinese interface.

### 2. Run confidence and retrieval

```bash
python3 "$SKILL_DIR/scripts/prepare.py" \
  --brief .ui-skill/brief.json \
  --out-dir .ui-skill
```

Results are written to `.ui-skill/confidence.json` and `.ui-skill/directions.json`; low confidence also writes `.ui-skill/candidate-directions.md`.

- `mode=candidates`: **stop immediately**. Give candidate directions, trade-offs, and the questions that need answers; do not generate `DESIGN.md`, `prompt.md`, or `site/`, and do not claim a direction has been chosen.
- `mode=build`: continue. When `confidence=medium`, the design notes and the final reply must list the reversible assumptions.
- Use at most 3–5 pattern cards, 2–3 principle cards, 1 style capsule, and 1 negative pattern; use at most 3 visual fingerprints per direction. Never expand the context on your own.
- Candidate directions for the same brief must prefer different `composition_family` values and be recognizably different in `silhouette`, anchor object, or structural breaks.
- With no positive pattern match, synthesize from principles; never force an unrelated template or fingerprint. If only one structure matches, you may offer one principle-driven alternative direction.
- Generic scene labels such as `local`, `service`, `saas`, `product`, and broad verbs such as `browse`, `choose`, `discover` count only as supporting evidence and can never promote a pattern card to anchor on their own. A multi-task hit needs at least one concrete scene or two concrete content objects; otherwise keep retrieving or fall back to principle-driven synthesis.
- Use `composition_source: "principle-synthesis"` only when fingerprint retrieval returns nothing, and state the `synthesis_reason`.

Batch tasks (several similar pages, cases, or landings in one run) must share one composition-history file:

```bash
python3 "$SKILL_DIR/scripts/prepare.py" \
  --brief .ui-skill/brief.json \
  --out-dir .ui-skill \
  --history ../composition-history.json
```

`--history` records only `composition_family`, an anonymous brief id, and a timestamp, never the request text. After each build, `render_artifacts.py` writes the family actually chosen into the same file; the next retrieval prefers feasible families that were used least recently. Independent single builds may omit it. `selection.recommendation.portfolio` in the results states whether batch rotation was enabled.

### 3. Choose a direction and write the reuse ledger

Array order in `directions.json` is not priority. Every direction carries `retrieval_rank`, `selection_evidence`, and `reuse_budget`; a recommended direction is an evidence-based recommendation, not an automatic choice.

For multi-direction builds you must:

1. not pick `directions[0]` directly, and not treat `recommended_direction_id` as already chosen;
2. compare anchor fit, brief need coverage, and fingerprint fit, and write the real reason for the choice;
3. mark exactly one `chosen: true` in the DesignSpec and fill in:
   - `selection.direction_id`;
   - `selection.rationale`;
   - `selection.evidence`;
   - `selection.accepted_tradeoff`;
   - `selection.rejected`, with a reason for every direction not chosen;
4. write `pattern_use` from the chosen direction's `reuse_budget`, not from an impression that "a card was referenced".

Hard constraints on `pattern_use`:

- `complete_layout: false`;
- cover the five dimensions `outline`, `anchor_object`, `information_order`, `navigation`, `interaction`;
- one concrete source may contribute at most two dimensions;
- at least two dimensions must come from `principle` or `content_synthesis`;
- the anchor must not also own `information_order`, `navigation`, and `interaction` all at once;
- at least three `open_slots`, two `new_moves`, and one `rejected_from_source`;
- every `transformation` must explain the rewrite made for this brief; any phrase such as "copy / same as / unchanged / 原样 / 照抄" fails.

If all candidates remain similar in `composition_family`, `silhouette`, or structural breaks, do not pick one at random; switch to principle-driven synthesis, or retrieve again and explain why.

### 4. Compose the DesignSpec

Read:

- `references/knowledge-system.md`: how cards combine;
- `references/design-reasoning.md`: from card to concrete interface decision;
- `references/design-spec.md`: the full DesignSpec fields;
- `references/prompt-contract.md`: the prompt and acceptance contract.

Choose one anchor pattern and treat the remaining patterns as supporting flows, not an equal-weight collage. Turn each principle card's rule into an acceptance-testable decision. Write the pattern structure, the fingerprint's spatial composition, the style capsule's type and material strategy, and the negative pattern's failure risks into `.ui-skill/design-spec.json`.

`layout.composition` is a required block and must state `composition_source`, `fingerprint_ids`, `composition_family`, `signature`, `silhouette`, `anchor_object`, `spatial_system`, `overlap_strategy`, `depth_strategy`, `shape_grammar`, `anti_uniformity`, and `structural_breaks`. Without it, `render_artifacts.py` must refuse to render.

### Site model: default to 6–8 real pages, not one long home page

Standard sites, workspaces, and service products must default to **6–8 real pages**, each with a different job, instead of stretching the home page or duplicating one page. The default role matrix:

1. overview / positioning page;
2. index / catalog / comparison page;
3. detail / profile / single-object page;
4. primary task / tool / form page;
5. method / guide / editorial explainer page;
6. trust / FAQ / contact / operations-transparency page;
7. optional: second task, comparison, log, pricing, support, or records;
8. optional: deep detail, history, confirmation, or receipt page.

- Not every project has to be padded to eight pages, but a standard build with fewer than 6 fails. Every additional page needs its own title, purpose, content objects, actions, and 4–6 substantive sections; no shell pages to pad the count.
- Use the compact 4-page mode only when the user explicitly asks for "精简版 / 只要几页 / compact", and record the quote in `site_map.scale: "compact"` and `site_map.compact_evidence`; never downgrade on your own.
- At least 4 substantive sections per page; long-scroll, story, or editorial pages need at least 6. Never just a hero and a footer.
- All pages share the header, primary navigation, and footer; navigation must cover every page.
- The selected object, filters, drafts, and receipts may persist across pages; a deep link must still work after a refresh.
- Never replace a standalone catalog, detail, task, or explainer page with a modal, drawer, or accordion.

This multi-page model is distilled from the 303 templates rather than abandoning them: their content richness is compressed into "page role + content density + composition fingerprint", retrieved and combined through pattern cards at runtime without reading template bodies.

Key requirements:

- Start from real content objects and the primary task, not a generic hero.
- Implement `silhouette` and `anchor_object` first, then place headings, filters, and actions; at least one real content object must cross a column, bleed past an edge, be cropped, or overlap.
- The primary task must not degrade into an equal-width card grid, a plain table, or "rectangular sidebar + card form"; new colors, radii, and shadows are not non-rectangular composition.
- Palette, type, and graphics must be an original combination for this brief; colors must state their purpose and contrast strategy.
- Cover default, hover, focus, disabled, loading, empty, error, and success states that matter to the experience.
- State the keyboard path and `prefers-reduced-motion` behavior for every interaction.
- Responsive means re-ordering information priority, not shrinking the desktop layout.
- Acceptance criteria must include `build/interaction/keyboard/responsive/motion/accessibility/visual`; prefer the script-supported `auto_check` for automated checks.

### 5. Generate the contract

```bash
python3 "$SKILL_DIR/scripts/render_artifacts.py" \
  --spec .ui-skill/design-spec.json \
  --history ../composition-history.json
```

Batch tasks pass the same `--history` as prepare; single builds may omit it.

Produce `DESIGN.md`, `prompt.md`, and `direction-selection.md`. If validation fails, fix the DesignSpec and rerun; never bypass validation.

### 6. Implement the site

Implement a genuinely runnable `site/` from `prompt.md`. Default to dependency-free static `HTML + CSS + JavaScript` unless the user explicitly asks for a framework. The implementation must:

- produce a real page file or servable route for every route in `pages`, not just a home page with anchors;
- give every page its own title, primary task, and at least 4 substantive sections; long-scroll pages at least 6;
- share the header, primary navigation, and footer, with nav links covering all pages;
- give catalog, detail, task, and explainer pages different jobs, never copies of each other;
- keep content objects consistent across pages: the same doctor, container, or artifact uses the same data on index and detail pages;
- use semantic HTML, native operable controls, visible focus, and accessible names;
- write `data-section-role` on every top-level section (one of opening/index/compare/detail/task/method/story/proof/trust/cta/utility/other) for the structural-neighbor audit;
- include enough demo data, label it as demo, and never fake a server success;
- keep the core task complete on both desktop and mobile;
- avoid external images or source-template assets to fill the visuals;
- make motion serve state and relationships, and provide a reduced-motion path.

### 7. Browser self-check

Read `references/build-and-verify.md`, confirm the site runs over HTTP, then run the automated audit and the manual visual review.

```bash
python3 "$SKILL_DIR/scripts/audit_site.py" \
  --site site \
  --spec .ui-skill/design-spec.json \
  --out verification/report.json \
  --screenshots verification/screenshots
```

Report automated verification as passed only when all of these hold:

- the command exits 0;
- `summary.failed == 0` in `verification/report.json`;
- `report.checks.runtime_clean == true`;
- `report.checks.language_intent == true`;
- desktop `1440×900` and mobile `390×844` screenshots both exist;
- `page_coverage`, `page_content_depth`, `shared_navigation`, `no_broken_links` are all `true`;
- every route produced `{route}-desktop.png` and `{route}-mobile.png`; a standard build covers 6–8 routes.

Then run the structural-reuse audit to check this build's ledger and home skeleton against near-duplicates in the same batch:

```bash
python3 "$SKILL_DIR/scripts/reuse_audit.py" \
  --suite . \
  --require-ledger \
  --out verification/reuse-report.json \
  --markdown verification/reuse-report.md
```

Single builds may check the ledger only; batch regressions must also check `first_direction_share`, `dominant_family_share`, and `near_duplicate_rate`. Report the reuse audit as passed only when `gate.pass` is true.

Then actually open the root screenshot and every route's desktop and mobile screenshots, and record the manual visual review against the acceptance matrix. Never mark `manual` or `visual_review` as passed automatically; if you cannot view the screenshots, say clearly that visual review has not been completed.

Interaction tests must be written for the multi-page architecture, not carried over from an old single-page script:

- cover every route: cross-page navigation, deep-link parameters, state carried across pages, refresh restore;
- each route asserts at least one job unique to that page (catalog comparison, detail single object, task submission), so four pages are not one page copied;
- screenshot names carry the route or state prefix (`interaction-<route|state>-desktop.png`); clean old screenshots before rerunning so the report and screenshots cannot disagree;
- the test script locates the site with `path.resolve(__dirname, '..')` so both the delivered copy and the original test directory can rerun it;
- pass counts in the report must come from this run; old pass counts are void once the architecture changes but the tests do not.

## Low-confidence output

Low confidence is not failure; it is a request for the user to choose a direction. Output only 2–3 candidate directions, each with:

- the structural hypothesis and why it fits;
- the main trade-off;
- one question the user must answer;
- an explicit statement that no design or page has been generated yet.

## Definition of done

A finished build must leave:

```text
.ui-skill/brief.json
.ui-skill/confidence.json
.ui-skill/directions.json
.ui-skill/design-spec.json
DESIGN.md
prompt.md
direction-selection.md
site/
verification/report.json
verification/reuse-report.json
verification/interaction-test.js
verification/interaction-report.json
verification/screenshots/desktop.png
verification/screenshots/mobile.png
verification/screenshots/*-desktop.png
verification/screenshots/*-mobile.png
```

The final reply explains the direction, key assumptions, implementation path, automated check results, and what still needs human confirmation. Without running the tests or the browser audit, never claim "done" or "verified".
