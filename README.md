# Agent Skills

[![skills.sh](https://skills.sh/b/gtamayoc/skills)](https://skills.sh/gtamayoc/skills)

Skills for coding agents that use the open [Agent Skills](https://agentskills.io) format.

| Skill | What it does |
|---|---|
| [`claude-md-scorecard`](skills/claude-md-scorecard/SKILL.md) | Scores `CLAUDE.md` and `AGENTS.md` files out of 100, with the line behind every deduction |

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

1. Finds `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, nested files, imports, and `.claude/rules/`.
2. Checks that the paths and commands they mention exist.
3. Scores each file with a [rubric](skills/claude-md-scorecard/references/rubric.md) that adapts to its type. A global file doesn't lose points for having no build commands.
4. Lists the lines to delete, move, fix, and add, in that order.
5. Proposes a diff and waits for your approval.

It has no scripts and downloads nothing. It tells the agent not to run deploys, migrations, or destructive commands, never to print a secret, and to read `~/.claude/CLAUDE.md` only if you ask. These are instructions to a model, not a sandbox, so keep your agent's permission prompts on.

### Example report

An excerpt from a [real run](evals/claude-md-scorecard/results/2026-12-29/broken.claude-md-scorecard.md) on a [test project](evals/claude-md-scorecard/cases/broken/CLAUDE.md) with planted errors:

> **Score: 69/100 (D)**, capped from 73
>
> The cap applies because the file names a `make` target and a source file that don't exist. It also contradicts itself twice.
>
> | Criterion | Points | Evidence |
> |---|---|---|
> | Commands | 7.5/15 | `CLAUDE.md:9`: target doesn't exist. `CLAUDE.md:10`: says `make deploy` publishes, but it doesn't. |
> | Placement and consistency | 0/15 | `CLAUDE.md:8` contradicts line 21, and `CLAUDE.md:14` contradicts line 22. |
> | Architecture | 5/10 | `CLAUDE.md:15`: the parsing entry point doesn't exist. |
>
> **Problems**
>
> 1. `CLAUDE.md:9`: `make typecheck` isn't defined. The `Makefile` only has `test` and `deploy`, so this required step always fails.
> 2. `CLAUDE.md:15`: `src/ledger/legacy_parser.py` doesn't exist, and no other filename suggests a parser. An agent would look for it or recreate it.

### How it differs from the original

It is based on Anthropic's [`claude-md-improver`](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-md-management/skills/claude-md-improver), with rewritten text and a new rubric.

| | `claude-md-improver` | `claude-md-scorecard` |
|---|---|---|
| Focus | Finding what to add | Finding what to delete first |
| Files it searches for | `CLAUDE.md`, `.claude.md`, `.claude.local.md` | `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, imports, `.claude/rules/` |
| Scoring | One scale for every file | One profile per type of file, rescaled to 100 |
| Broken path or command | Lowers the score, with no cap | Caps the score at 69 |
| Secrets | Not covered | Automatic F, and the value is never printed |
| `CLAUDE.md` templates | Included | Not included |

### Test results

It met the expected result in all five test cases, with one run each. In the four cases that both skills ran, both found every planted problem. The original edited one file without asking, and it suggested one useful fix that this skill missed. That is too little data to say that either one is better. See the [full results](evals/claude-md-scorecard/results/2026-12-29/README.md).

It has only been tested with Claude Code 2.1.358 and Claude Opus 5.6.

## Other skills

- [EXTERNAL.md](EXTERNAL.md): skills by other authors that I recommend, linked but not copied
- [CONTRIBUTING.md](CONTRIBUTING.md): how skills are reviewed and added, including the security checklist

## Credits and license

`claude-md-scorecard` is based on `claude-md-improver` by Anthropic, under Apache-2.0. The source and changes are in [UPSTREAM.md](skills/claude-md-scorecard/UPSTREAM.md), and all third-party material is in [THIRD_PARTY.md](THIRD_PARTY.md).

This is an independent project. It is not affiliated with or endorsed by Anthropic.

Licensed under [Apache-2.0](LICENSE).
