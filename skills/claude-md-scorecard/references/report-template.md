<!-- Modified from claude-md-improver (report format in SKILL.md) by Anthropic (Apache-2.0). New layout. See ../UPSTREAM.md. -->

# Report template

Write the report in the user's language. Use one block per file, with the lowest score first. If there are several files, start with a table of file, profile, score, and grade.

Leave out a section that has nothing in it, except **Score**. Don't give an average across files, because it hides the bad ones.

```markdown
## <path> (<profile>, <n> lines)

**Score: <n>/100 (<grade>)**
<One sentence: the main reason for this score. If the cap or a secret decided it, say so.>

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | <n>/25 | <file:line and reason, or "Meets all points"> |
| Conciseness | <n>/20 | |
| Commands | <n>/15 or N/A | |
| Specificity | <n>/15 | |
| Placement and consistency | <n>/15 | |
| Architecture | <n>/10 or N/A | |

### Problems
1. `<file:line>`: <what is wrong and the mistake it would cause>

### Checks
- Paths: <n> checked, <n> missing
- Commands: <n> verified, <n> broken, <n> unverified

### Delete
- `<file:line or range>`: <reason>

### Move
- `<file:line>` to `<destination>`: <reason>

### Fix
- `<file:line>`: <current> → <corrected>

### Add
- <text to add>: <the repository file that shows it is needed>
```

Then show the diff and end with one question: apply all, some, or none of the changes?

## Special cases

- **Secret found:** replace the score line with `**Score: F (secret found)**`. In Problems, write `<file:line>: contains a <type>. Revoke and replace it.` Never show the value, not even partly.
- **Possible secret:** write `**Score: <n>/100 (<grade>)**, provisional`. In Problems, write `<file:line>: may contain a secret. I didn't open it. Please check it.`
- **Capped score:** show both numbers, such as `**Score: 69/100 (D)**, capped from 85`.
- **N/A criteria:** show the calculation, such as `67.5 of 75 points = 90`.
- **Nothing to change:** say so after the score, and skip the diff and the question.
- **Unverified commands:** list them with the reason. Don't put them under Problems.
