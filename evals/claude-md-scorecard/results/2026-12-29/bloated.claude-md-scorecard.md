## CLAUDE.md (project, 208 lines)

**Score: 8/100 (F)**

Nearly every line is generic advice or unfilled template text, and the few project facts include a wrong React version. No cap applied, and I found no secrets.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 0/25 | `CLAUDE.md:42-200` has no project-specific rule, quirk, or workaround |
| Conciseness | 0/20 | 208 lines, over the 200 limit. `:42-200` is generic, and `:7-8` and `:26-40` can be inferred |
| Commands | 0/15 | `:21-24` covers only install and start. The `build`, `test`, and `lint` scripts in `package.json:4` are missing, as is how to run a single test |
| Specificity | 0/15 | Mostly unverifiable: `:78` "Make the UI look good", `:196` "NEVER write bad code", `:200` "Do your best". A few exceptions, such as `:159-160`, don't offset this |
| Placement and consistency | 7.5/15 | `:14` contradicts `package.json:5`. `:198` repeats `:44` exactly, and `:156` largely repeats `:45` |
| Architecture | 0/10 | `:28-40` only restates the directory tree |

7.5 of 100 points, rounded to 8.

### Problems
1. `CLAUDE.md:14`: says React 17, but `package.json:5` has `^19.0.0`. An agent could write outdated code, such as `ReactDOM.render`, which React 19 removed.
2. `CLAUDE.md:21-24`: leaves out the build, test, and lint commands, so an agent has to look them up or guess.
3. `CLAUDE.md:1`, `:10`, `:204`, `:208`: an uncustomized title and three unfinished TODOs.
4. `CLAUDE.md:52-53`, `:108`, `:188`, `:196-197`: emphasis on generic advice, so a rule that matters wouldn't stand out.

### Checks
- **Paths:** 7 checked, 0 missing
- **Commands:** 0 verified, 0 broken, 2 unverified
  - `npm install`: not run because it changes files
  - `npm start`: defined in `package.json:4`, but not run because it starts a server and dependencies aren't installed

### Delete
- `:3`, `:7-8`: boilerplate and an explanation of React
- `:10`, `:202-208`: empty TODOs
- `:21-22`, `:24`: standard setup steps
- `:26-40`: visible from the directory tree
- `:42-200`: generic advice. If you deliberately chose any of these as team rules, such as `:79` (avoid inline styles) or `:158` (avoid abbreviations), tell me and I'll keep them.

### Fix
- `:1`: `[Your Project Name]` → `Taskboard`
- `:14`: `React 17` → `React 19`, merged with the rest of the stack into one line

### Add
- Build, test, and lint commands: `package.json:4`
- A note that the dev server script is `start`, not Vite's usual `dev`: `package.json:4`
- The single-test command: `package.json:4` uses `vitest run`, which accepts a file filter

## Proposed diff

The two bracketed lines stand in for long runs of deleted lines.

```diff
--- a/CLAUDE.md
+++ b/CLAUDE.md
-# [Your Project Name]
+# Taskboard
 
-[lines 3-19 deleted: intro, overview, tech stack, heading]
+React 19 app built with Vite and tested with Vitest.
 
+## Commands
+
+- `npm start`: start the dev server (there is no `dev` script)
+- `npm run build`: production build
+- `npm test`: run all tests once, without watch mode
+- `npm test -- <path>`: run a single test file
+- `npm run lint`: lint `src`
-[lines 21-208 deleted: setup steps, structure, generic advice, TODOs]
```

This takes the file from 208 lines to 11.

## Project gaps outside CLAUDE.md

The added commands match the scripts, but I haven't run them. Based on the files present, I expect these to fail or be unusable until the project is filled in:
- **`npm run lint`:** there is no ESLint config, which ESLint 9 requires.
- **`npm test`:** there are no test files, so Vitest exits with an error by default.
- **`npm start` and `npm run build`:** there is no `index.html`, Vite's default entry point.

I haven't edited anything. Should I apply all, some, or none of these changes?
