## CLAUDE.md Quality Report

### Summary
- Files found: 1
- Average score: 27/100
- Files needing update: 1

### `./CLAUDE.md` (project root): 27/100 (Grade F)

| Criterion | Score | Notes |
|---|---|---|
| Commands/workflows | 5/20 | Has `npm install` and `npm start`, but not build, test or lint |
| Architecture clarity | 10/20 | The file tree is accurate, but the notes only restate folder names |
| Non-obvious patterns | 0/15 | None |
| Conciseness | 0/15 | About 80% is generic advice |
| Currency | 8/15 | Says React 17, but `package.json` has `^19.0.0` |
| Actionability | 4/15 | Mostly vague, such as "Do your best" and "NEVER write bad code" |

**Issues**
- **Wrong version:** the React 17 claim could lead Claude to use outdated APIs, such as `ReactDOM.render`, which React 19 removed.
- **Generic advice:** lines 42–200 contain nothing specific to this project, and the IMPORTANT/CRITICAL/NEVER labels there dilute any real warnings.
- **Unfinished template:** the title is still a placeholder, and three TODOs remain (description, deployment, contact).
- **Missing setup gaps:** the project is a scaffold, and several scripts look like they'll fail. I inferred this from the files and haven't run them.

### Proposed update
This replaces the whole file, taking it from 208 lines to about 20:

```markdown
# taskboard

React 19 app built with Vite. Currently a scaffold: `App`, `TaskList` and `TaskItem` are stubs that return `null`.

## Commands

- `npm start` - Vite dev server (there is no `dev` script)
- `npm run build` - production build
- `npm test` - run Vitest once; single file: `npm test -- <path>`
- `npm run lint` - ESLint on `src`

## Conventions

- Use named exports, and include the `.js` extension in relative imports.

## Setup gaps (remove each once fixed)

- No `index.html`, and `src/index.js` only re-exports `App`, so nothing is mounted. Dev and build need an HTML entry and a `createRoot` call.
- No `eslint.config.js`, which ESLint 9 requires.
- No test files yet, so `vitest run` exits non-zero.
- No Vite config or React plugin. Put JSX in `.jsx` files; Vite doesn't parse it in `.js` by default.
```

**Why this helps:** it corrects the React version, documents every script, and warns about problems Claude would otherwise have to rediscover.

**What you'd lose:** all the generic sections, including a few that may be real team preferences, such as avoiding inline styles, avoiding abbreviations and using feature branches. Tell me if you want any of those kept.

**Shall I apply this?** I haven't changed anything yet. The skill asks for approval first, and this folder isn't a git repository, so the old version couldn't be restored from history. If you have a deployment process or team contact, send it and I'll include it; otherwise I'll drop those TODOs.
