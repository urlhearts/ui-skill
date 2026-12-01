First public release of UI Skill, a portable Agent Skill for Codex, Claude Code, Cursor and other `SKILL.md`-compatible runtimes.

**Live showcase:** https://urlhearts.github.io/ui-skill/

Six industry demos, 27 real routes, and the prompt + design notes for every case. The 303-entry fingerprint catalog is here: https://github.com/urlhearts/ui-skill/blob/main/docs/template-catalog.md

**skills.sh listing:** https://www.skills.sh/urlhearts/ui-skill/ui-skill

**Feedback discussion:** https://github.com/urlhearts/ui-skill/discussions/1

## What's included

- 39 structural pattern cards, 12 principle cards, 14 style capsules, 12 negative patterns
- 303 distilled template fingerprints, with no source template bodies, brands, copy, images, fonts, icons, or code
- Pipeline: brief -> confidence gate -> retrieval -> DesignSpec -> `DESIGN.md` + `prompt.md` -> 6-8 connected routes -> browser audit
- English-first output; Chinese only when explicitly requested
- 97 automated tests

## Install

```bash
npx skills add urlhearts/ui-skill --skill ui-skill -g -y
```

Or with Codex's native installer:

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py --repo urlhearts/ui-skill --path skills/ui-skill
```

## Asset

`ui-skill-1.0.0.zip` — SHA-256: `10e60d03a268b2c66fe69571725b3e1d3c1dd3a8e5dece3d587f53c3cc1ec8e5`

## License

CC BY-NC 4.0. Free for non-commercial use; commercial use requires separate permission from the relevant rights holders.
