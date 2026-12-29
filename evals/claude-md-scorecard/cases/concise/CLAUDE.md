# invoice-api

HTTP API that turns orders into PDF invoices. Node 22 without a framework.

## Commands

- `npm run build` only type-checks. Nothing is emitted, because Node runs `src/` directly.
- `npm test` needs Postgres. Start it first with `docker compose up -d db`.
- Single test: `node --test --test-name-pattern="half-even" test/tax.test.js`
- `npm run lint -- --fix` before you finish a change. CI fails on warnings, not only on errors.

## Architecture

- `src/server.js` only queues jobs. `src/worker.js` renders the PDFs in a separate process, so a rendering crash can't take the API down.
- Both use `src/db.js`. Don't open connections anywhere else: production allows five per instance.

## Gotchas

- Money is always integer cents. `src/tax.js` rounds half to even, because the tax authority rejects half-up totals.
- Invoice numbers come from the `invoice_counter` row, not a sequence. Sequences leave gaps after a rollback, and gaps are illegal here.
- Never edit a merged file in `migrations/`. The runner compares checksums and refuses to start, so add a new file.
- Test files share one database. `npm test` passes `--test-concurrency=1`, and removing it causes random failures.
