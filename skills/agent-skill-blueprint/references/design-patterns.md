# Agent Skill Design Patterns

Reusable structures for authoring clear, safe, and verifiable Agent Skills.

## 1. Workflow / Procedure Pattern

**Use when:** A task follows a repeatable sequence where skipping a step causes errors (for example, code reviews, releases, or packaging).

### Key Sections
- **Triggers:** Clear situations and user phrases that activate the skill.
- **Rules and Safety Gates:** Actions that require approval and data that must never be read or exposed.
- **Pre-flight Checks:** Inputs, files, or preconditions to confirm before acting.
- **Execution Steps:** Numbered steps written with imperative verbs.
- **Verification Gate:** Exact observable evidence proving completion.

## 2. Domain Expert / Styleguide Pattern

**Use when:** The agent needs concise conventions for a specific language, framework, or standard.

### Key Sections
- **Core Principles:** 3 to 7 concrete rules that prevent real mistakes.
- **Anti-patterns:** Short "do this, not that" examples.
- **Common Pitfalls:** Frequent failure modes and direct fixes.

## 3. Review and Audit Pattern

**Use when:** The agent inspects existing artifacts and recommends changes safely.

### Key Sections
- **Read-Only Inspection:** Gather evidence first without editing files.
- **Evidence-Cited Report:** Link every finding to a specific file, line, or rule.
- **Proposed Diff:** Present the smallest change that fixes verified problems.
- **Approval Gate:** Wait for explicit user approval before modifying files.

## Writing Rules for Agent Instructions

- **Use imperative verbs:** Write "Validate the frontmatter before proposing edits" instead of "You should probably check the frontmatter."
- **Make criteria verifiable:** Replace vague goals like "Make it high quality" with concrete checks like "Confirm every Markdown link resolves to an existing file."
- **State explicit safety boundaries:** Tell the agent what not to do (for example, "Never modify or overwrite files without user approval").
- **Prefer restraint over length:** Remove generic advice that the model already follows by default so critical rules stay visible.
