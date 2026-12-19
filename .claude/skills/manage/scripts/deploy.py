"""What a product's files say about a deploy, read from their text: what an added migration does to the
database, which environment variables render.yaml names, which ones the deploy guide records as entered,
and whether it records that the Blueprint syncs by hand. checks.py before-deploy puts them together.
"""
import re

# The guide's two records; SKILL.md's before-deploy bullet gives the form the guide writes each in.
ENTERED = re.compile(r"^Entered in Render\b.*?(?=^\s*$|\Z)", re.M | re.S)
MANUAL_SYNC = re.compile(r"^Blueprint sync: manual\b", re.M)
# A name in render.yaml whose value Render must hold: an environment variable, or a group of them.
BLUEPRINT_NAME = re.compile(r"""(?<![\w-])["']?(?:key|fromGroup)["']?\s*:\s*["']?([\w.-]+)""")

SQL_TOKEN = re.compile(r"""
    (?P<skip>\s+|--[^\n]*|/\*(?:(?!/\*|\*/).)*\*/)
  | (?P<text>[eE]'(?:[^'\\]|\\.|'')*'|'(?:[^']|'')*'|\$(?P<tag>[A-Za-z_]\w*|)\$.*?\$(?P=tag)\$)
  | (?P<quoted>"(?:[^"]|"")*")
  | (?P<word>[^\W\d][\w$]*)
  | (?P<other>.)""", re.X | re.S)

NAME = r'(?:[^\W\d][\w$]*|"\S*")'
TABLE = rf"{NAME}(?: \. {NAME})?"
CREATE_TABLE = re.compile(rf"create table (?:if not exists )?{TABLE} \( \)")
CREATE_INDEX = re.compile(r"create (?:unique )?index .+")
ALTER_TABLE = re.compile(rf"alter table (?:if exists )?(?:only )?{TABLE} (add .+)")
ADD_COLUMN = re.compile(rf"add (?:column (?:if not exists )?"
                        rf"|(?!(?:column|constraint|check|unique|primary|foreign|exclude|not) )){NAME} .+")


# The version whose src/sqlMigration.ts up_migration follows. tests/test_deploy.py fails when the habit tracker
# installs another: read that file again before changing this.
NODE_PG_MIGRATE = "9.0.1"


def up_migration(text):
    """The part of a migration file that a deploy runs, cut as node-pg-migrate cuts it (NODE_PG_MIGRATE): from
    the "-- Up Migration" comment to the "-- Down Migration" one, or the whole file when it has no "up"
    comment."""
    up, down = (re.search(rf"^\s*--[\s-]*{d}\s+migration", text, re.I | re.M) for d in ("up", "down"))
    if not up:
        return text
    return text[up.start():down.start() if down and down.start() >= up.start() else None]


def sql_statements(text):
    """Each statement as its tokens: an unquoted word in lower case, a quoted name with its quotes, any
    string as '' and any other character by itself. Raises ValueError on a string or a comment whose end
    it cannot tell, a nested comment included."""
    statements = [[]]
    for m in SQL_TOKEN.finditer(text):
        kind, token = m.lastgroup, m.group()
        if kind == "other" and (token in "'\"" or text.startswith("/*", m.start())):
            raise ValueError("a string or a comment whose end cannot be told")
        if token == ";":
            statements.append([])
        elif kind != "skip":
            statements[-1].append({"word": token.lower(), "text": "''"}.get(kind, token))
    return [s for s in statements if s]


def top_level(tokens):
    """tokens without what stands in brackets; a pair of brackets leaves its "(" and ")"."""
    depth, out = 0, []
    for t in tokens:
        depth -= t == ")"
        if depth == 0:
            out.append(t)
        depth += t == "("
    return out


def only_adds(tokens):
    """Whether a statement does nothing but create a table, add an index or add columns to a table. It
    knows the plain forms of the three; every other statement is False, a harmless one too."""
    flat = " ".join(re.sub(r"\s", "_", t) for t in top_level(tokens))
    if CREATE_TABLE.fullmatch(flat) or CREATE_INDEX.fullmatch(flat):
        return True
    alter = ALTER_TABLE.fullmatch(flat)
    return bool(alter) and all(ADD_COLUMN.fullmatch(action) for action in alter.group(1).split(" , "))


def migration_faults(path, text):
    """One line for each statement of an added migration file that does more than only_adds allows, or the one
    line saying why the file cannot be judged: it is not .sql, or a string or a comment has no clear end."""
    if not path.endswith(".sql"):
        return [f"{path}: not an .sql file, so what it does to stored data cannot be read"]
    try:
        statements = sql_statements(up_migration(text))
    except ValueError as e:
        return [f"{path}: {e}"]
    return [f"{path}: {' '.join(s)[:100]}" for s in statements if not only_adds(s)]


def blueprint_names(text):
    """The environment variables, and the groups of them, a render.yaml names outside its comments."""
    return list(dict.fromkeys(BLUEPRINT_NAME.findall(re.sub(r"(?m)(?:^|\s)#.*$", "", text))))


def entered_names(guide):
    return {name for part in ENTERED.findall(guide) for name in re.findall(r"`([^`]+)`", part)}


def syncs_by_hand(guide):
    return bool(MANUAL_SYNC.search(guide))
