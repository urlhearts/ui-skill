# UI Skill

**One sentence in. A designed, multi-route, browser-tested website out.**

[**Live showcase**](https://urlhearts.github.io/ui-skill/) · [Install](#install) · [Six demos](#six-industries-six-spatial-systems) · [Feedback](https://github.com/urlhearts/ui-skill/discussions/1) · [303 fingerprints](docs/template-catalog.md) · [License](#license-and-attribution)

[![UI Skill demo: one sentence to a complete website](docs/launch/demo.gif)](https://urlhearts.github.io/ui-skill/)

```bash
npx skills add urlhearts/ui-skill --skill ui-skill -g -y
```

[![skills.sh](https://skills.sh/b/urlhearts/ui-skill)](https://www.skills.sh/urlhearts/ui-skill/ui-skill)

Free for non-commercial use under **CC BY-NC 4.0**. The original template corpus is not redistributed.

UI Skill is a portable Agent Skill for Codex, Claude Code, Cursor, Gemini CLI, Cline, Zed, Warp, OpenCode, and other runtimes that support the open `SKILL.md` convention.

Instead of stuffing 300+ templates into the model context, it retrieves from a distilled design system:

- **39 structural pattern cards** for information architecture and page roles
- **12 design principle cards** for composition and decision-making
- **14 style capsules** for deliberate visual variety
- **12 negative patterns** to prevent generic, repetitive output
- **303 template fingerprints** that preserve the visual diversity of the original corpus without copying template bodies, brands, code, or assets

The result is a structured design contract, a reusable build prompt, a multi-page runnable website, and evidence from automated browser checks.

## Six industries, six spatial systems

Each case was generated from a different information architecture, composition family, and visual direction. These are not one template with new colors. The six demos contain **27 real routes**.

| Healthcare | Cold-chain logistics | Museum |
| --- | --- | --- |
| [![Aster Lane Clinic](docs/previews/healthcare.jpg)](https://urlhearts.github.io/ui-skill/demos/healthcare/) | [![Northline Cold Chain Desk](docs/previews/logistics.jpg)](https://urlhearts.github.io/ui-skill/demos/logistics/) | [![The River Remembers](docs/previews/museum.jpg)](https://urlhearts.github.io/ui-skill/demos/museum/) |
| **Poster Stack × Pastel Soft Tech** | **Product Pedestal × Control Room** | **Salon Hanging × Museum Editorial** |

| Architecture | Personal finance | Specialty coffee |
| --- | --- | --- |
| [![Harrow Field](docs/previews/architecture.jpg)](https://urlhearts.github.io/ui-skill/demos/architecture/) | [![Tandem](docs/previews/finance.jpg)](https://urlhearts.github.io/ui-skill/demos/finance/) | [![Half Light Coffee](docs/previews/coffee.jpg)](https://urlhearts.github.io/ui-skill/demos/coffee/) |
| **Archive Grid × Quiet Luxury** | **Chapter Route × Neo Swiss** | **Product Pedestal × Warm Editorial** |

## Install

Install globally for Codex:

```bash
npx skills add urlhearts/ui-skill --skill ui-skill -g -y
```

Install for several agents at once:

```bash
npx skills add urlhearts/ui-skill \
  --skill ui-skill \
  --agent codex claude-code cursor gemini-cli opencode \
  -g -y
```

Install for every supported agent:

```bash
npx skills add urlhearts/ui-skill --skill ui-skill --agent '*' -g -y
```

Then start a new agent task and invoke `$ui-skill` with a product idea.

### Codex's native GitHub installer

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo urlhearts/ui-skill \
  --path skills/ui-skill
```

### Manual installation

Copy only the skill directory, not the repository root:

```bash
git clone https://github.com/urlhearts/ui-skill.git /tmp/ui-skill-repo
cp -R /tmp/ui-skill-repo/skills/ui-skill ~/.codex/skills/ui-skill
```

Use `~/.claude/skills/ui-skill` for Claude Code or `~/.agents/skills/ui-skill` for agents that share the standard global skill directory. See [docs/installation.md](docs/installation.md) for the full matrix.

## What it does

```text
one-sentence request
  -> structured brief + evidence
  -> confidence gate
  -> pattern / principle / style / fingerprint retrieval
  -> DesignSpec
  -> DESIGN.md + prompt.md
  -> 6-8 connected routes with substantive content
  -> browser audit + interaction test + screenshot review
```

When the request is ambiguous, the skill stops at **2-3 candidate directions** instead of forcing an unrelated template onto the problem.

## Design defaults

| Area | Default |
| --- | --- |
| Interface language | **English**; Chinese requires an explicit request |
| Site scope | **6-8 real routes** for a standard website |
| Page depth | At least **4 substantive sections** per route |
| Compact mode | 4-5 routes only with explicit user evidence |
| Low confidence | Candidate directions only; no site build |
| Context budget | 3-5 patterns, 2-3 principles, 1 style, 1 negative pattern, max 3 fingerprints per direction |

## Why fingerprints instead of template dumps?

The original 303-template corpus is valuable because it captures many distinct spatial and visual ideas. Copying all 303 documents into the context would be expensive, inconsistent, and likely to collapse into superficial imitation.

A fingerprint keeps only design-bearing signals: silhouette, anchor object, composition family, depth behavior, shape grammar, material treatment, typography behavior, visual motif, and anti-patterns. Pattern cards decide **what the page must communicate**; fingerprints decide **how the composition can feel different**. The skill combines the two rather than reproducing a source template.

Template source documents, extracted prompts, source copy, brands, images, fonts, icons, and code are not included in the runtime package.

Every fingerprint is browsable in the **[303-entry template catalog](docs/template-catalog.md)**, grouped into 18 composition families.

## Anti-convergence by construction

Copyable examples are the fastest way to make seven landing pages look like one. This skill removes that failure mode at three layers:

1. **No complete sample layouts.** Reference cards state constraints, rejected moves, and spatial attributes; they never supply a page skeleton to reproduce.
2. **A required reuse ledger.** Every direction records exactly which of five dimensions came from which source (`outline`, `anchor_object`, `information_order`, `navigation`, `interaction`). One source can own at most two dimensions, `complete_layout` must be `false`, and every build needs open slots, new moves, and at least one rejected source move.
3. **Batch rotation and gates.** `--history` records only the composition family, an anonymous brief id, and a timestamp. Later briefs rotate toward least-used viable families. `reuse_audit.py` and `regression_report.py` fail a batch when the first direction is overused, one family exceeds 50%, a six-plus batch has fewer than three families, or any direction lacks a reuse budget.

The page-level regression covers seven food and hospitality briefs. Each generated a six-route site with 30+ sections; all seven are classified `composed`, the 21 home-page pairs contain **0 structural near-duplicates**, and four composition families appear. Browser checks report **63 checks, 0 failures, 14 manual visual-review items**. This is evidence from a controlled renderer driven by the real retrieval and ledger, not a claim that every free-form agent build is automatically diverse.

## Requirements

- Python 3.10+
- `pytest` for the test suite
- Playwright with Firefox or WebKit for browser audit; optional only if you do not need browser verification

The core brief, retrieval, design contract, and prompt generation use the Python standard library only.

## Verify locally

```bash
npx skills add urlhearts/ui-skill --skill ui-skill -g -y
export SKILL_DIR="$HOME/.codex/skills/ui-skill"
python3 -m pytest "$SKILL_DIR/tests" -q
```

Expected result:

```text
119 passed
```

Validate the portable skill structure with Codex's bundled validator:

```bash
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" \
  "$SKILL_DIR"
```

Expected result:

```text
Skill is valid!
```

## Repository layout

```text
.
├── skills/
│   └── ui-skill/          # installable skill
│       ├── SKILL.md
│       ├── agents/
│       ├── knowledge/
│       ├── references/
│       ├── scripts/
│       ├── tests/
│       └── provenance/
├── docs/
└── .github/workflows/
```

`provenance/` is for development-time attribution and coverage auditing; it is not loaded during normal generation.

## Documentation

- [Skill usage and internals](skills/ui-skill/README.md)
- [Installation matrix](docs/installation.md)
- [Changelog](skills/ui-skill/CHANGELOG.md)

## License and attribution

This project is distributed under **CC BY-NC 4.0**. The design-space research refers to [liyupi/awesome-vibe-coding-websites](https://github.com/liyupi/awesome-vibe-coding-websites), which is also licensed under CC BY-NC 4.0. The source corpus is not included. See [NOTICE.md](skills/ui-skill/NOTICE.md) and [LICENSE](LICENSE) for attribution and scope.

Commercial licensing requires separate permission from the relevant rights holders.
