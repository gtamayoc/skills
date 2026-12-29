"""Tests for the scripts of claude-md-scorecard. No dependencies.

Run with: python -m unittest discover -s evals/claude-md-scorecard

Every secret here is fake and is built when the tests run, so none is stored in the
repository. The seed is fixed, so a failure can be repeated.
"""
import base64
import json
import random
import string
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "skills/claude-md-scorecard/scripts"
ALNUM = string.ascii_letters + string.digits
rng = random.Random("claude-md-scorecard")


def fake(length, alphabet=ALNUM):
    return "".join(rng.choice(alphabet) for _ in range(length))


def pem(label, lines=6):
    body = [fake(64, ALNUM + "+/") for _ in range(lines)] + [fake(9) + "=="]
    return "-----BEGIN %s-----" % label, body, "-----END %s-----" % label


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.file = self.dir / "CLAUDE.md"

    def script(self, name, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / name), *map(str, args)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)

    def redact(self, content, *args):
        self.file.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        return self.script("redact.py", self.file, *args)

    def assert_absent(self, result, *values):
        """No value, and no 8-character piece of one, is in stdout or stderr."""
        shown = (result.stdout + result.stderr).decode("utf-8")
        for value in values:
            pieces = {value[i:i + 8] for i in range(max(1, len(value) - 7))}
            self.assertFalse([p for p in pieces if p in shown], "a fake secret was printed")

    def assert_all_hidden(self, cases, kind=None):
        """Check many (content, value) pairs, each one in its own process, several at a time."""
        def run(item):
            file = self.dir / ("case-%d.md" % item[0])
            file.write_bytes(item[1][0].encode("utf-8"))
            return self.script("redact.py", file)
        with ThreadPoolExecutor(6) as pool:
            for (content, value), result in zip(cases, pool.map(run, enumerate(cases))):
                with self.subTest(case=content.replace(value, "<value>")[:80], kind=kind):
                    self.check_hidden(result, value, kind=kind)

    def assert_hidden(self, content, *values, kind=None):
        return self.check_hidden(self.redact(content), *values, kind=kind)

    def check_hidden(self, result, *values, kind=None):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_absent(result, *values)
        out = result.stdout.decode("utf-8")
        self.assertIn("[REDACTED:%s]" % kind if kind else "[REDACTED:", out)
        return out


class Secrets(Base):
    def test_known_formats(self):
        formats = {
            "github-token": ["ghp_" + fake(36), "gho_" + fake(36), "github_pat_" + fake(22) + "_" + fake(59)],
            "gitlab-token": ["glpat-" + fake(20)],
            "ai-api-key": ["sk-" + fake(48), "sk-ant-api03-" + fake(80)],
            "stripe-key": ["sk_live_" + fake(24), "whsec_" + fake(32)],
            "aws-access-key": ["AKIA" + fake(16, string.ascii_uppercase + string.digits)],
            "google-key": ["AIza" + fake(35)],
            "slack-token": ["xoxb-" + fake(12, string.digits) + "-" + fake(24)],
            "npm-token": ["npm_" + fake(36)],
            "pypi-token": ["pypi-" + fake(80)],
            "huggingface-token": ["hf_" + fake(34)],
            "sendgrid-key": ["SG." + fake(22) + "." + fake(43)],
            "jwt": ["eyJ" + fake(30) + ".eyJ" + fake(60) + "." + fake(43)],
            "webhook-url": ["https://hooks.slack.com/services/T" + fake(8) + "/B" + fake(8) + "/" + fake(24)],
        }
        lines = ("- Publish with %s when CI fails.", "TOKEN=%s npm publish", "`%s`", "x(%s)", '{"token": "%s"}')
        for kind, values in formats.items():
            self.assert_all_hidden([("# A\n\n%s\n" % (line % v), v.replace("https://hooks.slack.com/services/", "")) for v in values for line in lines], kind)

    def test_pem_block(self):
        begin, body, end = pem("RSA PRIVATE KEY")
        out = self.assert_hidden("\n".join(["before", begin, *body, end, "after"]), *body, kind="private-key")
        lines = out.splitlines()
        self.assertEqual(lines[0], "1\tbefore")
        self.assertEqual(lines[1:10], ["%d\t[REDACTED:private-key]" % n for n in range(2, 11)])
        self.assertEqual(lines[10:], ["11\tafter", "[redact.py: 11 lines; redacted: lines 2-10 private-key]"])

    def test_pem_without_end_hides_the_rest(self):
        begin, body, _ = pem("PRIVATE KEY")
        out = self.assert_hidden("\n".join(["before", begin, *body, "", "short tail"]), *body, "short tail", kind="private-key")
        self.assertIn("1\tbefore", out)

    def test_pem_with_another_end_hides_the_rest(self):
        begin, body, _ = pem("EC PRIVATE KEY")
        self.assert_hidden("\n".join([begin, "-----END CERTIFICATE-----", *body]), *body)

    def test_pem_in_other_layouts(self):
        for label in ("OPENSSH PRIVATE KEY", "ENCRYPTED PRIVATE KEY", "PGP PRIVATE KEY BLOCK", "CERTIFICATE"):
            begin, body, end = pem(label)
            block = [begin, *body, end]
            for name, text in {
                "indented": "\n".join("    " + line for line in block),
                "quoted": "\n".join("> " + line for line in block),
                "escaped": '"private_key": "%s\\n"' % "\\n".join(block),
                "crlf": "\r\n".join(block),
            }.items():
                with self.subTest(label=label, layout=name):
                    self.assert_hidden(text, *body)

    def test_urls_with_credentials(self):
        passwords = (fake(12), fake(6, string.ascii_lowercase) + "22", fake(3) + "@" + fake(3) + "/" + fake(3) + "#1", fake(6) + "@" + fake(6), fake(12, string.ascii_lowercase))
        urls = ("postgres://admin:%s@example.com:5432/app", "https://bot:%s@example.com/x.git", "redis://:%s@cache:6379/0", "[db](mysql://root:%s@db/app)")
        self.assert_all_hidden([("Connect to %s first.\n" % (url % p), p) for p in passwords for url in urls], "url-credentials")
        user = fake(9, string.ascii_lowercase)
        self.assert_hidden("https://%s@example.com/x.git" % user, user)

    def test_unknown_formats_without_a_label(self):
        alphabets = {
            "letters and digits": ALNUM, "lowercase": string.ascii_lowercase + string.digits, "hex": "0123456789abcdef",
            "base64": ALNUM + "+/", "base64url": ALNUM + "-_", "base32": string.ascii_uppercase + "234567", "only letters": string.ascii_letters,
        }
        lines = ("Send %s in the header.", "`%s`", "| staging | %s |", "https://example.com/hook/%s", "https://example.com/?id=%s&x=1")
        values = ["a" + fake(length - 2, alphabet) + "b" for alphabet in alphabets.values() for length in (32, 48, 64)]
        self.assert_all_hidden([(line % value, value) for value in values for line in lines], "random")
        uuid = "-".join(fake(n, "0123456789abcdef") for n in (8, 4, 4, 4, 12))
        self.assert_hidden("Use %s." % uuid, uuid, kind="random")
        symbols = "k9#" + fake(6) + "$X" + fake(5) + "!q7"
        self.assert_hidden("Log in with %s today." % symbols, symbols, kind="random")

    def test_detection_rate_of_short_random_strings(self):
        sys.path.insert(0, str(SCRIPTS))
        sys.dont_write_bytecode = True
        import redact
        for alphabet in (ALNUM, ALNUM + "+/", "0123456789abcdef", string.ascii_lowercase + string.digits):
            found = sum(redact.is_random(fake(20, alphabet)) for _ in range(1000))
            self.assertGreaterEqual(found, 970)

    def test_assignments_of_any_value(self):
        lines = [
            "password: %s", "Password = %s", "DB_PASSWORD=%s npm test", "export API_KEY='%s'", '"clientSecret": "%s",', "**Password:** %s",
            "- `ADMIN_TOKEN`: %s", "- API key → %s", "secret_key_base: %s", "contraseña: %s", "Clave: `%s`", "DB_PASS=%s",
            "mysql --password %s app", "curl -u admin:%s https://example.com", "sshpass -p %s ssh host", "https://example.com/?token=%s",
            "| password | %s |", "password: |\n  %s\nnext: 1", "Password:\n\n```\n%s\n```", "Token:\n- %s",
            "The staging password is 1%s", "The staging password is `%s`", "Log in as admin with password %s9",
            "The password for the test user: %s", "Password (staging): %s", "| User | Password |\n|---|---|\n| admin | %s |",
            "PASS=%s", "db:\n  user: a\n  pass: %s", "<password>%s</password>", '<add key="DbPassword" value="%s" />', "setToken('%s')", "ENV API_KEY %s\n",
            "passwords:\n  admin: %s", '"tokens": [\n  "%s"\n]', "token:\n  - first\n  - %s", "PASSWORD=\\\n  %s",
        ]
        values = [fake(8, string.ascii_lowercase) for _ in lines]
        self.assert_all_hidden([("a\n\n%s\n\nz\n" % (line % v), v) for line, v in zip(lines, values)], "assignment")

    def test_authorization_headers(self):
        letters = "".join(c.upper() if i % 2 else c for i, c in enumerate(fake(10, string.ascii_lowercase)))
        basic = base64.b64encode(("user:" + fake(7)).encode()).decode()
        self.assert_hidden("curl -H 'Authorization: Bearer %s' x" % letters, letters, kind="assignment")
        self.assert_hidden("curl -H 'Authorization: Basic %s' x" % basic, basic, kind="assignment")

    def test_whole_phrase_is_hidden(self):
        phrase = " ".join(fake(6, string.ascii_lowercase) for _ in range(4))
        self.assert_hidden("password: " + phrase, phrase)
        self.assert_hidden('password="%s" run' % phrase, phrase)

    def test_password_column_in_a_table(self):
        value = "x" + fake(7, string.ascii_lowercase) + "9"
        out = self.assert_hidden("| User | Password | Role |\n|---|---|---|\n| admin | %s | owner |\n" % value, value)
        self.assertIn("| admin |", out)

    def test_a_value_is_hidden_again_where_it_has_no_label(self):
        value = "x" + fake(7, string.ascii_lowercase) + "9"
        self.assert_hidden("password: %s\n\nThen type %s and press Enter.\n" % (value, value), value)

    def test_invisible_characters_do_not_help(self):
        token = "ghp_" + fake(36)
        out = self.assert_hidden("Use " + token[:9] + "\u200b" + token[9:] + "\n", token, kind="github-token")
        self.assertIn("invisible characters removed: line 1", out)

    def test_encodings(self):
        token = "ghp_" + fake(36)
        for encoding in ("utf-8-sig", "utf-16"):
            with self.subTest(encoding=encoding):
                out = self.assert_hidden(("Años\r\n%s\r\n" % token).encode(encoding), token)
                self.assertTrue(out.startswith("1\tAños\n2\t[REDACTED:github-token]\n[redact.py: 2 lines;"))


class CleanText(Base):
    CLEAN = """# Billing service

Short commit 4d5247e and full commit {sha} are safe. So is git show {sha}.
See https://github.com/example/app/commit/{sha} and `uses: actions/checkout@{sha}`.

- Run `npm run test:integration -- --grep "invoice totals"` or `pytest tests/test_match.py::test_rounding -k "not slow"`
- `docker compose -f compose.yaml up -d db && make lint`
- `./gradlew :app:connectedDebugAndroidTest --tests com.example.app.InvoiceRepositoryIntegrationTest`
- `python -m http.server 8080 --directory build/output-2026-12-29-v1.0.1`
- `ssh git@example.com`, `git clone ssh://git@example.com/team/app.git`, `curl http://localhost:4873/@scope/pkg`
- Entry points: `src/components/UserProfileSettingsPage.tsx`, `src/ledger/__init__.py`, `C:\\projects\\billing\\App.config`
- `packages/api/src/modules/authentication/strategies/refreshTokenRotation.strategy.spec.ts`
- `getUserAuthenticationTokenFromRequest()` reads the header. Tokens expire after 15 minutes.
- Read the key from the environment: `API_KEY=$BILLING_API_KEY`, `token: ${{{{ secrets.NPM_TOKEN }}}}`, `https://bot:${{TOKEN}}@example.com`
- Node 24.1.0, `claude-opus-5-6`, image `node:24-alpine`, digest sha256:{digest}
- Teléfono, año, contraseñas: ninguna. All tests must pass: no exceptions.
- Secrets:
  - Stored in the vault, never in this file
  - Ask the platform team for access

| Command | Use |
|---|---|
| `npm run build` | Build |
"""

    def test_clean_file_is_unchanged(self):
        text = self.CLEAN.format(sha=fake(40, "0123456789abcdef"), digest=fake(64, "0123456789abcdef")).replace("contraseñas: ninguna", "contraseñas")
        result = self.redact(text)
        lines = text.splitlines()
        expected = ["%d\t%s" % (n, line) for n, line in enumerate(lines, 1)] + ["[redact.py: %d lines; redacted: none]" % len(lines)]
        self.assertEqual(result.stdout.decode("utf-8").splitlines(), expected)
        self.assertEqual((result.returncode, result.stderr), (0, b""))

    def test_what_is_hidden_on_purpose(self):
        """Documented in references/secret-scan.md. These look the same as a secret."""
        sha = fake(40, "0123456789abcdef")
        for text in (sha, "integrity sha512-" + fake(86, ALNUM + "+/") + "==", "Token: configured in CI", "Primary key: id"):
            with self.subTest(text=text):
                self.assertIn(b"[REDACTED:", self.redact(text).stdout)

    def test_range_and_empty_file(self):
        self.assertEqual(self.redact("a\nb\nc\nd\n", "2-3").stdout, b"2\tb\n3\tc\n[redact.py: 4 lines; redacted: none]\n")
        self.assertEqual(self.redact("").stdout, b"[redact.py: 0 lines; redacted: none]\n")


class Errors(Base):
    def assert_fails(self, result, *values):
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(b"Traceback", result.stderr)
        self.assert_absent(result, *values)

    def test_unreadable_files(self):
        token = "ghp_" + fake(36)
        self.assert_fails(self.redact(token.encode() + b"\xff\xfe\xfa" + token.encode()), token)
        self.assert_fails(self.redact(token.encode() + b"\0"), token)
        self.assert_fails(self.redact((token + "\n") * 13000), token)
        self.assert_fails(self.redact(token, "one-two"), token)
        self.assert_fails(self.script("redact.py", self.dir / "missing.md"))
        self.assert_fails(self.script("redact.py", self.dir))
        self.assert_fails(self.script("redact.py"))

    def test_internal_error(self):
        """Even if the script itself has a bug, its error doesn't quote the file."""
        token = "ghp_" + fake(36)
        self.file.write_text(token)
        copy = self.dir / "redact.py"
        source = (SCRIPTS / "redact.py").read_text(encoding="utf-8")
        copy.write_text(source.replace("def find_all(text):\n", "def find_all(text):\n    raise ValueError(text)\n"), encoding="utf-8")
        self.assert_fails(subprocess.run([sys.executable, str(copy), str(self.file)], stdout=subprocess.PIPE, stderr=subprocess.PIPE), token)

    def test_very_long_lines_finish(self):
        for unit in ("a", "-", "key ", "key_", "://", "password: x "):
            with self.subTest(unit=unit):
                self.assertEqual(self.redact(unit * (450_000 // len(unit))).returncode, 0)


class EditLines(Base):
    def edit(self, content, plan):
        self.file.write_bytes(content)
        edits = self.dir / "edits.json"
        edits.write_text(json.dumps(plan), encoding="utf-8")
        return self.script("edit_lines.py", self.file, edits)

    def test_deletes_a_secret_without_showing_it(self):
        token = "ghp_" + fake(36)
        result = self.edit(("a\r\n%s\r\nc\r\nd\r\n" % token).encode(), {"lines": 4, "edits": [
            {"from": 2, "to": 2}, {"from": 3, "to": 3, "text": "C1\nC2"}, {"after": 4, "text": "ñ"}, {"after": 0, "text": "top"}]})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.file.read_bytes(), "top\r\na\r\nC1\r\nC2\r\nd\r\nñ\r\n".encode("utf-8"))
        self.assert_absent(result, token)

    def test_file_without_a_final_newline(self):
        self.assertEqual(self.edit(b"a\r\nb", {"lines": 2, "edits": [{"after": 2, "text": "c"}]}).returncode, 0)
        self.assertEqual(self.file.read_bytes(), b"a\r\nb\r\nc")
        self.assertEqual(self.edit(b"a\nb", {"lines": 2, "edits": [{"from": 2, "to": 2}]}).returncode, 0)
        self.assertEqual(self.file.read_bytes(), b"a")

    def test_bad_edits_change_nothing(self):
        token = "ghp_" + fake(36)
        content = ("a\n%s\nc\n" % token).encode()
        for plan in (
            {"lines": 9, "edits": [{"from": 1, "to": 1}]},
            {"lines": 3, "edits": [{"from": 3, "to": 4}]},
            {"lines": 3, "edits": [{"from": 0, "to": 1}]},
            {"lines": 3, "edits": [{"from": 1, "to": 2}, {"from": 2, "to": 3}]},
            {"lines": 3, "edits": [{"from": 2, "to": 2, "text": "Use [REDACTED:github-token]"}]},
            {"lines": 3, "edits": [{"after": 1}]},
            {"lines": 3},
            [],
        ):
            with self.subTest(plan=plan):
                result = self.edit(content, plan)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn(b"Traceback", result.stderr)
                self.assert_absent(result, token)
                self.assertEqual(self.file.read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
