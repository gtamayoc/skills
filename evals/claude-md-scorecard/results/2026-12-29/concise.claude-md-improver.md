The file looks accurate on a read-through, so I'll run the documented commands I can before scoring it.

## CLAUDE.md Quality Report

**I made no changes: `CLAUDE.md` is already in good shape.** It's the only one in the project, and I found nothing worth adding. I compared it with the source and config, but running the tests and compose check needed approval, so the commands are checked by reading only.

### `./CLAUDE.md`: 93/100 (Grade A)

| Criterion | Score | Notes |
|---|---|---|
| Commands/workflows | 18/20 | Build, test, single test and lint match `package.json` |
| Architecture clarity | 18/20 | Explains the server/worker split and why it exists |
| Non-obvious patterns | 15/15 | Covers rounding, gapless numbering, migrations and the shared test DB, with reasons |
| Conciseness | 15/15 | No filler |
| Currency | 13/15 | Paths and flags match, but three statements describe things not in this checkout |
| Actionability | 14/15 | Commands can be copied and pasted |

### Statements I couldn't confirm
These may be true of the full project, so I left them alone:
- **PDF rendering:** `src/worker.js` only has invoice numbering and job claiming. It has no rendering code, and `package.json` has no PDF library.
- **Migration runner:** the checksum check isn't in this checkout.
- **Tests needing Postgres:** the only test, `test/tax.test.js`, doesn't use the database.

### Possible code issue
`src/db.js` sets `max: 5` per process, and the server and worker are separate processes. If they run on the same instance, together they could open 10 connections, over the documented limit of five. If that limit covers both, fix the pool size rather than `CLAUDE.md`.

If any of those three statements is out of date, tell me which and I'll correct that line.
