#!/usr/bin/env python3
# Original file, not from upstream.
"""Print a text file with line numbers and its secrets replaced by [REDACTED:<type>].

Usage: python redact.py FILE [FIRST-LAST]

The whole file is always scanned, even if only some lines are printed. The last
line of the output is a summary. If it is missing, the output is incomplete.
On any error, nothing from the file is printed and the exit code is not 0.
Python 3.8 or later, standard library only. It never writes or sends anything.
"""
import bisect
import codecs
import re
import sys
import unicodedata

MAX_BYTES = 500_000

# Formats that are secrets without any doubt. The order decides which name is shown.
KNOWN = [(name, re.compile(r"(?<![A-Za-z0-9])(?:%s)" % pattern)) for name, pattern in (
    ("github-token", r"gh[pousr]_[A-Za-z0-9]{16,}|github_pat_\w{20,}"),
    ("gitlab-token", r"gl(?:pat|dt|rt|ptt|ft|soat|agent|oas)-[\w.-]{16,}"),
    ("ai-api-key", r"sk-[\w-]{20,}"),
    ("stripe-key", r"[rs]k_(?:live|test)_[A-Za-z0-9]{16,}|whsec_[A-Za-z0-9+/=]{20,}"),
    ("aws-access-key", r"A(?:KI|SI)A[0-9A-Z]{16}"),
    ("google-key", r"AIza[\w-]{30,}|GOCSPX-[\w-]{20,}|ya29\.[\w.-]{20,}"),
    ("slack-token", r"xox[a-z]-[\w-]{10,}|xapp-[\w-]{10,}"),
    ("npm-token", r"npm_[A-Za-z0-9]{30,}"),
    ("pypi-token", r"pypi-[\w-]{30,}"),
    ("huggingface-token", r"hf_[A-Za-z0-9]{20,}"),
    ("sendgrid-key", r"SG\.[\w-]{16,}\.[\w-]{16,}"),
    ("jwt", r"eyJ[\w-]{8,}\.[\w-]{8,}(?:\.[\w-]*)?"),
    ("webhook-url", r"https://(?:hooks\.slack\.com/\w+|discord(?:app)?\.com/api/webhooks)/[\w/-]{16,}"),
)]
# When two findings overlap, the first type in this list names both.
PRIORITY = ["private-key"] + [name for name, _ in KNOWN] + ["url-credentials", "assignment", "random", "pem"]

PEM_BEGIN = re.compile(r"(?<!-)-{3,} ?BEGIN\b([^\n-]*)-*", re.I)
URL_USER = re.compile(r"://(\S{1,500})@")

# A reference to a secret is not a secret: $NAME, ${NAME}, ${{ secrets.NAME }}, <your-token>.
PLACEHOLDER = re.compile(r"\$[A-Z_][A-Z0-9_]*|\$\{[A-Z_][A-Z0-9_]*\}|\$\{\{[ \w.]*\}\}|<[A-Za-z][A-Za-z_ -]*>")

WORD = (r"(?:key|secreto?|token|passwor[dt]|passwd|pass[ -]?phrase|passcode|pwd|credential|contrase(?:ñ|n)a|clave|senha|mot de passe"
        r"|(?<=[_-])(?:pass|pw)|(?<![A-Za-z])(?<![A-Za-z][ ])pass|(?-i:(?<=[a-z])Pass))s?")
# A name can start in any way, such as DB_PASSWORD, so only its last part is matched. Every repeat
# that could overlap another one has a limit, so that a very long line can't stall the scan.
NAME = WORD + r"(?:[_-][\w-]{0,60}|\d{1,9}|(?-i:[A-Z])\w{0,60})?(?![A-Za-z])"
# "name = value", "name: value", "name (note): value", and "name for something: value",
# with optional quotes or Markdown marks around the name.
NOTE = r"(?:[ \t]\([^()\n]{1,60}\)|[ \t](?:for|of|to|de|del|para)(?:[ \t]{1,4}[\w()/'’-]{1,40}){1,6}?)?"
ASSIGNMENT = re.compile(NAME + r"[\"'`*\])]{0,4}" + NOTE + r"([ \t]*)([?+:]?=+>?|::?|：|->|→)([ \t]*)(?:\*\*[ \t]*)?", re.I)
# "--password value", "ENV API_KEY value", and "setToken('value')"
OPTION = re.compile(r"(?:(?<![\w-])--?|\b(?:setx?|ENV)[ \t]{1,4}(?-i:(?=[A-Z0-9_]{1,60}[ \t])))[\w.-]{0,60}?" + NAME + r"[ \t]+(?!-)(?=\S)", re.I)
CALL = re.compile(NAME + r"\([ \t]*(?=[\"'])", re.I)
# <password>value</password> and <add key="Password" value="..." />
XML = re.compile(r"<[\w:.-]{0,60}?%s(?:[ \t][^<>\n]{0,200})?>([^<\n]+)<|=[ \t]*[\"'][\w:.-]{0,60}?%s[\"'][^<>\n]{0,100}?\bvalue[ \t]*=[ \t]*(\"[^\"\n]*\"|'[^'\n]*')" % (NAME, NAME), re.I)
LOGIN = re.compile(r"(?<![\w-])(?:-u[ \t]*|--user[ \t=]+)[\"']?(?!\d+:\d+\b)[^\s:\"']{1,200}:(?=\S)|\b(?:sshpass|mysql\w*|mariadb)\b[^\n]{0,200}?[ \t]-p[ \t]?(?=\S)")
# "password hunter2", "the password for staging is hunter2", "Bearer hunter2"
PROSE = re.compile(r"(?:%s[\"'`*)]{0,4}(?:(?:[ \t]{1,4}[\w()/'’-]{1,40}){0,6}?[ \t]{0,4}(?:[:=—–-]|->|→|\b(?:is|are|es|son)\b))?|\b(?:Authorization:(?:[ \t]+(?:Bearer|Basic|Token|ApiKey))?|Bearer|Basic))[ \t]+(\S+)" % NAME, re.I)
HEADER = re.compile(r"[ \t*`]*[\w ./-]*?" + NAME + r"[ \t*`]*", re.I)
PATH = re.compile(r"[~.\w@-]*(?:/[\w.@*-]*)+|[\w-]+(?:\.[a-z]\w{0,4})+")

# Commit hashes and image digests are random too, but not secret. They stay only next to one of these words.
HASH = re.compile(
    r"(?<![A-Za-z])(?:commits?|sha-?1?|rev|revision|checkout|cherry-pick|revert|reset|show|log|diff|tree|blob)[\"'`:=/ \t@(]{1,4}([0-9a-f]{40})(?![A-Za-z0-9])"
    r"|\buses:[ \t]*[\w.-]+/[\w./-]+@([0-9a-f]{40})(?![A-Za-z0-9])"
    r"|\bsha256:([0-9a-f]{64})(?![A-Za-z0-9])", re.I)
UUID = re.compile(r"(?<![A-Za-z0-9])[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}(?![A-Za-z0-9])", re.I)
RUN = re.compile(r"[A-Za-z0-9+/_.~-]{20,}={0,2}")
SYMBOLS = re.compile(r"(?<!\S)[\"'`(]*([A-Za-z0-9!@#$%^&*?+=~._-]{12,})")
CHUNK = re.compile(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])")
# The 180 most common letter pairs in technical text. They cover 89% of the pairs in
# real words and 27% of the pairs in random letters.
PAIRS = frozenset("""
    ab ac ad ag ai al am an ap ar as at au ay ba be bl bo bu ca ce ch ci ck cl co cr ct
    cu da de di do ds ea ec ed ee ef el em en ep er es et ev ex fa fe ff fi fo fr fu ge
    gh gi ha he hi ho ia ib ic id ie if ig il im in io ip ir is it iv ke la ld le li ll
    lo ls lt lu ly ma me mi mo mp na nc nd ne ng ni no ns nt nu ob oc od ol om on oo op
    or os ot ou ov ow pa pe pi pl po pp pr pt qu ra rc rd re rg ri rm rn ro rr rs rt ru
    ry sa sc se sh si so sp ss st su ta te th ti to tr ts tt tu ty ub ue ui ul um un up
    ur us ut va ve vi wa wh wi wo xt yp
""".split())


def classes(text):
    return [any(c.islower() for c in text), any(c.isupper() for c in text), any(c.isdigit() for c in text)]


def is_wordy(atom):
    """True if at least half of the letters and digits belong to pronounceable words."""
    wordy = 0
    for chunk in CHUNK.findall(atom):
        pairs = [chunk[i:i + 2].lower() for i in range(len(chunk) - 1)]
        if len(chunk) >= 3 and sum(p in PAIRS for p in pairs) >= 0.6 * len(pairs):
            wordy += len(chunk)
    return wordy * 2 >= len(atom)


def is_random(run):
    """True if the run has 16 or more characters in a row that don't look like words.

    Separators can split a random string into short parts, so 12 are enough if the run
    also has all three classes of characters and few words.
    """
    streak = odd = wordy = 0
    for atom in re.findall(r"[A-Za-z0-9]+", run):
        if atom.isdigit() or (len(atom) <= 3 and sum(classes(atom)) < 2):
            continue  # Dates, versions, and short names say nothing either way.
        if is_wordy(atom):
            wordy += len(atom)
            streak = 0
        else:
            odd += len(atom)
            streak += len(atom)
        if streak >= 16:
            return True
    return odd >= 12 and wordy * 2 < odd and all(classes(run))


def is_mixed(value):
    """True for a short value that looks like a password: in quotes, or letters with digits or symbols."""
    quoted = re.match(r"[\"'`]\S+[\"'`]", value)
    value = value.strip("\"'`*.,;()[]|")
    if len(value) < 6 or PLACEHOLDER.fullmatch(value.split("=", 1)[-1]) or PATH.fullmatch(value):
        return False
    if len(value) >= 8 and all(classes(value)[:2]) and not is_wordy(value):
        return True
    return bool(quoted or re.search(r"[A-Za-z]", value) and re.search(r"[0-9!@#$%^&?+~]", value))


def value_end(text, start, tight):
    """Return where the value that starts at `start` ends."""
    line_start = text.rfind("\n", 0, start) + 1
    line_end = text.find("\n", start)
    line_end = len(text) if line_end < 0 else line_end
    quote = re.compile(r"\"|'" if tight else r"\"|'|`+").match(text, start, line_end)
    if quote:
        mark = re.escape(quote.group())
        closed = re.compile(r"%s(?:\\.|(?!%s)[^\\\n])*%s" % (mark, mark, mark)).match(text, start, line_end)
        return closed.end() if closed else line_end
    if tight:
        end = re.compile(r"\S*").match(text, start, line_end).end()
        return end - 1 if end - start > 1 and text[end - 1] in "\"'`" else end
    if text.count("`", line_start, start) % 2:  # Inside inline code, which ends at the next backtick.
        end = text.find("`", start, line_end)
        return end if end >= 0 else line_end
    if re.compile(r"[ \t]*\|").match(text, line_start, start):  # Inside a table row.
        cell = re.compile(r"[ \t]\|").search(text, start, line_end)
        return cell.start() if cell else line_end
    return line_end


def indent_of(text, line_start):
    return re.compile(r"[ \t]*").match(text, line_start).end() - line_start


def find_pem(text):
    pos = 0
    while True:
        begin = PEM_BEGIN.search(text, pos)
        if not begin:
            return
        label = begin.group(1).strip()
        end = re.compile(r"(?<!-)-{3,} ?END[ \t]+%s[ \t]*-*" % re.escape(label), re.I).search(text, begin.end())
        pos = end.end() if end else len(text)  # Without a matching END, hide the rest of the file.
        public = re.search(r"CERTIFICATE|PUBLIC|PARAMETERS|CRL", label, re.I) and "PRIVATE" not in text[begin.start():pos].upper()
        yield begin.start(), pos, "pem" if public else "private-key"


def find_urls(text):
    for match in URL_USER.finditer(text):
        user = match.group(1)
        host = user.split("/", 1)[0]
        if ":" not in host:
            if "/" in user or user == "git" or PLACEHOLDER.fullmatch(user):
                continue  # https://host/@scope, ssh://git@host
        elif re.match(r"[^:@]+:\d{1,5}/", user) or PLACEHOLDER.fullmatch(user.split(":", 1)[1]):
            continue  # http://localhost:4873/@scope, https://user:${TOKEN}@host
        yield match.start(1), match.end(1), "url-credentials"


def find_values_below(text, name_start, pos, block):
    """The values of a name that has nothing after it on its own line.

    In a YAML block (| or >), every line. Otherwise, lines with one word and the values of
    "name: word" lines. Sentences stay, because "Secrets:" can be a heading in a document.
    """
    indent = indent_of(text, text.rfind("\n", 0, name_start) + 1)
    first, skipped = True, 0
    while pos < len(text) and skipped < 4:
        line_end = text.find("\n", pos)
        line_end = len(text) if line_end < 0 else line_end
        content = text[pos:line_end].strip()
        if not content or content.startswith("```"):
            skipped += 1
            pos = line_end + 1
            continue
        nested = indent_of(text, pos) > indent
        bullet = re.match(r"[-*+>][ \t]+", content)
        if not nested and (block or not (first or bullet)):
            return
        word = re.compile(r"[ \t]*(?:[-*+>][ \t]+)?(?:[\"']?[\w.-]+[\"']?[ \t]*[:=][ \t]*)?(\S*\w\S*)[ \t]*").fullmatch(text, pos, line_end)
        if block:
            yield pos, line_end, "assignment"
        elif word and not PLACEHOLDER.fullmatch(word.group(1).strip("\"'`,")):
            yield word.start(1), word.end(1), "assignment"
        elif not nested:
            return
        first, skipped = False, 0
        pos = line_end + 1


def find_assignments(text):
    covered = 0  # Everything up to here is hidden to the end of its line.
    for match in ASSIGNMENT.finditer(text):
        start = match.end()
        if start <= covered:
            continue
        end = value_end(text, start, "=" in match.group(2) and not match.group(1) and not match.group(3))
        value = text[start:end].strip()
        if match.group(2) not in (":", "：") and value in ("", "`"):
            continue  # An empty variable, such as `API_KEY=`
        if value and value not in ("{", "[", "(", "\\") and not re.fullmatch(r"[|>][+-]?\d?", value):
            if not PLACEHOLDER.fullmatch(value.strip("\"'`.,;)")):
                yield start, end, "assignment"
                if end == len(text) or text[end] == "\n":
                    covered = end
            continue
        yield from find_values_below(text, match.start(), end + 1, value[:1] in ("|", ">"))
    for pattern in (OPTION, CALL, LOGIN):
        for match in pattern.finditer(text):
            end = value_end(text, match.end(), True)
            if not PLACEHOLDER.fullmatch(text[match.end():end].strip("\"'`.,;)")):
                yield match.end(), end, "assignment"
    for match in XML.finditer(text):
        group = match.lastindex
        if not PLACEHOLDER.fullmatch(match.group(group).strip("\"' ")):
            yield match.start(group), match.end(group), "assignment"
    for match in PROSE.finditer(text):
        if is_mixed(match.group(1)):
            yield match.start(1), match.end(1), "assignment"


def header_kind(cell):
    """0: not the name of a secret. 1: only "key", which is often something else. 2: any other name."""
    if len(cell) > 60 or not HEADER.fullmatch(cell):
        return 0
    return 1 if re.fullmatch(r"keys?", cell.strip(" \t*`"), re.I) else 2


def find_table_cells(text):
    """Secrets in a Markdown table: under a "Password" header, or next to a "Password" cell."""
    columns, pos = [], 0
    lines = text.split("\n")
    for line, below in zip(lines, lines[1:] + [""]):
        cells = [(pos + m.start(), m.group()) for m in re.finditer(r"(?<=\|)[^|]+", line)] if line.lstrip().startswith("|") else []
        kinds = [header_kind(cell) for _, cell in cells]
        header = bool(re.fullmatch(r"[ \t|:-]*-[ \t|:-]*", below))
        if header or not cells:
            columns = kinds
        for i, (start, cell) in enumerate(cells):
            value = cell.strip()
            left = kinds[i - 1] if i else 0
            above = columns[i] if not header and i < len(columns) else 0
            any_value = max(left, above) == 2 and not header
            if re.fullmatch(r"[:-]*", value) or PLACEHOLDER.fullmatch(value.strip("`")):
                continue
            if any_value or ((left or above) and is_mixed(value)):
                yield start, start + len(cell), "assignment"
        pos += len(line) + 1


def find_random(text):
    text = HASH.sub(lambda m: re.sub(r"[0-9a-fA-F]{40,}", lambda h: " " * len(h.group()), m.group()), text)
    for match in UUID.finditer(text):
        yield match.start(), match.end(), "random"
    for match in RUN.finditer(text):
        if is_random(match.group()):
            yield match.start(), match.end(), "random"
    for match in SYMBOLS.finditer(text):
        value = match.group(1)
        if all(classes(value)) and len(re.findall(r"[!@#$%^&*?+=~]", value)) >= 2 and not is_wordy(re.sub(r"\W", "", value)):
            yield match.start(1), match.end(1), "random"


def find_all(text):
    spans = [(m.start(), m.end(), name) for name, pattern in KNOWN for m in pattern.finditer(text)]
    for find in (find_pem, find_urls, find_assignments, find_table_cells, find_random):
        spans.extend(find(text))
    # A password found once is hidden everywhere else in the file too.
    values = set()
    for start, end, kind in spans:
        value = text[start:end].strip().strip("\"'`")
        values.update((v, kind) for v in [value] + value.split(":", 1)[1:] if is_mixed(v) and not re.search(r"\s", v))
    for value, kind in values:
        start = text.find(value)
        while start >= 0:
            spans.append((start, start + len(value), kind))
            start = text.find(value, start + len(value))
    merged = []
    for start, end, kind in sorted(spans):
        if merged and start < merged[-1][1]:
            last = merged[-1]
            merged[-1] = (last[0], max(last[1], end), min(last[2], kind, key=PRIORITY.index))
        else:
            merged.append((start, end, kind))
    return merged


def read_text(path):
    """Return (text, encoding). Lines end only at a line feed, as in sed and editors."""
    with open(path, "rb") as file:
        data = file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("too large")
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        encoding = "utf-16"
    else:
        encoding = "utf-8-sig" if data.startswith(codecs.BOM_UTF8) else "utf-8"
    text = data.decode(encoding)
    if "\0" in text:
        raise ValueError("binary")
    return text, encoding


def redact(text):
    """Return (lines, findings, hidden), where findings is [(line, type)] and hidden is [line]."""
    lines, hidden = [], []
    for number, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        # Invisible characters could split a token to get past the patterns, so remove them first.
        clean = "".join(c for c in line.replace("\r", " ") if c == "\t" or unicodedata.category(c) not in ("Cc", "Cf"))
        if clean != line.replace("\r", " "):
            hidden.append(number)
        lines.append(clean)
    text = "\n".join(lines)
    breaks = [m.start() for m in re.finditer("\n", text)]
    out, findings, pos = [], [], 0
    for start, end, kind in find_all(text):
        out.append(text[pos:start])
        number = bisect.bisect_left(breaks, start) + 1
        rows = text[start:end].count("\n") + 1
        findings.extend((number + i, kind) for i in range(rows))
        out.append("\n".join(["[REDACTED:%s]" % kind] * rows))
        pos = end
    lines = ("".join(out) + text[pos:]).split("\n")
    if lines[-1] == "":
        lines.pop()
    return lines, findings, hidden


def summary(findings):
    """Return the findings as text, with lines in a row joined: "line 4 jwt, lines 9-20 private-key"."""
    ranges = []
    for line, kind in dict.fromkeys(findings):
        if ranges and ranges[-1][2] == kind and ranges[-1][1] == line - 1:
            ranges[-1][1] = line
        else:
            ranges.append([line, line, kind])
    return ", ".join("line %d %s" % (a, kind) if a == b else "lines %d-%d %s" % (a, b, kind) for a, b, kind in ranges) or "none"


def main(args):
    if len(args) not in (1, 2) or (len(args) == 2 and not re.fullmatch(r"\d+-\d+", args[1])):
        raise SystemExit("usage: python redact.py FILE [FIRST-LAST]")
    lines, findings, hidden = redact(read_text(args[0])[0])
    first, last = map(int, args[1].split("-")) if len(args) == 2 else (1, len(lines))
    out = ["%d\t%s" % (n, line) for n, line in enumerate(lines, 1) if first <= n <= last]
    note = "; invisible characters removed: line %s" % ", ".join(map(str, hidden)) if hidden else ""
    out.append("[redact.py: %d lines; redacted: %s%s]" % (len(lines), summary(findings), note))
    sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8", "replace"))
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception as error:  # A traceback or a decoding error could quote the file.
        reason = error.strerror if isinstance(error, OSError) else "not readable as text"
        sys.stderr.write("redact.py: failed (%s: %s). Nothing was printed.\n" % (type(error).__name__, reason))
        sys.exit(1)
