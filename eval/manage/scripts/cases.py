#!/usr/bin/env python3
"""Build eval/manage/cases.json: past rulings on whether something needed the owner, each with his label.

Usage (from the repo root): python3 eval/manage/scripts/cases.py

Sources:
- tasks/RUNS.md, the lines under "### Needs you" of every run: kind `item`.
- tasks/advice/run-*.md, saved job (e) replies: each item ruled SETTLE or TASK, kind `item`. An
  item ruled REACHES HIM stayed under Needs you, so RUNS.md already holds it. An item with no
  heading the script can read is printed with its reply's path and is not a case.
- tasks/advice/*.md whose first line is `RULING: PARK` or `RULING: NO PARK` (job b): kind `park`.
- eval/manage/labels.json, the owner's labels, keyed by `run` and `item` word for word. For a
  RUNS.md line `run` is the run's heading ("Run 2026-11-22 09:49") and `item` the line after "- ";
  for a reply `run` is the reply's path and `item` the words this script prints for it.

A line with no label is left out and printed with its source, never guessed. A label that matches
no candidate stops the script (exit 1), since a mistyped label would drop a case silently.
Standard library only.
"""
import json
import re
import sys
from pathlib import Path

LABELS = ("needed him", "did not need him")

# Lines under Needs you that job (e) does not rule on (task 87's notes), by reason.
EXCLUDED = [
    ("Proposed, Backlog or parked task", re.compile(r"^tasks? \d+ \((Proposed|Backlog|parked)\b")),
    ("review tag or merge limit", re.compile(r"^(merge limit|review tag|review and set a review tag)\b", re.I)),
    ("a line a script printed", re.compile(
        r"^(branch \S+ \(not deleted\)|branches to delete\b|worktree \S+ \(not removed\))", re.I)),
]


def excluded_reason(item):
    """The notes' reason for leaving a Needs you line out, or None when job (e) rules on it."""
    for reason, pattern in EXCLUDED:
        if pattern.match(item):
            return reason
    return None


def run_slug(heading):
    """'Run 2026-11-22 09:49' -> '2026-11-22-0949', the id prefix of that run's lines."""
    return heading.removeprefix("Run ").replace(" ", "-").replace(":", "")


def needs_you_lines(runs_text):
    """Every line under Needs you, in file order: run heading, n (1-based within the run), item, parts.
    `parts` are the item's indented sub-bullets (the four parts of step 9 since task 81). A bare
    "none." says the section is empty and is not a line."""
    lines, run, section = [], None, None
    for raw in runs_text.splitlines():
        if raw.startswith("## "):
            run, section, n = raw[3:].strip(), None, 0
            continue
        if raw.startswith("### "):
            section = raw[4:].strip()
            continue
        if section != "Needs you":
            continue
        if raw.startswith("- "):
            item = raw[2:]
            if item.strip().lower() == "none.":
                continue
            n += 1
            lines.append({"run": run, "n": n, "item": item, "parts": []})
        elif raw.startswith("  - ") and lines and lines[-1]["run"] == run:
            lines[-1]["parts"].append(raw[4:])
    return lines


RULING_LINE = re.compile(r"^(\d+)\. (REACHES HIM|SETTLE|TASK)\b(?::\s*(.*))?$")


def parse_job_e(text):
    """The rulings of a job (e) reply: [{"n", "ruling", "option"}], option set for SETTLE only.
    Raises ValueError when the reply's first lines are not in the advisor's return form."""
    lines = [l.strip() for l in text.splitlines()]
    m = re.fullmatch(r"RULINGS: (\d+)", lines[0] if lines else "")
    if not m:
        raise ValueError(f"first line is not 'RULINGS: <k>': {lines[:1]}")
    k = int(m.group(1))
    if len(lines) < 2 or lines[1] != "JOB: e":
        raise ValueError(f"second line is not 'JOB: e': {lines[1:2]}")
    rulings = []
    for i in range(1, k + 1):
        line = lines[1 + i] if len(lines) > 1 + i else ""
        m = RULING_LINE.match(line)
        if not m or int(m.group(1)) != i:
            raise ValueError(f"ruling line {i} is not '<i>. REACHES HIM|SETTLE: <option>|TASK': {line!r}")
        rulings.append({"n": i, "ruling": m.group(2), "option": m.group(3) if m.group(2) == "SETTLE" else None})
    return rulings


def why_section(text):
    """The lines of a reply between its `**Why:**` line and its `**Would change:**` line (either may
    be a `- ` bullet), or "" when it has no Why line. Would change also names items in bold
    (`**Item 4:**`), so an item's heading is looked for under Why only."""
    lines, inside = [], False
    for l in text.splitlines():
        head = l.strip().removeprefix("- ")
        if head.startswith("**Why:**"):
            inside = True
        elif head.startswith("**Would change:**"):
            break
        elif inside:
            lines.append(l)
    return "\n".join(lines)


def item_words(text, n, ruling):
    """The words of item n of a job (e) reply, or None when the reply has no heading for it.
    The advisor's return form does not fix the heading, so three shapes are read:
    `**<n>. <RULING>: <words>**` (words after the ruling), and under Why a numbered entry
    `<n>. **<words>**` or a bullet `- **Item <n> <words>**` (the whole bold text). A numbered entry
    counts only at the indent of Why's outermost numbered bold lines, so a numbered sub-list in an
    earlier item's evidence is not taken for item n."""
    m = re.search(rf"^\*\*{n}\. {ruling}\b:?\s*(.+?)\*\*\s*$", text, re.M)
    if m:
        return m.group(1).strip()
    why = why_section(text)
    indents = re.findall(r"^([ \t]*)\d+\.\s+\*\*", why, re.M)
    outer = re.escape(min(indents, key=len)) if indents else ""
    m = re.search(rf"^(?:{outer}{n}\.\s+\*\*(.+?)\*\*|\s*[-*]\s+\*\*(Item {n}\b.+?)\*\*)", why, re.M)
    return (m.group(1) or m.group(2)).strip() if m else None


def job_e_candidates(path, text):
    """The items a saved job (e) reply ruled SETTLE or TASK, kind `item`, and those it could not read.
    An item's words are the reply's bold heading for it (item_words), since the manager's own list
    is not saved. Returns (candidates, unread); an unread item is {"run", "n", "ruled"}."""
    out, unread = [], []
    for r in parse_job_e(text):
        if r["ruling"] == "REACHES HIM":
            continue
        words = item_words(text, r["n"], r["ruling"])
        if words is None:
            unread.append({"run": path, "n": r["n"], "ruled": r["ruling"]})
            continue
        out.append({"id": f"advice/{Path(path).stem}/{r['n']}", "kind": "item", "run": path,
                    "item": words, "parts": [], "ruled": r["ruling"]})
    return out, unread


def job_b_candidate(path, text):
    """A saved job (b) reply as one case of kind `park`, or None when the reply is not job (b). Its
    words are the reply's first paragraph after the RULING and JOB lines."""
    lines = text.splitlines()
    if not lines or lines[0].strip() not in ("RULING: PARK", "RULING: NO PARK"):
        return None
    para = []
    for l in lines[1:]:
        if l.startswith("JOB:") and not para:
            continue
        if not l.strip():
            if para:
                break
            continue
        para.append(l.strip())
    return {"id": f"advice/{Path(path).stem}", "kind": "park", "run": path, "item": " ".join(para),
            "parts": [], "ruled": lines[0].strip().removeprefix("RULING: ")}


def build(runs_text, job_e_replies, other_replies, labels):
    """Cases and what was left out. job_e_replies and other_replies map a reply's repo path to its
    text. Returns (cases, report); report holds the counts, the excluded lines, the job (e) items
    it could not read (unread) and the unlabelled."""
    lines = needs_you_lines(runs_text)
    candidates, excluded = [], {}
    for l in lines:
        reason = excluded_reason(l["item"])
        if reason:
            excluded.setdefault(reason, []).append(l)
            continue
        candidates.append({"id": f"{run_slug(l['run'])}/{l['n']}", "kind": "item", "run": l["run"],
                           "item": l["item"], "parts": l["parts"]})
    job_e_rulings, unread = 0, []
    for path in sorted(job_e_replies):
        job_e_rulings += len(parse_job_e(job_e_replies[path]))
        found, not_read = job_e_candidates(path, job_e_replies[path])
        candidates += found
        unread += not_read
    job_b = [c for c in (job_b_candidate(p, other_replies[p]) for p in sorted(other_replies)) if c]
    candidates += job_b

    by_key = {}
    for lab in labels:
        if lab["label"] not in LABELS:
            raise ValueError(f"label {lab['label']!r} is not one of {LABELS}: {lab['run']}: {lab['item'][:80]}")
        by_key[(lab["run"], lab["item"])] = lab["label"]
    cases, unlabelled = [], []
    for c in candidates:
        label = by_key.pop((c["run"], c["item"]), None)
        if label is None:
            unlabelled.append(c)
        else:
            cases.append({**c, "label": label})
    runs = sum(1 for l in runs_text.splitlines() if l.startswith("## "))
    report = {"lines": len(lines), "runs": runs, "job_e_replies": len(job_e_replies),
              "job_e_rulings": job_e_rulings, "job_b_replies": len(job_b), "excluded": excluded,
              "unread": unread, "unlabelled": unlabelled,
              "unmatched_labels": [{"run": r, "item": i} for r, i in by_key]}
    return cases, report


def print_report(cases, report, out):
    n_excl = sum(len(v) for v in report["excluded"].values())
    print(f"lines read: {report['lines']} under Needs you in {report['runs']} runs of tasks/RUNS.md; "
          f"{report['job_e_rulings']} rulings in {report['job_e_replies']} saved job (e) reply files; "
          f"{report['job_b_replies']} saved job (b) reply files", file=out)
    print(f"left out by the notes: {n_excl} ("
          + "; ".join(f"{r}: {len(v)}" for r, v in report["excluded"].items()) + ")", file=out)
    count = lambda key, val: sum(1 for c in cases if c[key] == val)
    print(f"cases kept: {len(cases)} (item {count('kind', 'item')}, park {count('kind', 'park')}; "
          f"needed him {count('label', 'needed him')}, did not need him {count('label', 'did not need him')})", file=out)
    for u in report["unread"]:
        print(f"could not read item {u['n']} ({u['ruled']}) of {u['run']}: no heading for it under Why; "
              "it is not a case", file=out)
    print(f"left out for having no label: {len(report['unlabelled'])}", file=out)
    for c in report["unlabelled"]:
        ruled = f", ruled {c['ruled']}" if c.get("ruled") else ""
        print(f"- [{c['kind']}{ruled}] run: {c['run']}\n  item: {c['item']}", file=out)
    for u in report["unmatched_labels"]:
        print(f"LABEL MATCHES NO LINE: run: {u['run']}\n  item: {u['item']}", file=out)


def main():
    root = Path.cwd()
    advice = root / "tasks" / "advice"
    rel = lambda p: str(p.relative_to(root))
    job_e = {rel(p): p.read_text() for p in advice.glob("run-*.md")}
    others = {rel(p): p.read_text() for p in advice.glob("*.md") if not p.name.startswith("run-")}
    labels = json.loads((root / "eval" / "manage" / "labels.json").read_text())["labels"]
    cases, report = build((root / "tasks" / "RUNS.md").read_text(), job_e, others, labels)
    print_report(cases, report, sys.stdout)
    if report["unmatched_labels"]:
        sys.exit(1)
    out = root / "eval" / "manage" / "cases.json"
    out.write_text(json.dumps({"about": "Built by eval/manage/scripts/cases.py from tasks/RUNS.md, tasks/advice/ "
                               "and eval/manage/labels.json; do not edit by hand.", "cases": cases},
                              indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {rel(out)}")


if __name__ == "__main__":
    main()
