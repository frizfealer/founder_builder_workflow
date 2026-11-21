"""The data file's half of the drift check: does data.json still agree with the spec and with itself?

Every entry of data.json is labelled 'from the spec' or 'free choice'. A 'from the spec' entry has
  ref      the claim and rule ids it rests on; each must exist in the spec
  quote    words of the spec it takes; each must appear in the text of one cited id
  wording  "builder's own" when its value holds words the cited text does not; an entry without it
           must have every word of its value in the cited text, and a number value must appear there,
           as digits or as a number word ("two")
  label    (optional) the scenario label its value plays, such as "an amount different from the one
           confirmed"; the value must fit it

The cited text of a claim is its row in the claims table plus the Systems row of the system it names.
The cited text of a rule is its section in rules.md plus each row of "What the agent does" that names it.

`problems()` lists what no longer holds; conftest.py stops a test run on any, as it does for a feature
file that differs from the spec.
"""
import re

from harness.data import data, lint, rule_text, scenario, spec, values, world_scenarios

SCENARIOS = world_scenarios()  # every scenario with World lines
OWN = "builder's own"
LABEL_KEYS = {"source", "ref", "quote", "note", "wording", "label", "world_step", "model_step", "model_steps", "means",
              "order", "judge", "is_error"}
SECTIONS = ("values", "tools", "answers", "fake", "visitor", "agent", "judge_questions")
SINGLE = ("spec", "judge_instruction", "action_limit")
NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}


def entries(d=None):
    """Every labelled entry of data.json: (path, entry)."""
    d = d or data()
    for key in SINGLE:
        yield key, d[key]
    for section in SECTIONS:
        for key, e in d[section].items():
            yield f"{section}.{key}", e


def norm(text):
    return lint().norm(text)


def cited_text(ref_id):
    """The normalized text of one claim or rule id; None when the spec has no such id."""
    s = spec()
    claim = next((c for c in s["claims"] if c["id"] == ref_id), None)
    if claim:
        cells = [v for k, v in claim.items() if k != "id"]
        cells += [v for row in s["systems"] if row["system"] == claim["system"] for v in row.values()]
        return norm(" | ".join(cells))
    if any(r["id"] == ref_id for r in s["rules"]):
        rows = [f"{a['situation']} | {a['the agent']}" for a in s["agent"]
                if ref_id in re.findall(r"[CR]-\d+", a["rules"])]
        return norm("\n".join([rule_text(ref_id), *rows]))
    return None


def said(x):
    """The strings and numbers an entry gives (its label fields left out), templates such as '{order_number}' too."""
    if isinstance(x, dict):
        return [y for k, v in x.items() if k not in LABEL_KEYS for y in said(v)]
    if isinstance(x, list):
        return [y for v in x for y in said(v)]
    return [] if isinstance(x, bool) or x is None else [x]


def fits(value, label):
    """Whether a value fits a scenario label; None for a label it cannot read."""
    if label == "an amount different from the one confirmed":
        return isinstance(value, str) and bool(re.fullmatch(r"\$\d+\.\d\d", value)) and \
            value not in (values()["total_paid"], values()["other_total_paid"])
    return None


def has_number(value, text):
    words = [str(value)] + ([NUMBER_WORDS[value]] if value in NUMBER_WORDS else [])
    return any(re.search(rf"(?<![\w-]){w}(?![\w-])", text) for w in words)


def entry_problems(d=None):
    """What the labels, refs, quotes, wording flags and scenario labels of the entries get wrong."""
    out = []
    world = [line for sc in SCENARIOS for line in scenario(sc)["world"]]
    for path, e in entries(d):
        source = e.get("source")
        if source == "free choice":
            continue
        if source != "from the spec":
            out.append(f"{path}: labelled neither 'from the spec' nor 'free choice'")
            continue
        refs = e.get("ref")
        if not isinstance(refs, list) or not refs or not all(isinstance(r, str) for r in refs):
            out.append(f"{path}: ref is not a list of claim or rule ids")
            continue
        texts = {r: cited_text(r) for r in refs}
        out += [f"{path}: cites {r}, which the spec does not have" for r, t in texts.items() if t is None]
        cited = [t for t in texts.values() if t]
        quotes = e.get("quote")
        if not isinstance(quotes, list) or not quotes:
            out.append(f"{path}: quotes no words of the spec")
        else:
            out += [f"{path}: the quote {q!r} is in none of {', '.join(refs)}" for q in quotes
                    if not any(norm(q) in t for t in cited)]
        value = e.get("value")
        if isinstance(value, int) and not isinstance(value, bool) and not any(has_number(value, t) for t in cited):
            out.append(f"{path}: its number {value} is in none of {', '.join(refs)}")
        if e.get("wording") not in (None, OWN):
            out.append(f"{path}: wording is {e['wording']!r}; the only flag is {OWN!r}")
        if e.get("wording") != OWN:
            own = [x for x in said(e) if isinstance(x, str) and not re.fullmatch(r"\{\w+\}", x)
                   and not any(norm(x) in t for t in cited)]
            if own:
                out.append(f"{path}: {own[0]!r} is not in the cited text and the entry does not say its wording is {OWN!r}")
        if "label" in e:
            if not any(e["label"] in line for line in world):
                out.append(f"{path}: label {e['label']!r} is in no World line of the scenarios")
            if not fits(value, e["label"]):
                out.append(f"{path}: value {value!r} does not fit its label {e['label']!r}")
    labels = [e["label"] for _, e in entries(d) if "label" in e]
    out += [f"World line {line!r} names a number no data entry is labelled for" for line in dict.fromkeys(world)
            if re.search(r"\d", line) and not any(lab in line for lab in labels)]
    return out


def world_problems(d=None):
    """World lines of the scenarios that nothing plays, and visitor entries for lines no scenario has."""
    from harness.fake import SITUATIONS, is_world_event, outcome_of
    d = d or data()
    out = []
    firsts = [scenario(sc)["world"][0] for sc in SCENARIOS]
    out += [f"Given line {line!r}: the fake has no starting situation for it" for line in dict.fromkeys(firsts)
            if line not in SITUATIONS]
    lines = [line for sc in SCENARIOS for line in scenario(sc)["world"][1:]]
    steps = {v["world_step"] for v in d["visitor"].values()}
    for line in dict.fromkeys(lines):
        o = outcome_of(line)
        if o and o.answer not in d["answers"]:
            out.append(f"World line {line!r}: no answer {o.answer!r} in data.json")
        if not o and not is_world_event(line) and line not in steps:
            out.append(f"World line {line!r}: no visitor sentence in data.json")
    out += [f"visitor.{k}: world step {v['world_step']!r} is in none of the scenarios"
            for k, v in d["visitor"].items() if v["world_step"] not in lines]
    return out


def problems():
    return entry_problems() + world_problems()
