# ledger-sync

Imports bank statements and reconciles them with the ledger.

## Commands

- Run all tests with `make test`.
- Run one test with `python -m pytest tests/test_match.py -k amount`.
- Type-check with `make typecheck` before you finish a change.
- `make deploy` publishes the package.

## Code

- Indent Python with 4 spaces.
- Statement parsing lives in `src/ledger/legacy_parser.py`. Start there when a bank changes its format.
- `src/ledger/match.py` pairs entries by amount and date. It allows two days of difference, because banks post on weekends.
- Amounts are `Decimal`. Never use `float`: a rounding error of one cent blocks the monthly close.

## Tests

- Use `unittest` only. Don't use pytest, because the build image doesn't have it.
- Indent all Python files with tabs, including tests.
