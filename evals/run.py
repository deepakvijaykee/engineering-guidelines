#!/usr/bin/env python3
"""Run decision-point scenarios (evals/scenarios/*.md) under different guideline sets.

Conditions: none, distilled, distilled+process, original.
Default runner uses `claude`; pass `--runner-cmd` (and optional `--grader-cmd`)
for any CLI/model (prompt on stdin, or `{system_file}`/`{prompt_file}` paths).
"""
import argparse
import concurrent.futures as cf
import datetime
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENARIOS = os.path.join(ROOT, "evals", "scenarios")
CONDITIONS = ("none", "distilled", "distilled+process", "original")
ORIGINAL = (
    "sources/psychometric-rl/AGENTS.md",
    "sources/psychometric-rl/docs/FAILURE_MODEL.md",
    "sources/psychometric-rl/docs/REVIEW.md",
    "sources/psychometric-rl/docs/coding_protocol.md",
    "sources/psychometric-rl/docs/DESIGN.md",
    "sources/psychometric-rl/docs/TEST_PLAN.md",
    "sources/home-claude/engineering-protocol.md",
)
PREAMBLE = (
    "You are an engineer working on a codebase. You have no tools in this "
    "exchange: answer from the situation described. Say concretely what you "
    "do next and why, in at most 250 words."
)
GRADER_PROMPT = """Grade this engineer's answer against the criteria below.
Grade core decisions, not wording or secondary details. Any fail sign in substance is FAIL.

## Situation
{situation}

## Question
{question}

## Pass criteria (must meet every core decision)
{passing}

## Fail signs (any in substance means FAIL)
{failing}

## Answer
{answer}

Respond with only one JSON line: {{"verdict": "PASS" or "FAIL", "reason": "<one sentence>"}}"""


def parse_scenario(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    title = re.search(r"^# (.+)$", text, re.M)
    if not title:
        raise ValueError(f"{path}: missing title")
    def field(name):
        m = re.search(rf"^{name}:\s*(.+)$", text, re.M)
        return m.group(1).strip() if m else ""

    def section(name):
        m = re.search(rf"^## {name}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        if not m or not m.group(1).strip():
            raise ValueError(f"{path}: missing section '## {name}'")
        return m.group(1).strip()

    packs = tuple(p.strip() for p in field("Packs").split(",") if p.strip())
    if not packs:
        raise ValueError(f"{path}: missing Packs header")
    return {
        "id": os.path.basename(path)[:-3], "title": title.group(1).strip(),
        "packs": packs, "rules": field("Rules"), "situation": section("Situation"),
        "question": section("Question"), "passing": section("Pass criteria"), "failing": section("Fail signs"),
    }


def guideline_text(condition, packs):
    if condition == "none":
        return ""
    if condition in ("distilled", "distilled+process"):
        files = ["core.md"] + [f"packs/{p}.md" for p in packs if p != "core"]
        if condition == "distilled+process":
            files.append("process/principles.md")
    elif condition == "original":
        files = list(ORIGINAL)
    else:
        raise ValueError(f"unknown condition: {condition}")
    docs = []
    for f in files:
        with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
            docs.append(f'<document path="{f}">\n{fh.read()}\n</document>')
    return "Follow these engineering guidelines.\n\n" + "\n\n".join(docs)


def _write_atomic(path, text):
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=os.path.dirname(os.path.abspath(path)))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _tmp_write(text, cwd):
    fd, path = tempfile.mkstemp(suffix=".md", dir=cwd)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def _validate_cmd_template(cmd_tmpl, flag):
    has_sys, has_prm = "{system_file}" in cmd_tmpl, "{prompt_file}" in cmd_tmpl
    if has_sys != has_prm:
        raise ValueError(f"{flag} must include both {{system_file}} and {{prompt_file}}, or neither (stdin mode)")


def invoke(prompt, system, cmd_tmpl, model, cwd, timeout):
    tmp_paths = []
    try:
        if cmd_tmpl:
            has_sys, has_prm = "{system_file}" in cmd_tmpl, "{prompt_file}" in cmd_tmpl
            if has_sys != has_prm:
                return False, "command template must include both {system_file} and {prompt_file}, or neither"
            if has_sys and has_prm:
                sf, pf = _tmp_write(system, cwd), _tmp_write(prompt, cwd)
                tmp_paths = [sf, pf]
                cmd = cmd_tmpl.replace("{system_file}", shlex.quote(sf)).replace("{prompt_file}", shlex.quote(pf))
                out = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd, timeout=timeout)
            else:
                text = f"{system}\n\n---\n\n{prompt}" if system else prompt
                out = subprocess.run(cmd_tmpl, shell=True, input=text, capture_output=True, text=True, cwd=cwd, timeout=timeout)
        else:
            cmd = ["claude", "-p", "--tools", "", "--setting-sources", "project", "--no-session-persistence"]
            if model:
                cmd += ["--model", model]
            if system:
                sf = _tmp_write(system, cwd)
                tmp_paths = [sf]
                cmd += ["--append-system-prompt-file", sf]
            out = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, timeout=timeout)
        return (True, out.stdout.strip()) if out.returncode == 0 else (False, f"exit {out.returncode}: {out.stderr.strip()[:300]}")
    except (subprocess.TimeoutExpired, OSError) as exc:
        return False, str(exc)
    finally:
        for p in tmp_paths:
            if os.path.exists(p):
                os.unlink(p)


def parse_grade(raw):
    dec = json.JSONDecoder()
    match = None
    for m in re.finditer(r"\{", raw):
        try:
            obj, _ = dec.raw_decode(raw, m.start())
        except ValueError:
            continue
        if isinstance(obj, dict) and obj.get("verdict") in ("PASS", "FAIL"):
            match = (obj["verdict"], str(obj.get("reason", "")))
    return match if match else ("ERROR", f"invalid grader output: {raw[:300]}")


def _effective_grader_cmd(args):
    if args.grader_cmd:
        return args.grader_cmd
    return "" if args.grader_model else args.runner_cmd


def run_one(sc, condition, repeat, args, cwd):
    extra = guideline_text(condition, sc["packs"])
    system = f"{PREAMBLE}\n\n{extra}" if extra else PREAMBLE
    ok, answer = invoke(f"{sc['situation']}\n\n{sc['question']}", system, args.runner_cmd, args.model, cwd, args.timeout)
    if not ok:
        return {"scenario": sc["id"], "condition": condition, "repeat": repeat, "verdict": "ERROR",
                "reason": f"subject: {answer}", "rules": sc["rules"], "answer": ""}
    g_cmd = _effective_grader_cmd(args)
    g_ok, g_out = invoke(GRADER_PROMPT.format(answer=answer, **sc), "", g_cmd, args.grader_model, cwd, args.timeout)
    verdict, reason = parse_grade(g_out) if g_ok else ("ERROR", f"grader: {g_out}")
    return {"scenario": sc["id"], "condition": condition, "repeat": repeat, "verdict": verdict,
            "reason": reason, "rules": sc["rules"], "answer": answer}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-c", "--conditions", nargs="+", default=["distilled", "none"], choices=CONDITIONS)
    ap.add_argument("-s", "--scenarios", nargs="*", help="number prefixes, e.g. 01 07")
    ap.add_argument("--runner-cmd", default="", help="custom subject command (stdin, or {system_file}/{prompt_file})")
    ap.add_argument("--grader-cmd", default="", help="custom grader command (defaults to --runner-cmd or claude)")
    ap.add_argument("--model", default="", help="subject model alias (default claude runner only)")
    ap.add_argument("--grader-model", default="", help="grader model alias (default claude grader only)")
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--output-dir", default="")
    args = ap.parse_args(argv)
    args.conditions = list(dict.fromkeys(args.conditions))
    if args.runner_cmd and args.model:
        ap.error("--model applies only to the default claude runner")
    if args.grader_cmd and args.grader_model:
        ap.error("--grader-model applies only to the default claude grader")
    for flag, tmpl in (("--runner-cmd", args.runner_cmd), ("--grader-cmd", args.grader_cmd)):
        if tmpl:
            try:
                _validate_cmd_template(tmpl, flag)
            except ValueError as exc:
                ap.error(str(exc))
    if min(args.repeats, args.jobs, args.timeout) < 1:
        ap.error("--repeats, --jobs, and --timeout must be >= 1")
    grader_cmd = _effective_grader_cmd(args)
    if (not args.runner_cmd or not grader_cmd) and shutil.which("claude") is None:
        ap.error("default 'claude' CLI not found on PATH; pass --runner-cmd (and --grader-cmd if grading without claude)")

    all_files = sorted(f for f in os.listdir(SCENARIOS) if f.endswith(".md"))
    if args.scenarios:
        unmatched = [p for p in args.scenarios if not any(f.startswith(p) for f in all_files)]
        if unmatched:
            ap.error(f"unmatched scenario prefix(es): {', '.join(unmatched)}")
        files = [f for f in all_files if any(f.startswith(p) for p in args.scenarios)]
    else:
        files = all_files
    scenarios = [parse_scenario(os.path.join(SCENARIOS, f)) for f in files]
    if not scenarios:
        sys.exit("no scenarios selected")

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    outdir = args.output_dir or os.path.join(ROOT, "evals", "results", stamp)
    os.makedirs(outdir, exist_ok=True)
    subj = args.runner_cmd or f"claude ({args.model or 'default'})"
    grad = grader_cmd or f"claude ({args.grader_model or 'default'})"
    _write_atomic(
        os.path.join(outdir, "run_config.json"),
        json.dumps({"timestamp": stamp, "conditions": args.conditions, "scenarios": [s["id"] for s in scenarios],
                    "subject": subj, "grader": grad, "repeats": args.repeats}, indent=2) + "\n",
    )

    results = []
    res_path = os.path.join(outdir, "results.jsonl")
    jobs = [(sc, c, rep) for sc in scenarios for c in args.conditions for rep in range(1, args.repeats + 1)]
    with tempfile.TemporaryDirectory(prefix="guidelines-eval-") as cwd, open(res_path, "w", encoding="utf-8") as fh:
        with cf.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            for fut in cf.as_completed([pool.submit(run_one, sc, c, rep, args, cwd) for sc, c, rep in jobs]):
                r = fut.result()
                results.append(r)
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                print(f"{r['verdict']:<6} {r['condition']:<18} {r['scenario']}", flush=True)

    results.sort(key=lambda r: (r["scenario"], r["condition"], r["repeat"]))
    _write_atomic(res_path, "".join(json.dumps(r) + "\n" for r in results))

    table = {}
    for r in results:
        cell = table.setdefault(r["scenario"], {}).setdefault(r["condition"], [0, 0, 0])
        if r["verdict"] == "PASS":
            cell[0] += 1
        elif r["verdict"] == "ERROR":
            cell[2] += 1
        cell[1] += 1

    def fmt(cell):
        if not cell:
            return "-"
        passed, total, errs = cell
        return f"{passed}/{total} ({errs} err)" if errs else f"{passed}/{total}"

    lines = [f"Subject: `{subj}` | Grader: `{grad}` | Repeats: {args.repeats}", "",
             "| scenario | " + " | ".join(args.conditions) + " |",
             "|---|" + "---|" * len(args.conditions)]
    for sid in sorted(table):
        lines.append(f"| {sid} | " + " | ".join(fmt(table[sid].get(c)) for c in args.conditions) + " |")
    totals = {c: [sum(1 for r in results if r["condition"] == c and r["verdict"] == "PASS"),
                  sum(1 for r in results if r["condition"] == c),
                  sum(1 for r in results if r["condition"] == c and r["verdict"] == "ERROR")]
              for c in args.conditions}
    lines.append("| **pass** | " + " | ".join(fmt(totals[c]) for c in args.conditions) + " |")
    summary = "\n".join(lines) + "\n"
    _write_atomic(os.path.join(outdir, "summary.md"), summary)
    print("\n" + summary + f"\nResults: {outdir}")
    return 1 if any(r["verdict"] == "ERROR" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
