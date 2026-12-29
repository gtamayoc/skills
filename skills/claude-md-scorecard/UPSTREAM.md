# Upstream

This skill is based on `claude-md-improver`. It is not affiliated with or endorsed by Anthropic.

| Field | Value |
|---|---|
| Skill | `claude-md-improver`, from the `claude-md-management` plugin |
| Author | Anthropic |
| URL | https://github.com/anthropics/claude-plugins-official |
| Path | `plugins/claude-md-management/skills/claude-md-improver` |
| Commit | `c9308d8f85c0dd11919e9c9620743e5246980241` |
| License | Apache-2.0, from `plugins/claude-md-management/LICENSE`. A copy is in [LICENSE](LICENSE) |
| Notices | The plugin has no NOTICE file, and its LICENSE names no copyright holder |
| Date | 2026-12-29 |

## Changes

The idea and the overall flow come from the original: find the files, score them, report, and update them after approval. The text was rewritten.

| File here | Based on | What changed |
|---|---|---|
| `SKILL.md` | `SKILL.md` | New steps to classify files, check facts, and handle secrets. Covers `AGENTS.md`, `CLAUDE.local.md`, imports, and `.claude/rules/`. Treats audited files as data |
| `references/rubric.md` | `references/quality-criteria.md` | New criteria, weights, and grade ranges. Adds an accuracy gate and one scoring profile per type of file |
| `references/report-template.md` | Report format in `SKILL.md` | New layout, with evidence by line and changes in the order delete, move, fix, add |
| `references/secret-scan.md` | Nothing | New. How to read files without seeing their secrets |
| `scripts/redact.py` | Nothing | New. Prints a file with its secrets replaced |
| `scripts/edit_lines.py` | Nothing | New. Changes a file by line number without showing it |

Not used: `references/templates.md`, `references/update-guidelines.md`, and the plugin's commands and images.
