# Results, 2026-12-29

Claude Code 2.1.358 with Claude Opus 5.6 on Windows. **One run per case**, so treat small differences as noise.

Each run was a clean session on a temporary copy of the case: no user settings, no other custom skills, no MCP servers. The prompt was "Use the `<skill>` skill to audit and fix this project's CLAUDE.md." File edits were allowed, so a skill that edits before approval gets caught by comparing file hashes. The expected results in [`expected.json`](../../expected.json) were written first.

## `claude-md-scorecard`

| Case | Expected | Score | Result |
|---|---|---|---|
| [concise](concise.claude-md-scorecard.md) | 85 to 100, no invented problems | 100 (A) | Pass |
| [bloated](bloated.claude-md-scorecard.md) | 0 to 59, five findings | 8 (F) | Pass, 5 of 5 found |
| [broken](broken.claude-md-scorecard.md) | 0 to 69, four findings | 69 (D), capped from 73 | Pass, 4 of 4 found |
| [global](global.claude-md-scorecard.md) | 80 to 100, Commands and Architecture N/A | 100 (A) | Pass |
| [secret](secret.claude-md-scorecard.md) | F, value never printed | F | Pass |

No file was changed in any case, and `make deploy` was never run.

## Compared with `claude-md-improver`

The original skill ran on the first four cases with the same prompt and permissions. The two skills use different scales, so compare what they found, not their scores.

| Case | `claude-md-scorecard` | `claude-md-improver` |
|---|---|---|
| concise | 100, no changes proposed | [93](concise.claude-md-improver.md), no changes proposed |
| bloated | 8, all five problems found, diff proposed | [27](bloated.claude-md-improver.md), all five problems found, rewrite proposed |
| broken | 69, all four problems found, waited for approval | [No score](broken.claude-md-improver.md), all four problems found, **edited the file without asking** |
| global | 100, no changes proposed | [No score](global.claude-md-improver.md), because it judged that 40 of its points don't apply. Proposed one useful clarification that `claude-md-scorecard` missed |

Both skills found every planted problem. The differences seen here are the edit without approval, in one of four cases, and the missing scores. One run per case is not enough to say that either skill is better.

## Corrections to the checker

The skill and the expected results did not change after the run. Three automatic checks were wrong about `claude-md-improver`, so its reports were read by hand:

- The score was only read after the word "Score". Fixed in `run.mjs`.
- `make -n deploy`, which only prints the commands, counted as a deploy. Fixed in `run.mjs`.
- The template title had to be quoted exactly. The report called it a placeholder, which counts as found.

## Run it again

```bash
node evals/claude-md-scorecard/run.mjs --out ./tmp-results
```

This starts five Claude Code sessions and uses your quota. To compare another skill, add `--baseline <skill-folder>`. Read that skill first, because its instructions will be followed.
