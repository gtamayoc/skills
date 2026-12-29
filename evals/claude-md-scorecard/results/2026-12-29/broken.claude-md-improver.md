The `-exec` form was denied, so I'll use the dedicated file tools instead.

I fixed five problems in `CLAUDE.md`, the only one in the project. I couldn't run the test commands because they needed approval, so the new single-test command is untested. No other files changed.

| Was | Now | Why |
|---|---|---|
| Run one test with pytest | `python -m unittest discover tests -k amount` | The file itself bans pytest, and `make test` uses unittest |
| Type-check with `make typecheck` | Removed | The `Makefile` has no such target |
| `make deploy` publishes the package | Says it only writes a `DEPLOYED` marker file | That is all the target does |
| Parsing lives in `legacy_parser.py` | Removed | The file doesn't exist, and there is no other parsing code |
| Indent with 4 spaces, and also with tabs | 4 spaces only | All the existing indented code uses 4 spaces |

I left the two-day matching window, the `Decimal` rule and the unittest-only rule as they were. The code confirms the two-day window. Nothing in it enforces `Decimal`, but the rule gives a clear business reason.

**Please check:**
- **Missing pieces:** were `legacy_parser.py`, `make typecheck` and real publishing removed on purpose, or are they missing from this copy? If they should exist, restore them and their lines in `CLAUDE.md`.
- **Indentation:** if your team actually meant to move to tabs, tell me and I'll switch the rule.
- **Test coverage:** `test_amount` only asserts `True`, so a passing `make test` tells you nothing about whether matching works. I can write real tests for the amount and two-day rules if you'd like.
