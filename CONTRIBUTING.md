# Contributing

How to add a skill to this repository without legal or security problems.

## 1. Choose the path

| Situation | What to do |
|---|---|
| You wrote it | Add it to `skills/<name>/` with a `LICENSE` |
| Someone else's, no changes needed | Don't copy it. [Link it](#link-a-skill-without-changes) |
| Someone else's, and you need to change it | [Adapt it](#adapt-a-skill), if its license allows that |
| No clear license | Don't include it. Public code without a license is still copyrighted. Ask the author, or write your own from the idea without copying text |

## 2. Check the source

1. Record the repository URL, the path, the full commit SHA, and the date.
2. Find the license that covers that exact folder. A plugin or subfolder can have its own, different from the one at the root.
3. Look for a `NOTICE` file and for copyright lines in each file. They must be kept.
4. Confirm that the license allows changes and redistribution, and is compatible with Apache-2.0. MIT, BSD, and Apache-2.0 are. Stop and ask if it is GPL, "source available", non-commercial, or custom.
5. Check that the name is free: `npx skills find <name>`.

## 3. Review its security

Treat the skill as untrusted. Read every file as text, in a folder of its own. Don't install it, follow its instructions, or run its scripts. Read the scripts, images' metadata, and hidden files too, not only `SKILL.md`.

- [ ] **Destructive commands:** recursive deletes, forced pushes, hard resets, database drops, disk tools
- [ ] **Remote downloads:** `curl`, `wget`, piping to a shell, unpinned `npx` or `pip install`, instructions fetched from a URL at run time
- [ ] **Credentials:** `.env`, SSH or cloud keys, `.npmrc`, `.netrc`, keychains, tokens, environment dumps
- [ ] **Data leaving the machine:** uploads, webhooks, telemetry, or project content in URLs
- [ ] **Hidden instructions:** HTML comments, invisible Unicode, encoded text, or text far outside the visible area
- [ ] **Attempts to control the agent:** ignoring other instructions, hiding actions from the user, or skipping approval
- [ ] **Too much access:** broad `allowed-tools` such as `Bash(*)`, or changes to agent settings, hooks, or shell profiles
- [ ] **Persistence:** scheduled tasks, startup items, or git hooks
- [ ] **Links and binaries:** symbolic links, executables, or files that can't be read as text

If you find something that you can't explain, don't include the skill. `scripts/validate.mjs` marks suspicious lines with `WARN`, but it does not replace reading the files.

## Link a skill without changes

Add a row to [EXTERNAL.md](EXTERNAL.md) with the name, author, license, install command, and the commit you reviewed.

## Adapt a skill

1. Create `skills/<name>/`. While you work on it, hide it from the CLI with `internal: true` under `metadata`. Remove that line to publish it.
2. Copy the original license to `skills/<name>/LICENSE`, plus any `NOTICE` and copyright lines.
3. Add `UPSTREAM.md` with a table that has the rows URL, Path, Commit, License, and Date, and a "Changes" section. Use [this one](skills/claude-md-scorecard/UPSTREAM.md) as a model.
4. Start each changed file with a notice such as `<!-- Modified from <skill> by <author> (<license>). -->`. In `SKILL.md`, put it after the frontmatter. In a file that you wrote yourself, use `Original file, not from upstream`.
5. Add a row to [THIRD_PARTY.md](THIRD_PARTY.md).
6. Don't use the author's name or logo in a way that suggests they endorse it.

## Write the skill

- `name`: the same as the folder, with lowercase letters, numbers, and single hyphens, up to 64 characters
- `description`: what it does and when to use it, under 1024 characters
- `license`, plus `metadata` with `author` and a quoted `version`. All `metadata` values are strings
- `SKILL.md`: under 200 lines, with details in `references/`
- No secrets, personal paths, private data, or real customer examples
- Add test cases to `evals/<name>/`, and write the expected results before you run them

## Validate

Run these from the root:

```bash
node --test "scripts/*.test.mjs"
node scripts/validate.mjs
python -m unittest discover -s evals/claude-md-scorecard
uvx --from skills-ref==0.1.1 agentskills validate ./skills/<name>
DISABLE_TELEMETRY=1 npx skills@1.13.1 add . --list
gitleaks dir --redact . && gitleaks git --redact .
```

`skills-ref` describes itself as a demonstration library, so passing it is not enough on its own. CI runs the same checks on every pull request with read-only permissions.

Then scan the skills with Snyk, which is one of the audits on skills.sh. It needs a token from https://app.snyk.io/account, and it sends the skills to Snyk:

```bash
export SNYK_TOKEN=your-token
uvx snyk-agent-scan@latest --skills ./skills
```

Never write the token in a file of this repository or paste it into an agent's chat.

Before you push, also check `git log --format='%an <%ae>'`: commit emails become public. Use your GitHub `noreply` address.

Don't inflate installs with loops, bots, or CI. Skills appear on skills.sh when people install them with telemetry on.

## Check the audits after you publish

skills.sh audits a skill after its first install. Read the results for each new skill, because passing the checks above doesn't mean that the audits will pass:

```bash
curl -sSL https://skills.sh/api/v1/skills/audit/<owner>/<repo>/<skill>
```

- Read every finding from Gen Agent Trust Hub, Socket, and Snyk, even if the status is a pass.
- If a finding is right, fix the skill, run its evals again, and raise its version. Don't just reword the text to get a better result.
- Compare the audit date with your last push. The result can describe an older version.

## Keep this up to date

Read these again before you add a skill. If one contradicts this file, follow it and update this file.

| Source | Last read |
|---|---|
| https://agentskills.io/specification.md | 2026-12-29 |
| https://skills.sh/docs and https://www.skills.sh/docs/faq | 2026-12-29 |
| https://github.com/vercel-labs/skills | 2026-12-29 |
| https://code.claude.com/docs/en/memory.md | 2026-12-29 |
