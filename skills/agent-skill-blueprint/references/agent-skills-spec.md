# Agent Skills Specification Reference

This reference summarizes the open `agentskills.io` format for building portable, low-risk Agent Skills.

## Directory Layout

Each skill lives in its own folder under `skills/`:

```text
skills/<skill-name>/
|-- SKILL.md       # Required entrypoint with YAML frontmatter and core workflow
|-- LICENSE        # License covering this skill folder
|-- references/    # Optional specs, rubrics, edge cases, and examples
|-- scripts/       # Optional deterministic, offline helper scripts
\-- assets/        # Optional templates or static schemas
```

Keep `SKILL.md` under 200 lines. Do not place a `SKILL.md` at the repository root when hosting multiple skills inside `skills/`.

## Required and Recommended Frontmatter

Start every `SKILL.md` with YAML frontmatter enclosed by `---`:

```yaml
---
name: my-skill-name
description: Clear summary of what the skill does and when an agent should activate it.
license: Apache-2.0
metadata:
  author: your-handle
  version: "1.0.0"
---
```

### Field Rules

- **`name`** (required, string):
  - Length: 1 to 64 characters.
  - Format: lowercase alphanumeric words separated by single hyphens (`^[a-z0-9]+(-[a-z0-9]+)*$`).
  - Must match the parent directory name (`skills/<name>/`).
- **`description`** (required, string):
  - Length: 1 to 1023 characters (keep it concise and high-signal).
  - Must describe **what** the skill accomplishes and **when** to load it.
- **`license`** (recommended, string):
  - SPDX identifier matching the `LICENSE` file in the skill folder (for example, `Apache-2.0` or `MIT`).
- **`compatibility`** (optional, string):
  - Short note on runtime prerequisites (for example, Python standard library only, no network access).
- **`metadata`** (recommended, map of strings):
  - Quote version values so YAML parses them as strings (for example, `version: "1.0.0"`).

## Progressive Disclosure

Agents have finite context windows. Structure skills so only relevant text is loaded:

- Keep `SKILL.md` focused on triggers, non-negotiable safety rules, ordered steps, and completion criteria.
- Move long specifications, scoring rubrics, checklists, and examples into `references/`.
- Link directly to reference files from `SKILL.md` (for example, `[design-patterns.md](design-patterns.md)`) so the agent reads them only when needed.
- Place deterministic logic (validation, formatting, or structured transformation) into small, auditable, offline scripts in `scripts/` instead of prompting the model to invent complex output.

## Hygiene and Portability

- Use forward slashes (`/`) for relative links and paths so skills work across Windows, macOS, and Linux.
- Use plain UTF-8 or ASCII text with no hidden Unicode characters or symlinks.
- Exclude secrets, private email addresses, personal home directory paths, and vendored dependencies.
