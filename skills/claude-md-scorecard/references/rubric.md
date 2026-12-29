<!-- Modified from claude-md-improver (references/quality-criteria.md) by Anthropic (Apache-2.0). New criteria, weights, gate, and profiles. See ../UPSTREAM.md. -->

# Rubric

**Core test for every line:** would removing it cause the agent to make a mistake? If not, cut it.

## 1. Accuracy gate

Check this before scoring. The types come from the last line that `redact.py` prints. See [secret-scan.md](secret-scan.md).

| Finding | Effect |
|---|---|
| Broken command or nonexistent path | Score capped at 69 |
| Secret: a `private-key` or a named token format | Automatic F. Report only its line and type |
| Possible secret: `url-credentials`, `assignment`, or `random` | Score what is visible and mark the score as provisional. If the user confirms that it is a secret, F. If not, remove the mark |
| `redact.py` failed for the file | No score. Stop and tell the user |
| Command that was not run | Report it as "unverified", not as broken. No effect on the score |

## 2. Criteria

Total: 100 points. Give each criterion one of three values:

- **Full:** meets all points
- **Half:** one clear gap, or several small ones while the criterion is still mostly met
- **Zero:** absent or mostly failing

| # | Criterion | Points | What earns full points |
|---|---|---|---|
| 1 | Conventions and gotchas | 25 | Project-specific rules, quirks, and workarounds, with the reason when it isn't obvious |
| 2 | Conciseness | 20 | Under 200 lines, no generic advice, and nothing the agent can easily infer from the code |
| 3 | Commands | 15 | Exact build, test, and lint commands, with non-obvious flags, prerequisites, and how to run a single test |
| 4 | Specificity | 15 | Instructions concrete enough to verify |
| 5 | Placement and consistency | 15 | No contradictions or duplicates. Path-specific rules in `.claude/rules/`, procedures in skills, and hard requirements in hooks |
| 6 | Architecture | 10 | Entry points, module relationships, and decisions that aren't evident from the directory tree |

Notes on applying them:

- Deduct for one problem under one criterion only, the one it fits best.
- "Generic advice" would be true in any repository, such as "write clean code". "Inferable" is what one look at the code or a manifest shows, such as a dependency list.
- "Verifiable" means that two reviewers would agree on whether the instruction was followed. "Use 2-space indentation" passes. "Format code properly" does not.
- A hook suits a requirement that must hold every time and that a script can check. Suggest one, but do not deduct just because a rule could also be a hook.
- Block-level HTML comments are removed before Claude Code loads the file, so do not count them toward its length.

## 3. Profiles

Mark criteria that don't apply as **N/A**, not as zero.

| Profile | Criteria |
|---|---|
| project | All six |
| global | Commands and Architecture are N/A |
| nested, local, rule | Score only what matters for that scope. Commands and Architecture are N/A unless the file covers them or that folder has its own |

- Don't penalize a nested, local, or rule file for leaving out content that belongs in the root file.
- For a global file, "conventions" means the person's own preferences and environment. Don't ask it to name project details, and don't suggest adding commands.
- If a project really has nothing to build, test, or lint, mark Commands as N/A and say why.

**Rescale:** `score = points earned / points available × 100`, rounded to the nearest whole number. For a global file, 75 points are available, so 67.5 earned gives a score of 90.

Apply the cap of 69 after rescaling.

## 4. Grades

| Grade | Score |
|---|---|
| A | 90-100 |
| B | 80-89 |
| C | 70-79 |
| D | 60-69 |
| F | Below 60, or a confirmed secret in the file |

## 5. Red flags

These point to where to look. Deduct for them under the criterion they affect.

- Unfinished TODOs
- Template text that was never customized
- Outdated versions, compared with the manifest or lockfile
- Long files split with `@imports`: imports still load in full, so this saves no context
- Emphasis everywhere, so nothing stands out
- An `AGENTS.md` that never loads because a `CLAUDE.md` exists and doesn't import it
