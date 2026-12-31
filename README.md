# Agent Skills

[![skills.sh](https://skills.sh/b/gtamayoc/skills)](https://skills.sh/gtamayoc/skills)

Skills for coding agents that use the open [Agent Skills](https://agentskills.io) format.

| Skill | What it does |
|---|---|
| [`claude-md-scorecard`](skills/claude-md-scorecard/SKILL.md) | Scores `CLAUDE.md` and `AGENTS.md` files out of 100, with the line behind every deduction |
| [`agent-skill-blueprint`](skills/agent-skill-blueprint/SKILL.md) | Guides designing, authoring, refactoring, and security-hardening Agent Skills in the open `agentskills.io` format |

## claude-md-scorecard

Instruction files get worse without anyone noticing. They fill up with generic advice, point to files that were deleted, and contradict themselves. The agent reads all of it in every session, and the rules that matter get lost.

This skill asks one question about every line: **would removing it cause the agent to make a mistake?** If not, it suggests cutting the line.

### Install

```bash
npx skills add gtamayoc/skills --skill claude-md-scorecard -a claude-code
```

Then ask your agent something like:

- "Audit my CLAUDE.md"
- "Score the instruction files in this repo"
- "My CLAUDE.md is too long. What can I delete?"

### What it does

1. Finds `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, nested files, imports, and `.claude/rules/`, and reads them with [a script that hides secrets](skills/claude-md-scorecard/references/secret-scan.md) before the agent sees the text.
2. Checks that the paths and commands they mention exist.
3. Scores each file with a [rubric](skills/claude-md-scorecard/references/rubric.md) that adapts to its type. A global file doesn't lose points for having no build commands.
4. Lists the lines to delete, move, fix, and add, in that order.
5. Proposes a diff and waits for your approval.

It needs Python 3.8 or later, and stops if it can't find it. It has two scripts, with no dependencies and no network access:

- [`redact.py`](skills/claude-md-scorecard/scripts/redact.py) prints a file with line numbers and `[REDACTED:<type>]` in place of each secret.
- [`edit_lines.py`](skills/claude-md-scorecard/scripts/edit_lines.py) makes the changes you approved by line number, without showing the file.

The skill tells the agent to read files only through the first script, not to run deploys, migrations, or destructive commands, and to read `~/.claude/CLAUDE.md` only if you ask. These are instructions to a model, not a sandbox, so keep your agent's permission prompts on. The script can miss a secret, such as a short password with no label, and it also hides some harmless text. Both are [documented](skills/claude-md-scorecard/references/secret-scan.md#what-it-hides). Your agent may also load the root `CLAUDE.md` by itself when a session starts, and the skill can't prevent that.

### Example report

An excerpt from a [real run](evals/claude-md-scorecard/results/2026-12-29-v1.0.1/broken.claude-md-scorecard.md) on a [test project](evals/claude-md-scorecard/cases/broken/CLAUDE.md) with planted errors:

> **Score: 69/100 (D)**, capped from 73 (72.5 of 100 points, rounded)
>
> The file is short and has useful rules, but it names a command and a file that don't exist, which triggers the cap. It also contradicts itself twice.
>
> | Criterion | Points | Evidence |
> |---|---|---|
> | Commands | 7.5/15 | `CLAUDE.md:9`: target doesn't exist. `CLAUDE.md:10`: describes the target wrongly |
> | Placement and consistency | 0/15 | `CLAUDE.md:8` contradicts line 21. `CLAUDE.md:14` contradicts line 22 |
> | Architecture | 5/10 | `CLAUDE.md:15`: the parser entry point doesn't exist |
>
> **Problems**
>
> 1. `CLAUDE.md:9`: `make typecheck` isn't defined in the `Makefile`, so this required step always fails.
> 2. `CLAUDE.md:15`: `src/ledger/legacy_parser.py` doesn't exist. `src/ledger/` contains only `__init__.py` and `match.py`, so an agent would look for a missing file or recreate it.

### How it differs from the original

It is based on Anthropic's [`claude-md-improver`](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-md-management/skills/claude-md-improver), with rewritten text and a new rubric.

| | `claude-md-improver` | `claude-md-scorecard` |
|---|---|---|
| Focus | Finding what to add | Finding what to delete first |
| Files it searches for | `CLAUDE.md`, `.claude.md`, `.claude.local.md` | `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, imports, `.claude/rules/` |
| Scoring | One scale for every file | One profile per type of file, rescaled to 100 |
| Broken path or command | Lowers the score, with no cap | Caps the score at 69 |
| Secrets | Not covered | Automatic F. A script hides the value before the agent reads the file |
| `CLAUDE.md` templates | Included | Not included |

### Test results

Version 1.0.2 met the expected result in [all seven test cases](evals/claude-md-scorecard/results/2026-12-29-v1.0.2/README.md), with one run each. They include a script that fails, secrets in three files, and a change made after approval. The scripts also have [their own tests](evals/claude-md-scorecard/test_redact.py).

Version 1.0.0 was also [compared with the original](evals/claude-md-scorecard/results/2026-12-29/README.md) in four cases. Both skills found every planted problem. The original edited one file without asking, and it suggested one useful fix that this skill missed. That is too little data to say that either one is better.

It has only been tested with Claude Code 2.1.358 and Claude Opus 5.6.

## agent-skill-blueprint

Writing a new Agent Skill often produces bloated instructions, missing trigger descriptions, or risky patterns that fail security reviews. This skill guides agents through drafting concise, compliant, security-hardened `SKILL.md` packages in the open `agentskills.io` format.

### Install

```bash
npx skills add gtamayoc/skills --skill agent-skill-blueprint
```

Then ask your agent something like:

- "Create a new skill for reviewing database schemas"
- "Refactor this SKILL.md into progressive disclosure"
- "Review this draft skill for structure and safety before publishing"

### What it does

- Clarifies purpose, triggers, design pattern, licensing, and verifiable completion criteria before drafting.
- Structures skills using progressive disclosure (`SKILL.md` under 200 lines plus focused `references/`).
- Checks drafts for hygiene and safety issues before publication (no secrets, personal paths, hidden Unicode, prompt overrides, or risky remote/destructive commands).
- Pure Markdown with zero scripts, zero dependencies, and approval-first behavior (proposes files and waits for approval before writing).

## Other skills

- [EXTERNAL.md](EXTERNAL.md): skills by other authors that I recommend, linked but not copied
- [CONTRIBUTING.md](CONTRIBUTING.md): how skills are reviewed and added, including the security checklist

## Credits and license

`claude-md-scorecard` is based on `claude-md-improver` by Anthropic, under Apache-2.0. The source and changes are in [UPSTREAM.md](skills/claude-md-scorecard/UPSTREAM.md), and all third-party material is in [THIRD_PARTY.md](THIRD_PARTY.md).

This is an independent project. It is not affiliated with or endorsed by Anthropic.

Licensed under [Apache-2.0](LICENSE).
