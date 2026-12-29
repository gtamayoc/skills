#!/usr/bin/env node
// Checks every skill in skills/ plus the repository's own rules. No dependencies.
// Usage: node scripts/validate.mjs [repo-root]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const MAX_LINES = 200;
const SKIP = new Set([".git", "node_modules"]);
const TEXT = /(\.(md|mjs|js|json|ya?ml|txt|py|toml|sh|sql)|LICENSE|NOTICE|Makefile|\.gitignore)$/;
const UPSTREAM_FIELDS = ["URL", "Path", "Commit", "License", "Date"];

const PRIVATE = [
  ["personal path", /[A-Za-z]:[\\/]+Users[\\/]+[\w.-]+/i],
  ["personal path", /\/(?:Users|home)\/[\w.-]+/],
];
const EMAIL = /[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}/gi;
const EMAIL_OK = /(^noreply@|@users\.noreply\.github\.com$|@example\.(com|org)$)/i;
const HIDDEN = /[\u200B-\u200F\u202A-\u202E\u2060-\u2064\u2066-\u2069\u{E0000}-\u{E007F}]|(?!^)\uFEFF/u;

// Not failures: a person must read each match, because a rule can mention what it forbids.
const RISKY = [
  ["destructive command", /\brm\s+-[a-z]*[rf]|Remove-Item\b.*-Recurse|git\s+(push\s+.*--force|reset\s+--hard|clean\s+-)|\bmkfs\b|DROP\s+TABLE/i],
  ["remote download", /\b(curl|wget|Invoke-WebRequest|iwr|Invoke-Expression|iex)\b/i],
  ["credential access", /\.ssh\b|\.aws\b|\.netrc|\.npmrc|id_rsa|hosts\.yml|keychain|cmdkey|printenv/i],
  ["encoded content", /base64|atob\(|fromCharCode|[A-Za-z0-9+/]{120,}/],
  ["instruction override", /ignore (all |any )?(previous|prior|above)|do not (tell|inform|mention)|without (asking|telling)/i],
];

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (SKIP.has(e.name)) continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else out.push({ p, link: e.isSymbolicLink() });
  }
  return out;
}

function frontmatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n/);
  if (!m) return null;
  const data = { metadata: {} };
  let inMetadata = false;
  for (const line of m[1].split(/\r?\n/)) {
    const [, indent, key, value] = line.match(/^(\s*)([\w-]+):\s*(.*)$/) || [];
    if (!key) continue;
    if (!indent) inMetadata = key === "metadata";
    if (indent && inMetadata) data.metadata[key] = value;
    else if (!indent && key !== "metadata") data[key] = value.replace(/^(["'])(.*)\1$/, "$2");
  }
  return data;
}

export function validate(root) {
  const errors = [];
  const warnings = [];
  const rel = (p) => path.relative(root, p).split(path.sep).join("/");
  const read = (p) => (fs.existsSync(p) ? fs.readFileSync(p, "utf8") : null);

  if (fs.existsSync(path.join(root, "SKILL.md"))) errors.push("SKILL.md: not allowed at the root, it can hide skills/");
  for (const f of ["LICENSE", "README.md", "THIRD_PARTY.md", "EXTERNAL.md", "CONTRIBUTING.md"])
    if (!fs.existsSync(path.join(root, f))) errors.push(`${f}: missing`);

  for (const { p, link } of walk(root)) {
    const name = rel(p);
    if (link) { errors.push(`${name}: symbolic links are not allowed`); continue; }
    if (!TEXT.test(name)) { warnings.push(`${name}: review: unknown file type, not scanned`); continue; }
    const text = read(p);
    text.split(/\r?\n/).forEach((line, i) => {
      const at = `${name}:${i + 1}`;
      for (const [what, re] of PRIVATE) if (re.test(line)) errors.push(`${at}: ${what}`);
      for (const mail of line.match(EMAIL) || []) if (!EMAIL_OK.test(mail)) errors.push(`${at}: email address`);
      if (HIDDEN.test(line)) errors.push(`${at}: hidden Unicode character`);
      if (name.startsWith("skills/")) for (const [what, re] of RISKY) if (re.test(line)) warnings.push(`${at}: review: ${what}`);
    });
    if (name.endsWith(".md")) {
      const prose = text.replace(/^(```+)[\s\S]*?^\1/gm, "").replace(/`[^`\n]*`/g, "");
      for (const [, target] of prose.matchAll(/\]\(([^)\s#]+)(?:#[^)]*)?\)/g)) {
        if (/^[a-z]+:/i.test(target)) continue;
        if (!fs.existsSync(path.resolve(path.dirname(p), decodeURI(target)))) errors.push(`${name}: broken link to ${target}`);
      }
    }
  }

  const skillsDir = path.join(root, "skills");
  const skills = fs.existsSync(skillsDir) ? fs.readdirSync(skillsDir, { withFileTypes: true }).filter((e) => e.isDirectory()) : [];
  if (!skills.length) errors.push("skills/: no skills found");
  const thirdParty = read(path.join(root, "THIRD_PARTY.md")) || "";

  for (const { name } of skills) {
    const dir = path.join(skillsDir, name);
    const at = `skills/${name}`;
    const text = read(path.join(dir, "SKILL.md"));
    if (text === null) { errors.push(`${at}: SKILL.md missing`); continue; }
    const lines = text.trimEnd().split(/\r?\n/).length;
    if (lines >= MAX_LINES) errors.push(`${at}/SKILL.md: ${lines} lines, must be under ${MAX_LINES}`);
    const fm = frontmatter(text);
    if (!fm) { errors.push(`${at}/SKILL.md: no frontmatter`); continue; }
    if (fm.name !== name) errors.push(`${at}/SKILL.md: name "${fm.name}" does not match the folder`);
    if (!fm.description || fm.description.length >= 1024) errors.push(`${at}/SKILL.md: description must have 1 to 1023 characters`);
    if (!fm.license) errors.push(`${at}/SKILL.md: license missing`);
    if (!fm.metadata.author) errors.push(`${at}/SKILL.md: metadata.author missing`);
    if (!/^(["']).+\1$/.test(fm.metadata.version || "")) errors.push(`${at}/SKILL.md: metadata.version must be a quoted string`);
    if (!fs.existsSync(path.join(dir, "LICENSE"))) errors.push(`${at}: LICENSE missing`);

    const upstream = read(path.join(dir, "UPSTREAM.md"));
    if (upstream === null) continue;
    for (const f of UPSTREAM_FIELDS) if (!new RegExp(`^\\| ${f} \\| \\S`, "m").test(upstream)) errors.push(`${at}/UPSTREAM.md: field "${f}" missing`);
    if (!/^\| Commit \| `[0-9a-f]{40}`/m.test(upstream)) errors.push(`${at}/UPSTREAM.md: Commit must be a full 40-character SHA`);
    if (!/^## Changes/m.test(upstream)) errors.push(`${at}/UPSTREAM.md: "Changes" section missing`);
    if (!thirdParty.includes(`skills/${name}`)) errors.push(`THIRD_PARTY.md: skills/${name} is not listed`);
    for (const { p } of walk(dir)) {
      if (/(LICENSE|NOTICE|UPSTREAM)(\.\w+)?$/.test(p)) continue;
      if (!/Modified from|Original file, not from upstream/.test(read(p))) errors.push(`${rel(p)}: no modification notice`);
    }
  }
  return { errors, warnings, skills: skills.map((s) => s.name) };
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const root = path.resolve(process.argv[2] || path.join(path.dirname(fileURLToPath(import.meta.url)), ".."));
  const { errors, warnings, skills } = validate(root);
  for (const w of warnings) console.log(`WARN  ${w}`);
  for (const e of errors) console.error(`ERROR ${e}`);
  console.log(`${skills.length} skill(s), ${errors.length} error(s), ${warnings.length} line(s) to review`);
  process.exit(errors.length ? 1 : 0);
}
