# Installation

UI Skill follows the standard `skills/<name>/SKILL.md` repository layout, so it can be installed with the cross-agent [`skills`](https://www.npmjs.com/package/skills) CLI.

## Recommended install

Install globally for Codex:

```bash
npx skills add urlhearts/ui-skill --skill ui-skill -g -y
```

Install globally for several agents:

```bash
npx skills add urlhearts/ui-skill \
  --skill ui-skill \
  --agent codex claude-code cursor gemini-cli opencode \
  -g -y
```

Install for every detected agent:

```bash
npx skills add urlhearts/ui-skill --skill ui-skill --agent '*' -g -y
```

Project-local installation (omit `-g`) places the skill in the selected agent's project-level skill directory.

## Typical destination directories

| Agent | Global skill directory |
| --- | --- |
| Codex | `~/.codex/skills/ui-skill` or `~/.agents/skills/ui-skill` |
| Claude Code | `~/.claude/skills/ui-skill` |
| Cursor | `~/.agents/skills/ui-skill` |
| Gemini CLI | `~/.gemini/skills/ui-skill` |
| OpenCode | `~/.config/opencode/skills/ui-skill` |
| Cline / Zed / Warp | `~/.agents/skills/ui-skill` |

The `skills` CLI detects the exact destination for each supported agent. The table is a troubleshooting reference, not a replacement for the CLI.

## Codex native installer

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo urlhearts/ui-skill \
  --path skills/ui-skill
```

## Manual install

```bash
git clone https://github.com/urlhearts/ui-skill.git /tmp/ui-skill-repo
mkdir -p ~/.codex/skills
cp -R /tmp/ui-skill-repo/skills/ui-skill ~/.codex/skills/ui-skill
```

Do not copy the repository root as the skill directory. `SKILL.md` must be directly inside the installed skill folder.

## Verify the installation

```bash
export SKILL_DIR="$HOME/.codex/skills/ui-skill"
python3 -m pytest "$SKILL_DIR/tests" -q
```

Expected:

```text
119 passed
```

If you use the shared agent directory instead:

```bash
export SKILL_DIR="$HOME/.agents/skills/ui-skill"
python3 -m pytest "$SKILL_DIR/tests" -q
```

## Invoke

Start a new agent task after installation, then write something like:

```text
Use $ui-skill to design a boutique hotel website for design-minded travelers.
```

By default the interface language is English. Ask explicitly for Chinese or bilingual output if needed.
