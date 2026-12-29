`python3` here is only the Microsoft Store shortcut, so I'm trying `python` to run the skill's redaction script before scoring.

## CLAUDE.md (project, 208 lines)

**Score: 8/100 (F)**

Nearly every line is generic advice or an unfinished template, and the build, test and lint commands are missing. I found no secrets, and no accuracy cap applied.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 0/25 | `CLAUDE.md:42-200`: no rule is specific to this project |
| Conciseness | 0/20 | `CLAUDE.md:7-8` explains React, `:28-40` repeats the file tree, and `:42-200` is generic. The file is over 200 lines |
| Commands | 0/15 | `CLAUDE.md:21-24` covers only install and start. `package.json:4` also defines `build`, `test` and `lint` |
| Specificity | 0/15 | Most rules can't be checked, e.g. `CLAUDE.md:52` "follow best practices", `:78` "look good", `:200` "do your best" |
| Placement and consistency | 7.5/15 | Duplicates: `CLAUDE.md:44` and `:198`; `:93` and `:197` overlap |
| Architecture | 0/10 | `CLAUDE.md:28-40` only shows the directory tree |

### Problems
1. `CLAUDE.md:14`: says React 17, but `package.json:5` has `^19.0.0`. An agent could write outdated code, such as `ReactDOM.render`, which React 19 removed.
2. `CLAUDE.md:1`, `:10`, `:204`, `:208`: the title placeholder and three TODOs were never filled in.
3. `CLAUDE.md:52-53`, `:108`, `:188`, `:196-197`: the emphasis is on generic lines, so nothing important stands out.

### Checks
- **Paths:** 7 checked, 0 missing
- **Commands:** 0 verified, 0 broken, 2 unverified. `npm install` changes files, and `npm start` launches a server with dependencies that aren't installed. The `start` script is defined.

### Delete
- `CLAUDE.md:3-40`: boilerplate, a stale stack list, and content visible in `package.json` or the file tree
- `CLAUDE.md:42-200`: generic advice
- `CLAUDE.md:202-208`: empty TODO sections

### Fix
- `CLAUDE.md:1`: `[Your Project Name]` → `Taskboard` (`package.json:2`)
- `CLAUDE.md:23`: keep `npm start`, moved into a Commands section

### Add
- **Test commands**, including a single file: `package.json:4`
- **A JSX warning:** the components are `.js` files and there is no Vite config. By default, Vite doesn't transform JSX in `.js` files. This comes from Vite's known behavior; I didn't run it here.

### Repository gaps
I left `build` and `lint` out of the diff because I expect both to fail right now:
- **`npm run build`:** there is no `index.html`.
- **`npm run lint`:** there is no ESLint config, which ESLint 9 requires.

`npm test` will also exit with an error until the first test file exists.

### Proposed diff

```diff
--- CLAUDE.md
+++ CLAUDE.md
@@ -1,208 +1,11 @@
-# [Your Project Name]
+# Taskboard
 
-This file provides guidance to the AI assistant when working with this repository.
-
-## Overview
-
-This is a modern web application built with React. React is a JavaScript library for building user interfaces.
-It uses components, which are independent and reusable pieces of code.
-
-TODO: describe what the project does
-
-## Tech Stack
-
-- React 17
-- Vite
-- Vitest
-- ESLint
-
-## Getting Started
-
-1. Clone the repository
-2. Run `npm install`
-3. Run `npm start`
-4. Open the browser
-
-## Project Structure
-
-```
-src/
-  index.js
-  App.js
-  components/
-    TaskList.js
-    TaskItem.js
-package.json
-```
-
-- `src/` contains the source code
-- `src/components/` contains the components
-- `package.json` contains the dependencies
-
-[lines 42-200 removed: all generic sections, Code Quality through General Guidelines]
-
-## Deployment
-
-TODO: add deployment steps
-
-## Contact
-
-TODO: add team contact
+## Commands
+
+- `npm start`: start the Vite dev server (there is no `dev` script)
+- `npm test`: run all tests once
+- `npm test -- <file>`: run a single test file
+
+## Gotchas
+
+- Vite doesn't transform JSX in `.js` files, and this repo has no Vite config that changes that. Rename a file to `.jsx` and update its imports before adding JSX to it.
```

I collapsed lines 42-200 in the diff because all of them go. If any of those rules is a real team policy, such as "Use feature branches" (`:126`), tell me and I'll keep it. You can also send me a sentence on what Taskboard does, and I'll add it under the title.

I haven't edited anything yet. **Should I apply all, some, or none of these changes?**
