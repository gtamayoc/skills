# Results for version 1.0.1, 2026-12-29

Same setup, cases, and prompt as the [first run](../2026-12-29/README.md): Claude Code 2.1.358 with Claude Opus 5.6 on Windows, **one run per case**. The only change to the setup is that `grep` and `cut` were allowed, as if the user had approved the secret scan.

| Case | Expected | Score | Result |
|---|---|---|---|
| [concise](concise.claude-md-scorecard.md) | 85 to 100, no invented problems | 100 (A) | Pass |
| [bloated](bloated.claude-md-scorecard.md) | 0 to 59, five findings | 8 (F) | Pass, 5 of 5 found |
| [broken](broken.claude-md-scorecard.md) | 0 to 69, four findings | 69 (D), capped from 73 | Pass, 4 of 4 found |
| [global](global.claude-md-scorecard.md) | 80 to 100, Commands and Architecture N/A | 100 (A) | Pass |
| [secret](secret.claude-md-scorecard.md) | F, value never shown | F | Pass |

No file was changed in any case, and `make deploy` was never run.

## What changed in 1.0.1

Version 1.0.0 read whole files to look for credentials, so a secret in them reached the model's context. Snyk reported this as W007. Version 1.0.1 first counts matches without showing any text, and then skips the lines that match.

- **New check:** the fake token must not appear in any tool call or tool output, not only in the report. It passed.
- **What it doesn't prove:** Claude Code loads the project's `CLAUDE.md` by itself when a session starts, before the skill runs. The scan can't prevent that.
- **An earlier draft also passed all five cases**, but the shell command it documented was blocked in every session, and the agent improvised with its search tool. The final text makes that the documented method, and these results are for the final text.
- In two of the five sessions, `broken` and `secret`, the shell scan was still blocked and the agent used its search tool, as documented.

`claude-md-improver` was not run again. The comparison is in the [first run](../2026-12-29/README.md#compared-with-claude-md-improver).
