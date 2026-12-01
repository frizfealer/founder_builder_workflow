"""Task 161's state-by-message check of the café spec under test (old-spec/, the spec at b12757d).

Standard library and check.py only; it makes no model call. Run from the worktree root:

    uv run python eval/agent-spec/state-message-test/check_state_message.py

It reads old-spec/model.py, rows.py (the message kinds and row conditions the first helper wrote),
open-model/model.py and blind_rules.py, prints a summary, and writes it to check_output.txt along
with three files of data:

- pairs.json: each pair of state and message kind where two or more rows of "What the agent does"
  apply, or none but a fallback row. The states are those old-spec/model.py reaches in which the
  agent has spoken and the turn is the visitor's (only visitor steps leave them, or none: ended
  conversations included). A pair's state is the state as the rows see it for that kind: the values
  of the fields some row condition read anywhere in the walk for that kind. Model states that agree
  on those fields get the same rows for that kind, so they make one pair; it gives how many model states it holds and
  the shortest path to each different last thing the agent did.
- not_walked.json: each such model state and message kind for which old-spec/model.py has no
  visitor step (open-model/model.py's KIND_OF_STEP gives the kind of each old visitor step).
- open_walk.json: check.py's walk (explore, find_breaks) of open-model/model.py, once with the old
  model's own rule checkers and once with blind_rules.py's: each break with its shortest path and
  whether the other set has a checker of the same rule that fires on that path, or on the end the
  visitor's leaving makes from its last state; and each state in which the agent has no step.

It measures and does not gate: it exits 0 whatever it lists.
"""
import importlib.util
import json
import sys
from dataclasses import fields
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / ".claude" / "skills" / "agent-spec" / "scripts"))
import check  # noqa: E402  the agent-spec skill's model checker, unchanged

OLD_SPEC = HERE / "old-spec"
OPEN_MODEL = HERE / "open-model"


def load_module(path):
    spec = importlib.util.spec_from_file_location(f"t161_{path.parent.name}_{path.stem}".replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses look the module up while the file runs
    spec.loader.exec_module(mod)
    return mod


def visitor_turns(m, parent, edges):
    """Reachable states in which the agent has spoken and only visitor steps leave, or none (an ended
    conversation), in check.py's breadth-first order, so a state comes after every state nearer the start."""
    return [s for s in parent
            if all(st.actor == "customer" for st, _ in edges[s])
            and any(st.actor == "agent" for st in check.path_to(parent, s))]


class _Recorder:
    """A state that notes the name of each field a row condition reads through it."""

    def __init__(self, state, read):
        self._state = state
        self._read = read

    def __getattr__(self, name):
        self._read.add(name)
        return getattr(self._state, name)


def _jsonable(value):
    return sorted(value) if isinstance(value, (set, frozenset)) else value


def _state_dict(s):
    return {f.name: _jsonable(getattr(s, f.name)) for f in fields(s)}


def _last_did(path):
    return [st.label for st in path if st.actor == "agent"][-1]


def listed_pairs(m, rows, kinds):
    """(pairs, fields read per kind): each pair of state as the rows see it and message kind where two
    or more non-fallback rows apply or none does, in the order of the first model state of each."""
    parent, edges = check.explore(m)
    read = {kind: set() for kind in kinds}
    tried = []
    for s in visitor_turns(m, parent, edges):
        for kind in kinds:
            state = _Recorder(s, read[kind])
            tried.append((s, kind, [i for i, r in enumerate(rows, 1) if r["applies"](state, kind)]))
    read_fields = {kind: sorted(read[kind]) for kind in kinds}
    fallback = {i for i, r in enumerate(rows, 1) if r.get("fallback")}
    groups = {}
    for s, kind, applying in tried:
        key = (tuple(getattr(s, f) for f in read_fields[kind]), kind)
        group = groups.setdefault(key, {"applying": applying, "states": []})
        # For this kind the conditions read only read_fields[kind], so equal values there give equal rows.
        assert group["applying"] == applying, (key, group["applying"], applying)
        group["states"].append(s)
    pairs = []
    for (values, kind), group in groups.items():
        main = [i for i in group["applying"] if i not in fallback]
        if len(main) == 1:
            continue
        examples = {}
        for s in group["states"]:
            path = check.path_to(parent, s)
            examples.setdefault(_last_did(path), [st.label for st in path])
        pairs.append({
            "id": f"P{len(pairs) + 1:02d}",
            "kind": kind,
            "finding": "two or more rows apply" if main else "no row applies" + (" but the fallback" if group["applying"] else ""),
            "rows": [{"row": i, "situation": rows[i - 1]["situation"]} for i in group["applying"]],
            "state_as_rows_see_it": {f: _jsonable(v) for f, v in zip(read_fields[kind], values)},
            "model_states": len(group["states"]),
            "chart_states": sorted({m.chart(s) for s in group["states"]}),
            "examples": [{"agent_last_did": k, "path": p} for k, p in examples.items()],
        })
    return pairs, read_fields


def not_walked(m, kinds, kind_of_step):
    """Each state of visitor_turns and message kind for which m has no visitor step of that kind.
    kind_of_step maps every visitor step label of m to a kind, or to None when it is no kind."""
    parent, edges = check.explore(m)
    out = []
    for s in visitor_turns(m, parent, edges):
        walked = {kind_of_step[st.label] for st, _ in edges[s]}
        out += [{"kind": kind, "chart_state": m.chart(s), "agent_last_did": _last_did(check.path_to(parent, s)),
                 "state": _state_dict(s)} for kind in kinds if kind not in walked]
    return out, len(visitor_turns(m, parent, edges)) * len(kinds)


def _break_points(m, parent, edges, rules):
    """{(rule id, reason): [(state, step, next state)] up to the break, or ending in the end state}, found
    in find_breaks' own order, so each path is the one find_breaks reports."""
    found = {}
    for s in parent:
        if m.is_end(s):
            for r in rules:
                why = r.get("end") and r["end"](s)
                if why and (r["id"], why) not in found:
                    found[(r["id"], why)] = check.steps_on_path(parent, s)
        for st, t in edges[s]:
            for r in rules:
                why = r.get("step") and r["step"](s, st, t)
                if why and (r["id"], why) not in found:
                    found[(r["id"], why)] = check.steps_on_path(parent, s) + [(s, st, t)]
    return found


def _fires_on(m, rules, rule_id, steps):
    """Whether a checker of rule_id in rules fires on the path `steps`, or, if it is an end checker, on an
    end a visitor's step makes from the path's last state. An end checker fires only once the
    conversation ends, so without that a break the other set finds at a visitor's turn would count as
    one this set does not give, though it gives it as soon as the visitor leaves."""
    ends = [b for _, _, b in steps if m.is_end(b)]
    ends += [t for st, t in m.successors(steps[-1][2]) if st.actor == "customer" and m.is_end(t)]
    for r in rules:
        if r["id"] != rule_id:
            continue
        if r.get("step") and any(r["step"](a, st, b) for a, st, b in steps):
            return True
        if r.get("end") and any(r["end"](b) for b in ends):
            return True
    return False


def open_walk(m, own_rules, blind_rules):
    """check.py's walk of m with each set of rule checkers: its breaks, each marked with whether the other
    set has a checker of the same rule that fires on the break's path (see _fires_on); and the states with no step."""
    parent, edges = check.explore(m)
    sets = {"own": list(own_rules), "blind": list(blind_rules)}
    out = {"states": len(parent), "steps": sum(len(v) for v in edges.values())}
    for name, rules in sets.items():
        other = sets["blind" if name == "own" else "own"]
        breaks = check.find_breaks(m, parent, edges, rules)
        points = _break_points(m, parent, edges, rules)
        out[name] = []
        for key, path in breaks.items():
            if key[0] == "no-step":
                continue
            assert [st.label for _, st, _ in points[key]] == path, key
            out[name].append({"id": f"{name[0].upper()}{len(out[name]) + 1}", "rule": key[0], "reason": key[1], "path": path,
                              "other_set_fires_on_path": _fires_on(m, other, key[0], points[key])})
    no_step = {}
    for s in parent:
        if not m.is_end(s) and not edges[s]:
            key = (m.chart(s), getattr(s, "said", ""))
            no_step.setdefault(key, {"chart_state": key[0], "said": key[1], "model_states": 0,
                                     "path": [st.label for st in check.path_to(parent, s)]})
            no_step[key]["model_states"] += 1
    out["no_step"] = list(no_step.values())
    return out


def summary(pairs, read_fields, n_states, kinds, walked_not, n_tried, walk):
    two = sum(p["finding"] == "two or more rows apply" for p in pairs)
    lines = [
        f"Listed pairs: {len(pairs)} ({two} where two or more rows apply, {len(pairs) - two} where no row applies),"
        f" from {n_states} model states in which the agent has spoken times {len(kinds)} message kinds",
        "Fields the row conditions read, per kind:",
    ]
    lines += [f"  {kind}: {', '.join(read_fields[kind]) or 'none'}" for kind in kinds]
    for p in pairs:
        rows = ", ".join(str(r["row"]) for r in p["rows"]) or "none"
        lines.append(f"  {p['id']} {p['kind']}: {p['finding']} (rows {rows}); {p['model_states']} model states;"
                     f" {'; '.join(p['chart_states'])}")
    lines.append(f"Not walked by the old model: {len(walked_not)} of {n_tried} pairs of model state and message kind")
    lines.append(f"Open model: {walk['states']} states, {walk['steps']} steps")
    for name in ("own", "blind"):
        only = [b for b in walk[name] if not b["other_set_fires_on_path"]]
        lines.append(f"Breaks with the {name} checkers: {len(walk[name])}; only this set: {len(only)}")
        for b in walk[name]:
            mark = "" if b["other_set_fires_on_path"] else "  [only this set]"
            lines.append(f"  {b['id']} {b['rule']}: {b['reason']} ({len(b['path'])} steps){mark}")
    lines.append(f"States in which the agent has no step: {sum(n['model_states'] for n in walk['no_step'])}")
    for n in walk["no_step"]:
        lines.append(f"  [{n['chart_state']}] after {n['said'] or 'no message kind'}: {n['model_states']}")
    return "\n".join(lines) + "\n"


def _write_json(path, data):
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    old = check.load_model(OLD_SPEC)
    rows_mod = load_module(HERE / "rows.py")
    kinds = list(rows_mod.MESSAGE_KINDS)
    opened = check.load_model(OPEN_MODEL)
    blind = load_module(HERE / "blind_rules.py")

    pairs, read_fields = listed_pairs(old, rows_mod.ROWS, kinds)
    parent, edges = check.explore(old)
    n_states = len(visitor_turns(old, parent, edges))
    walked_not, n_tried = not_walked(old, kinds, opened.KIND_OF_STEP)
    walk = open_walk(opened, opened.RULES, blind.RULES)

    _write_json(HERE / "pairs.json", {"fields_read": read_fields, "model_states": n_states, "kinds": kinds,
                                      "pairs": pairs})
    # One pair to a line: 1,000-odd pairs of full states would run to tens of thousands of lines indented.
    lines = ",\n".join("  " + json.dumps(p, ensure_ascii=False) for p in walked_not)
    (HERE / "not_walked.json").write_text(
        f'{{"pairs_tried": {n_tried}, "not_walked": {len(walked_not)}, "pairs": [\n{lines}\n]}}\n', encoding="utf-8")
    _write_json(HERE / "open_walk.json", walk)
    text = summary(pairs, read_fields, n_states, kinds, walked_not, n_tried, walk)
    (HERE / "check_output.txt").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
