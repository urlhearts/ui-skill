# Changelog

## 1.1.1 — 2026-12-02

- Translated the SKILL.md runtime instructions to English, so directory listings (skills.sh) and agent runtimes read an English-first document. No behavioral change to retrieval, rendering, or audits.

## 1.1.0 — 2026-12-01

- Rewrote the example policy so no sample page or retrieved card can supply a complete layout skeleton; examples now illustrate constraints, not copyable structures.
- Added an enforceable `pattern_use` ledger: five dimensions, per-source caps, required open slots, new moves, rejected source moves, and at least two principle/content-synthesis contributions.
- Added `reuse_policy.py` and `reuse_audit.py` to classify each run as composed, partial, unchanged, or unverifiable and to detect structural near-duplicates across a batch.
- Added `portfolio.py` plus `--history` on prepare/render so batch builds rotate away from recently used composition families without storing brief text.
- Added `regression_report.py` with batch gates for first-direction share, family concentration, family count, and reuse-budget coverage.
- Added page-level regression evidence across seven food/hospitality briefs: 7/7 composed, 0/21 near-duplicate home pairs, four composition families, and 63 browser checks with 0 failures (14 manual review items).
- Expanded the test suite from 97 to 119 passing tests, including CLI history wiring, render deduplication, and batch gate failure paths.

## 1.0.0 — 2026-12-01

- Packaged the skill as a self-contained, installable directory.
- Default interface language is English; Chinese requires an explicit request.
- Standard site builds now use 6–8 connected routes with at least four substantive sections per route.
- Runtime combines 39 structural pattern cards, 12 principles, 14 style capsules, 12 negative patterns, and 303 template fingerprints.
- Added deterministic brief preparation, DesignSpec rendering, prompt generation, browser audit, and interaction testing.
- Corrected the documented pattern-card count from 38 to 39.
