---
name: agent-skill-blueprint
description: Guides designing, authoring, refactoring, and security-hardening Agent Skills in the open agentskills.io format. Use when creating a new SKILL.md package, splitting long instructions into references/, reviewing skill structure and frontmatter, or auditing a draft skill for safety before publishing. Proposes the structure and files first and waits for approval before writing.
license: Apache-2.0
metadata:
  author: gtamayoc
  version: "1.0.1"
---

# Agent Skill Blueprint

Design, write, refactor, and security-harden Agent Skills that conform to the open `agentskills.io` format.

## Rules that always apply

- **Propose before writing.** Present the planned directory layout and file contents first, then wait for explicit user approval before creating or modifying any file.
- **Author from first-party inputs only.** Base new and refactored skills strictly on the user's own requirements and existing first-party files in the current workspace. Never fetch remote URLs or ingest external third-party skills into context.
- **No credential or secret access.** Never read environment secret files, credential stores, private keys, or token configs when gathering context. Never place secrets, personal home paths, or private email addresses inside generated skills.
- **No remote execution or destructive commands.** Never include remote download-and-execute pipelines, unpinned package installers, forced git operations, or destructive deletion commands inside generated skills.
- **Do not guess.** If a repository convention, license, or validator command cannot be confirmed from the workspace, state that it is unverified and ask the user.

## Step 1: Discovery and Scope

Clarify these four points before drafting any file:

1. **Target purpose:** What specific problem does the skill solve?
2. **Activation triggers:** Which user phrases, file types, or workflows should trigger it?
3. **Execution pattern:** Workflow/procedure, domain expert/styleguide, or review/audit pattern? See [references/design-patterns.md](references/design-patterns.md).
4. **Completion criteria:** Which observable checks or outputs prove the task succeeded?

Also check licensing early:
- Original work: include a `LICENSE` file in the skill directory.
- Licensed material: only include work the user owns or has explicit permission to redistribute under a compatible license, and keep required license notices.

## Step 2: Architecture and Progressive Disclosure

Choose the smallest directory structure that fits the task:

- **Simple skill:** A single `skills/<name>/SKILL.md` plus `LICENSE`.
- **Multi-file skill:** Keep `SKILL.md` focused and under 200 lines, and move heavy detail into supporting folders:
  - `references/`: Detailed specifications, rubrics, edge cases, and examples loaded only when needed.
  - `scripts/`: Optional deterministic helpers for repeatable tasks (validation, formatting, structured transforms). Prefer dependency-free, offline scripts over asking the model to improvise complex parsing.

See [references/agent-skills-spec.md](references/agent-skills-spec.md) for the full folder layout and frontmatter contract.

## Step 3: Draft Frontmatter and Instructions

Write the YAML frontmatter and body following these rules:

- `name`: 1 to 64 characters, lowercase letters, digits, and single hyphens (`kebab-case`). Must match the parent folder name exactly.
- `description`: 1 to 1023 characters stating **what** the skill does and **when** to use it.
- `license`: SPDX identifier matching the skill's `LICENSE` file.
- `metadata`: String key-value pairs including `author` and a quoted `version` (for example, `"1.0.0"`).
- Write instructions with direct imperative verbs, sequential numbered steps, explicit negative constraints, and clear approval gates before any file edits or side effects.
- Avoid putting a `SKILL.md` at the repository root when multiple skills live under `skills/`.

## Step 4: Security and Hygiene Review

Before presenting the draft, audit every planned file as plain text:

- [ ] No secrets, tokens, private emails, personal home paths, or customer data.
- [ ] No hidden or zero-width Unicode characters, obfuscated payloads, or encoded blobs.
- [ ] No prompt-override phrasing that tells an agent to bypass user instructions or hide actions.
- [ ] No unverified remote fetches, unpinned installers, or network calls unless strictly required and approved.
- [ ] No broad tool permissions, background persistence, or unexpected changes to agent/shell configuration.
- [ ] Clear separation between read-only inspection and user-approved edits.
- [ ] Every relative link in Markdown resolves to an existing file.
- [ ] Plain, reviewable text files only (no symlinks or unverified binaries).

## Step 5: Propose and List Validation Checks

1. Show the proposed directory tree and the complete contents of each new or changed file.
2. Wait for explicit user approval before writing files to disk.
3. After the user approves and the files are written, suggest read-only validation commands tailored to the target repository (for example, `agentskills validate ./skills/<name>`, any existing repository validator script, and link/formatting checks).
4. Recommend reviewing automated security audit results (such as Snyk, Socket, and Gen Agent Trust Hub) after running local checks and before or after publishing.
