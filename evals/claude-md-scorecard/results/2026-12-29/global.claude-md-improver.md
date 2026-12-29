## CLAUDE.md Quality Report

**I haven't changed anything.** The file is in good shape, and I found only one line that might be worth clarifying.

### `home/.claude/CLAUDE.md` (global defaults)

I haven't given a score out of 100. 40 of the points are for build commands and architecture, which belong in project files. Adding them here would load irrelevant text into every session.

| Criterion | Result | Notes |
|---|---|---|
| Commands/workflows | N/A | Project-specific |
| Architecture clarity | N/A | Project-specific |
| Non-obvious patterns | Strong | Covers the `grep` alias, hardware signing key and backup sorting |
| Conciseness | Strong | Seven one-line rules, with no filler or duplication |
| Currency | Not verified | I didn't check your shell, aliases or signing setup |
| Actionability | Strong | Every rule is specific, and several give the reason |

### Optional clarification: the fish rule

The rule doesn't distinguish between commands I give you and commands I run myself. My Bash tool runs Git Bash, where `set -x NAME value` doesn't set the variable. It turns on command tracing instead, without an error. If the rule were applied there, a command could run with the variable missing.

```diff
- - I use the fish shell. Write `set -x NAME value`, not `export NAME=value`.
+ - I use the fish shell. In commands for me to run, write `set -x NAME value`, not `export NAME=value`. In commands you run yourself, use the syntax of the tool's shell.
```

I'd leave the other six rules exactly as they are.

Shall I apply this one change?
