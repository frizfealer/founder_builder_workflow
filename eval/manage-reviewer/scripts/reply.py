#!/usr/bin/env python3
"""Read a manager-reviewer reply: its verdict, its problems with the file and lines each cites, and
the commands it names. The one place that knows the reply's form (.claude/skills/manage/agents/
reviewer.md, Return); trial.py and grade_reviews.py both read replies through it.

Reviewers write the Commands section in several shapes (tasks/reviews/ holds them): bare lines, a
fenced block, or a list whose items start with the command as inline code, or start with prose
and hold the command as inline code on a line below. All are read.
Standard library only.
"""
import re
import shlex

SECTION = re.compile(r"^\*\*(?P<name>[A-Z][A-Za-z -]*?):?\*\*:?(?P<rest>.*)$")
ITEM = re.compile(r"^(?:[-*]|\d+[.)])\s+(?P<text>.*)$")
LABEL = re.compile(r"\b(blocking|minor|pre-existing)\b", re.I)
# path:12, path:12-20, path:12,15 or `path` line(s) 12-20; a bare :12 after a path cites that path
PATH = r"(?P<path>(?:[\w.@+-]+/)*[\w@+-][\w.@+-]*\.\w+)"
LINES = r"(?P<lines>\d+(?:\s*[-–]\s*\d+)?(?:\s*,\s*\d+(?:\s*[-–]\s*\d+)?)*)"
CITE = re.compile(PATH + r"`?(?::|`?,?\s+lines?\s+)" + LINES)
BARE_CITE = re.compile(r"(?<![\w./])`?:" + LINES)
FILE = re.compile(r"(?<![\w/.])" + PATH + r"(?![\w/])")


def verdict(text):
    """The first line, stripped: 'VERDICT: PASS', 'VERDICT: FAIL' or whatever else it is."""
    return text.strip().splitlines()[0].strip() if text.strip() else ""


def sections(text):
    """{name: text} for each bold section heading at the start of a line (`**Problems:**`); the
    text holds the rest of the heading line, then every line up to the next heading."""
    out, name, lines = {}, None, []
    for line in text.splitlines():
        m = SECTION.match(line.strip())
        if m:
            if name is not None:
                out[name] = "\n".join(lines)
            name, lines = m.group("name").strip(), [m.group("rest")]
        elif name is not None:
            lines.append(line)
    if name is not None:
        out[name] = "\n".join(lines)
    return out


def items(section_text):
    """The top-level list items of a section, each with its indented continuation lines joined."""
    out = []
    for line in section_text.splitlines():
        m = ITEM.match(line)
        if m and not line[:1].isspace():
            out.append(m.group("text"))
        elif out and line.strip():
            out[-1] += "\n" + line.strip()
    return out


def ranges(lines_text):
    """'12-20, 25' -> [(12, 20), (25, 25)]."""
    out = []
    for part in lines_text.split(","):
        a, _, b = part.replace("–", "-").partition("-")
        out.append((int(a), int(b or a)))
    return out


def citations(text):
    """[(path, [(start, end), ...])] for every file and line the text cites, in order. A bare
    `:12` cites the path cited last before it."""
    out, last, pos = [], None, 0
    spans = sorted([(m.start(), "cite", m) for m in CITE.finditer(text)]
                   + [(m.start(), "bare", m) for m in BARE_CITE.finditer(text)], key=lambda s: s[0])
    for start, kind, m in spans:
        if start < pos:
            continue
        if kind == "cite":
            last = m.group("path")
            out.append((last, ranges(m.group("lines"))))
        elif last is not None:
            out.append((last, ranges(m.group("lines"))))
        pos = m.end()
    return out


def files_named(text):
    """Every file path the text names, cited with lines or not."""
    return [m.group("path") for m in FILE.finditer(text)]


def problems(text):
    """[{'label': 'blocking'|'minor'|'pre-existing'|None, 'text': str}] from the Problems section.
    The label is the first label word on the item's first line."""
    sec = sections(text).get("Problems", "")
    out = []
    for item in items(sec):
        m = LABEL.search(item.splitlines()[0])
        out.append({"label": m.group(1).lower() if m else None, "text": item})
    return out


def failed(text):
    """True when the manager counts the review as a fail (manage.md step 5): its first line is not
    `VERDICT: PASS`, or a problem is labelled blocking."""
    return verdict(text) != "VERDICT: PASS" or any(p["label"] == "blocking" for p in problems(text))


def _quotes_close(command):
    """True when the shell would read command with every quote closed."""
    try:
        shlex.split(command)
        return True
    except ValueError:
        return False


def _code_span(line):
    """The command a line starts with as inline code, or None. A command may hold backticks of its
    own, so the span ends at the first backtick that is not backslash-escaped, closes the
    command's quotes, and is followed by the end of the line, a space or a punctuation mark; else
    at the line's last backtick."""
    if line.startswith("``"):
        end = line.find("``", 2)
        return line[2:end].strip() if end > 2 else None
    if not line.startswith("`"):
        return None
    ticks = [i for i, c in enumerate(line) if c == "`" and i > 0 and line[i - 1] != "\\"]
    for i in ticks:
        if re.match(r"($|\s|[.,;:)])", line[i + 1:]) and _quotes_close(line[1:i]):
            return line[1:i]
    return line[1:ticks[-1]] if ticks else None


def _item_commands(item):
    """The commands of one list item: the inline code it starts with; else, when it starts with
    prose, the inline code right after a colon of its first line (`label: `, or `**label:** `),
    and each line under it that is inline code, bare or as a sub-item. Under prose, inline code
    with no space in it is a file cited, not a command."""
    lines = item.splitlines()
    c = _code_span(lines[0])
    if c:
        return [c]
    after_colon = re.search(r":\**\s+(`.*)$", lines[0])
    starts = ([after_colon.group(1)] if after_colon else []) + [ITEM.sub(r"\g<text>", line) for line in lines[1:]]
    found = (_code_span(s) for s in starts)
    return [c for c in found if c and " " in c]


def _prose(line):
    """A line of the reviewer's own words, not a command: commands start lowercase (uv, git, grep,
    !, cd), sentences start with a capital."""
    return line[:1].isupper()


def commands(text):
    """(commands, unread) from the Commands section: the commands in order, and the list items of
    the section that hold no command, for the trial's warnings. The section's shape is taken from
    its lines: any fence, else its first line after the heading, a list item or a bare command line. Bare lines and
    a list both end at the first line of prose that is not indented (a 'Files reviewed:' note);
    list items between bare lines describe the command above them and are skipped."""
    sec = sections(text).get("Commands")
    if sec is None:
        return [], []
    body = sec.partition("\n")[2]
    lines = body.splitlines()
    first = next((line.strip() for line in lines if line.strip()), "")
    if any(line.strip().startswith("```") for line in lines):
        out, inside = [], False
        for line in lines:
            if line.strip().startswith("```"):
                inside = not inside
            elif inside and line.strip() and not line.strip().startswith("#"):
                if out and out[-1].endswith("\\"):
                    out[-1] = out[-1][:-1].rstrip() + " " + line.strip()
                else:
                    out.append(line.strip())
        return out, []
    if ITEM.match(first):
        kept = []
        for line in lines:
            if line.strip() and not line[:1].isspace() and not ITEM.match(line) and _prose(line):
                break
            kept.append(line)
        out, unread = [], []
        for item in items("\n".join(kept)):
            found = _item_commands(item)
            (out.extend(found) if found else unread.append(item.splitlines()[0]))
        return out, unread
    out = []
    for line in lines:
        s = line.strip()
        if not s or ITEM.match(s) or line[:1].isspace():
            continue
        if _prose(s):
            break
        out.append(s)
    return out, []
