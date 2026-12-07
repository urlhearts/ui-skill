# FAQ and objection handling

## “Is this just a long prompt?”

No. The skill has a staged workflow: parse the brief, expose confidence, retrieve a small set of pattern and principle cards, choose a composition family, write a structured `DESIGN.md` and `prompt.md`, build connected routes, then audit the result. The repository includes the retrieval data, scripts, tests, and provenance notes.

## “Why aren’t the 300 templates in the repository?”

Because the source corpus is not ours to redistribute, and because dumping 300 documents into context is a worse design. The repository publishes **303 distilled fingerprints** plus a browsable catalog. A fingerprint records design-bearing signals such as silhouette, anchor object, composition family, depth behavior, shape grammar, material treatment, typography behavior, motif, and anti-patterns. Source bodies, brands, images, fonts, icons, and code are excluded.

## “Then how is this different from a template pack?”

Pattern cards decide what a page must communicate. Fingerprints decide how the composition can feel different. The skill composes a small deliberate set instead of copying one page. The six demos use different information architectures and spatial systems, not the same layout with new colors.

## “How do you keep a retrieved pattern from being copied almost unchanged?”

This is the failure mode that shaped v1.1.0. A reviewer ran seven landing pages through agents and five came out with the same layout, largely because the instructions contained sample layouts the model could lift whole. The fix was to remove copyable page skeletons and make reuse measurable:

- pattern cards fix the page's job and required sections; fingerprints only supply composition signals, at most three per direction;
- every direction records a five-dimension `pattern_use` ledger with per-source caps, open slots, and required new moves;
- `scripts/reuse_audit.py` fails a build on near-duplicate skeletons and on a dominant composition family inside a batch;
- batch builds share a family history via `scripts/portfolio.py`, so consecutive pages cannot keep returning to the same composition.

Before the ledger existed, the seven archived regression runs could not be scored per card: `reuse_audit.py` marks all seven `unverifiable`. Cross-run convergence is still measurable independently of the ledger: 0 of 15 home-page pairs were structural near-duplicates, with a mean section-sequence similarity of 0.36. New runs must carry the ledger, so per-card reuse is now checkable instead of assumed.

If a near-copy still gets through, send the prompt, the chosen direction, and a screenshot. Each report becomes a regression case in `tests/`, which is how the audit got stricter in the first place.

## “Does it really make more than a homepage?”

The default standard site is **6–8 real routes**, with at least four substantive sections per route. The six showcase cases contain 27 routes total. A compact 4–5 route mode exists only when the user explicitly asks for it.

## “Why does it default to English?”

English is the default because it gives a stable benchmark across the design corpus and avoids mixed-language output. Chinese is generated when the user explicitly requests Chinese. The language rule is documented in the skill.

## “What happens when the request is vague?”

The confidence gate returns **2–3 candidate directions** with a rationale instead of forcing a template. This is deliberate. A confident-looking wrong site is worse than a useful choice between directions.

## “Is it free?”

It is free for non-commercial use under **CC BY-NC 4.0**. Commercial use requires separate permission from the relevant rights holders. Do not describe it as MIT or freely commercial.

## “Can I use it with Claude Code / Cursor / Gemini CLI?”

The skill follows the open `SKILL.md` convention and documents installation for Codex, Claude Code, Cursor, Gemini CLI, Cline, Zed, Warp, OpenCode, and other compatible runtimes. Runtime behavior can vary by agent and model.

## “Why not just use v0, Lovable, or a website builder?”

Those are product surfaces. UI Skill is a portable design workflow that runs inside a coding agent, leaves the source in your workspace, and produces an explicit design contract and verification evidence. It is complementary, not a claim that every builder is obsolete.

## “How do I know the output works?”

The workflow includes browser screenshots, responsive checks, keyboard checks, and interaction tests. The showcase itself was checked across 28 pages and two viewport sizes during launch preparation. Automated skill tests report `119 passed`.

## “The output still looks generic sometimes.”

That is a real limitation. The skill reduces template gravity with negative patterns, composition families, and a confidence gate, but quality remains model-dependent. The best fix is to report the prompt, the direction selected, and the screenshot so the retrieval or pattern card can be improved.

## “Can I contribute a template?”

Do not contribute source template bodies or assets unless the rights are clear. Contributions should focus on fingerprints, pattern cards, evaluation cases, tests, documentation, or original demos.

## “Where is the evidence that 303 fingerprints exist?”

Open the [303-entry catalog](https://github.com/urlhearts/ui-skill/blob/main/docs/template-catalog.md). It is grouped into 18 composition families and is part of the public repository.
