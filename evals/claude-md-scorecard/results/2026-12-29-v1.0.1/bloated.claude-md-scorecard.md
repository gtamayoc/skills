Both secret counts are zero, so the file is safe to open.

## CLAUDE.md (project, 208 lines)

**Score: 8/100 (F)**
Nearly every line is generic advice or a copy of what the code shows, and the only version it states is wrong. The 69-point cap and secret rule didn't apply.

| Criterion | Points | Evidence |
|---|---|---|
| Conventions and gotchas | 0/25 | `CLAUDE.md:42-200`: no rule is specific to this project |
| Conciseness | 0/20 | 208 lines, mostly generic (`:42-200`) or inferable (`:7-8`, `:12-40`) |
| Commands | 0/15 | `:22-23` has only install and start. The test, build and lint scripts in `package.json` are missing |
| Specificity | 0/15 | Most rules can't be checked, such as `:78` "Make the UI look good" and `:199` "Be careful" |
| Placement and consistency | 7.5/15 | Duplicates: `:44` and `:198`, `:46` and `:62` |
| Architecture | 0/10 | `:28-40` only repeats the directory tree |

### Problems
1. `CLAUDE.md:14`: says React 17, but `package.json` has `^19.0.0`. An agent could write code for the wrong version.
2. `CLAUDE.md:1`, `:10`, `:204`, `:208`: unfinished template text.
3. `CLAUDE.md:52-53`, `:108`, `:188`, `:196-197`: capitalised emphasis on generic advice would drown out any real rule.

### Checks
- **Paths:** 7 checked, 0 missing
- **Commands:** 0 verified, 0 broken, 2 unverified. `npm install` changes files, and `npm start` launches a server. The `start` script is defined.
- **Secrets:** no matches

### Delete
- `:3-40`: boilerplate, the outdated stack list, standard setup steps and the directory tree
- `:42-200`: generic advice
- `:202-208`: empty TODO sections

### Fix
- `:1`: `[Your Project Name]` → `taskboard`, from `package.json`

### Add
- **Test commands:** `package.json` defines `vitest run`.
- **Build and lint status:** I expect both to fail, because there is no `index.html` or ESLint config. I haven't run either.
- **JSX warning:** every source file is `.js`, and there is no Vite config. By default, Vite doesn't parse JSX in `.js` files.

### Proposed diff
The removed block is collapsed here; everything from line 3 to the end goes.

```diff
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -1,208 +1,13 @@
-# [Your Project Name]
+# taskboard
 
-[lines 3-208 removed]
+## Commands
+
+- All tests: `npm test`
+- Single test file: `npx vitest run <path>`
+- Not set up yet: `npm run build` (no `index.html`) and `npm run lint` (no `eslint.config.js`)
+
+## Gotchas
+
+- Source files are `.js` and there is no Vite config. Vite does not parse JSX in
+  `.js` files by default, so JSX needs a `.jsx` file or a config change.
```

I estimate the new file would score about 78 (C). Getting higher takes project knowledge that isn't in the repository, such as what the app does or mistakes agents keep making. If any deleted line is a real team rule, such as `:79` (avoid inline styles) or `:184` (don't mix refactors with features), tell me and I'll keep it.

**Should I apply all, some, or none of these changes?**
