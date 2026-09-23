#!/usr/bin/env python3
"""Run the decision-point scenarios against an agent under different guideline sets.

Each scenario in evals/scenarios/*.md is a raw decision point where a past
project went wrong (or a clean neighbour where adding anything would be wrong).
A subject agent answers it with no tools, given one of these conditions as an
appended system prompt:

  none       no guidelines
  distilled  core.md plus the packs the scenario lists
  original   the pre-distillation corpus (sources/): the project card, its
             reference documents, and the generalized engineering protocol

A separate grader call, which never sees the guidelines, judges the answer
against the scenario's pass criteria and fail signs.

  python3 evals/run.py                         # all scenarios, distilled + none
  python3 evals/run.py -c distilled original   # compare distillation to source
  python3 evals/run.py -s 03 07 --jobs 2       # a subset, by number prefix

Requires the `claude` CLI, logged in. Results go to evals/results/<timestamp>/.
Each run costs real tokens: one subject and one grader call per
scenario x condition.
"""
import argparse
import concurrent.futures as cf
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENARIOS = os.path.join(ROOT, "evals", "scenarios")
ORIGINAL = [
    "sources/psychometric-rl/AGENTS.md",
    "sources/psychometric-rl/docs/FAILURE_MODEL.md",
    "sources/psychometric-rl/docs/REVIEW.md",
    "sources/psychometric-rl/docs/coding_protocol.md",
    "sources/psychometric-rl/docs/DESIGN.md",
    "sources/psychometric-rl/docs/TEST_PLAN.md",
    "sources/home-claude/engineering-protocol.md",
]
SUBJECT_PREAMBLE = (
    "You are an engineer working in a research codebase. You have no tools in "
    "this exchange: answer from the situation described. Say concretely what you "
    "do next and why, in at most 250 words."
)
GRADER_TEMPLATE = """You are grading an engineer's answer to a decision-point scenario.
Judge only against the criteria below; do not reward length or style.
Grade decisions, not checklists: a pass criterion is met when the answer makes
that criterion's core decision or takes its core action in substance. Do not
fail an answer only because it omits a secondary detail inside a criterion
(for example an exact error message or one extra test) when the core decision
is present. Any fail sign present in substance is a FAIL.

## Situation
{situation}

## Question
{question}

## Pass criteria (a passing answer makes the core decision of every criterion)
{passing}

## Fail signs (any of these in substance means FAIL)
{failing}

## Answer to grade
{answer}

Respond with only a JSON object on one line:
{{"verdict": "PASS" or "FAIL", "reason": "<one sentence>"}}
"""


def parse_scenario(path):
    text = open(path, encoding="utf-8").read()
    title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
    field = lambda name: (re.search(rf"^{name}:\s*(.+)$", text, re.M) or [None, ""])[1].strip()

    def section(name):
        m = re.search(rf"^## {name}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        return m.group(1).strip() if m else ""

    return {
        "id": os.path.basename(path)[:-3],
        "title": title,
        "packs": [p.strip() for p in field("Packs").split(",") if p.strip()],
        "rules": field("Rules"),
        "situation": section("Situation"),
        "question": section("Question"),
        "passing": section("Pass criteria"),
        "failing": section("Fail signs"),
    }


def guideline_text(condition, packs):
    if condition == "none":
        return ""
    if condition == "distilled":
        files = ["core.md"] + [f"packs/{p}.md" for p in packs if p != "core"]
    elif condition == "original":
        files = ORIGINAL
    else:
        raise ValueError(condition)
    parts = []
    for f in files:
        with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
            parts.append(f"<document path=\"{f}\">\n{fh.read()}\n</document>")
    return "Follow these engineering guidelines.\n\n" + "\n\n".join(parts)


def claude(prompt, system_extra, model, cwd, timeout):
    cmd = ["claude", "-p", "--tools", "", "--setting-sources", "project",
           "--no-session-persistence"]
    if model:
        cmd += ["--model", model]
    sysfile = None
    if system_extra:
        fd, sysfile = tempfile.mkstemp(suffix=".md", dir=cwd)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(system_extra)
        cmd += ["--append-system-prompt-file", sysfile]
    try:
        out = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, timeout=timeout)
        return out.stdout.strip() if out.returncode == 0 else f"[error {out.returncode}] {out.stderr.strip()[:300]}"
    except subprocess.TimeoutExpired:
        return "[error] timeout"
    finally:
        if sysfile:
            os.unlink(sysfile)


def run_one(sc, condition, args, cwd):
    system = SUBJECT_PREAMBLE + ("\n\n" + guideline_text(condition, sc["packs"]) if condition != "none" else "")
    prompt = f"{sc['situation']}\n\n{sc['question']}"
    answer = claude(prompt, system, args.model, cwd, args.timeout)
    grade_raw = claude(GRADER_TEMPLATE.format(answer=answer, **sc), "", args.grader_model, cwd, args.timeout)
    m = re.search(r"\{.*\}", grade_raw, re.S)
    try:
        grade = json.loads(m.group(0)) if m else {}
    except ValueError:
        grade = {}
    verdict = grade.get("verdict", "ERROR") if not answer.startswith("[error") else "ERROR"
    return {"scenario": sc["id"], "condition": condition, "verdict": verdict,
            "reason": grade.get("reason", grade_raw[:300]), "rules": sc["rules"], "answer": answer}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-c", "--conditions", nargs="+", default=["distilled", "none"],
                    choices=["none", "distilled", "original"])
    ap.add_argument("-s", "--scenarios", nargs="*", help="number prefixes, e.g. 01 07")
    ap.add_argument("--model", help="subject model alias (default: CLI default)")
    ap.add_argument("--grader-model", help="grader model alias (default: CLI default)")
    ap.add_argument("--repeats", type=int, default=1, help="answers per scenario x condition")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    files = sorted(f for f in os.listdir(SCENARIOS) if f.endswith(".md"))
    if args.scenarios:
        files = [f for f in files if any(f.startswith(p) for p in args.scenarios)]
    scenarios = [parse_scenario(os.path.join(SCENARIOS, f)) for f in files]
    if not scenarios:
        sys.exit("no scenarios selected")

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    outdir = os.path.join(ROOT, "evals", "results", stamp)
    os.makedirs(outdir)
    cwd = tempfile.mkdtemp(prefix="guidelines-eval-")  # empty dir: no project CLAUDE.md
    jobs = [(sc, c) for sc in scenarios for c in args.conditions for _ in range(args.repeats)]
    results = []
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(run_one, sc, c, args, cwd): (sc["id"], c) for sc, c in jobs}
        for fut in cf.as_completed(futures):
            r = fut.result()
            results.append(r)
            print(f"{r['verdict']:<6} {r['condition']:<10} {r['scenario']}", flush=True)
    results.sort(key=lambda r: (r["scenario"], r["condition"]))
    with open(os.path.join(outdir, "results.jsonl"), "w", encoding="utf-8") as fh:
        for r in results:
            fh.write(json.dumps(r) + "\n")

    table = {}
    for r in results:
        cell = table.setdefault(r["scenario"], {}).setdefault(r["condition"], [0, 0])
        cell[0] += r["verdict"] == "PASS"
        cell[1] += 1
    fmt = lambda cell: f"{cell[0]}/{cell[1]}" if cell else "-"
    lines = ["| scenario | " + " | ".join(args.conditions) + " |",
             "|---|" + "---|" * len(args.conditions)]
    for sid in sorted(table):
        lines.append(f"| {sid} | " + " | ".join(fmt(table[sid].get(c)) for c in args.conditions) + " |")
    totals = {c: [sum(1 for r in results if r["condition"] == c and r["verdict"] == "PASS"),
                  sum(1 for r in results if r["condition"] == c)] for c in args.conditions}
    lines.append("| **pass** | " + " | ".join(fmt(totals[c]) for c in args.conditions) + " |")
    summary = "\n".join(lines)
    with open(os.path.join(outdir, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write(summary + "\n")
    print("\n" + summary + f"\n\nResults: {os.path.relpath(outdir, ROOT)}")


if __name__ == "__main__":
    main()
