#!/usr/bin/env python3
"""Run decision-point scenarios (evals/scenarios/*.md) under different guideline sets.

Conditions: none, distilled, distilled+process, original.
Default runner uses `claude`; pass `--runner-cmd` (and optional `--grader-cmd`)
for any CLI/model (prompt on stdin, or `{system_file}`/`{prompt_file}` paths).
"""
import argparse
import concurrent.futures as cf
from contextlib import contextmanager
from dataclasses import dataclass
import datetime
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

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


class InvokeError(RuntimeError):
    """Expected subprocess, timeout, cancellation, or empty-output boundary failure."""


@dataclass(frozen=True)
class Scenario:
    id: str
    packs: tuple[str, ...]
    rules: str
    situation: str
    question: str
    passing: str
    failing: str


@dataclass(frozen=True)
class ClaudeRunner:
    model: str = ""

    @property
    def label(self) -> str:
        return f"claude ({self.model or 'default'})"

    def prepare(self, prompt: str, system: str, call_dir: str) -> tuple[list[str], bool, str]:
        argv = ["claude", "-p", "--tools", "", "--setting-sources", "project", "--no-session-persistence"]
        if self.model:
            argv += ["--model", self.model]
        if system:
            sys_path = os.path.join(call_dir, "system.md")
            with open(sys_path, "w", encoding="utf-8") as fh:
                fh.write(system)
            argv += ["--append-system-prompt-file", sys_path]
        return argv, False, prompt


@dataclass(frozen=True)
class ShellRunner:
    template: str
    require_system: bool = True

    def __post_init__(self) -> None:
        has_sys, has_prm = "{system_file}" in self.template, "{prompt_file}" in self.template
        if self.require_system and has_sys != has_prm:
            raise ValueError("command template must include both {system_file} and {prompt_file}, or neither (stdin mode)")
        if not self.require_system and has_sys and not has_prm:
            raise ValueError("command template with {system_file} must also include {prompt_file}")

    @property
    def label(self) -> str:
        return self.template

    def prepare(self, prompt: str, system: str, call_dir: str) -> tuple[str, bool, str | None]:
        if "{prompt_file}" not in self.template:
            stdin_text = f"{system}\n\n---\n\n{prompt}" if system else prompt
            return self.template, True, stdin_text

        cmd = self.template
        if "{system_file}" in cmd:
            sys_path = os.path.join(call_dir, "system.md")
            with open(sys_path, "w", encoding="utf-8") as fh:
                fh.write(system)
            cmd = cmd.replace("{system_file}", shlex.quote(sys_path))
        prm_path = os.path.join(call_dir, "prompt.md")
        with open(prm_path, "w", encoding="utf-8") as fh:
            fh.write(prompt)
        cmd = cmd.replace("{prompt_file}", shlex.quote(prm_path))
        return cmd, True, None


Runner = ClaudeRunner | ShellRunner


@dataclass(frozen=True)
class RunPlan:
    subject: Runner
    grader: Runner
    timeout: float
    guidelines: dict[tuple[str, tuple[str, ...]], str]


@dataclass
class Tally:
    passed: int = 0
    total: int = 0
    errors: int = 0

    def add(self, verdict: str) -> None:
        self.total += 1
        if verdict == "PASS":
            self.passed += 1
        elif verdict == "ERROR":
            self.errors += 1

    def format(self) -> str:
        return f"{self.passed}/{self.total} ({self.errors} err)" if self.errors else f"{self.passed}/{self.total}"


def _signal_group(pid: int, sig: int) -> bool:
    try:
        os.killpg(pid, sig)
        return True
    except OSError:
        return False


def _wait_all(procs: list[subprocess.Popen], timeout: float) -> None:
    deadline = time.monotonic() + timeout
    for proc in procs:
        if proc.poll() is None:
            try:
                proc.wait(timeout=max(0.0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                pass


def _terminate_groups(procs: list[subprocess.Popen]) -> None:
    if not procs:
        return
    if os.name == "posix":
        for proc in procs:
            _signal_group(proc.pid, signal.SIGTERM)
        _wait_all(procs, 1.0)
        for proc in procs:
            if proc.poll() is None or _signal_group(proc.pid, 0):
                _signal_group(proc.pid, signal.SIGKILL)
    else:
        for proc in procs:
            if proc.poll() is None:
                try:
                    proc.terminate()
                except OSError:
                    pass
        _wait_all(procs, 1.0)
        for proc in procs:
            if proc.poll() is None:
                try:
                    proc.kill()
                except OSError:
                    pass
    _wait_all(procs, 1.0)


class ProcessTracker:
    """Single owner of live child subprocesses and coordinated cancellation."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._procs: set[subprocess.Popen] = set()
        self._canceled = False

    @contextmanager
    def spawn(self, cmd: list[str] | str, *, shell: bool, has_stdin: bool, cwd: str):
        with self._lock:
            if self._canceled:
                raise InvokeError("canceled")
            proc = subprocess.Popen(
                cmd,
                shell=shell,
                stdin=subprocess.PIPE if has_stdin else subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=cwd,
                start_new_session=(os.name == "posix"),
            )
            self._procs.add(proc)
        with proc:
            try:
                yield proc
            except BaseException:
                _terminate_groups([proc])
                raise
            finally:
                with self._lock:
                    self._procs.discard(proc)

    def cancel_all(self) -> None:
        with self._lock:
            self._canceled = True
            running = list(self._procs)
        _terminate_groups(running)


def parse_scenario(path: str) -> Scenario:
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if not re.search(r"^# .+$", text, re.M):
        raise ValueError(f"{path}: missing title")

    def field(name: str) -> str:
        m = re.search(rf"^{name}:\s*(.+)$", text, re.M)
        return m.group(1).strip() if m else ""

    def section(name: str) -> str:
        m = re.search(rf"^## {name}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        if not m or not m.group(1).strip():
            raise ValueError(f"{path}: missing section '## {name}'")
        return m.group(1).strip()

    packs = tuple(p.strip() for p in field("Packs").split(",") if p.strip())
    if not packs:
        raise ValueError(f"{path}: missing Packs header")
    return Scenario(
        id=os.path.basename(path)[:-3],
        packs=packs,
        rules=field("Rules"),
        situation=section("Situation"),
        question=section("Question"),
        passing=section("Pass criteria"),
        failing=section("Fail signs"),
    )


def guideline_text(condition: str, packs: tuple[str, ...]) -> str:
    if condition == "none":
        return ""
    if condition in ("distilled", "distilled+process"):
        pack_list = list(packs)
        if condition == "distilled+process" and "general" not in pack_list:
            pack_list.append("general")
        files = ["core.md"] + [f"packs/{p}.md" for p in pack_list if p != "core"]
        if condition == "distilled+process":
            files.append("process/principles.md")
    elif condition == "original":
        files = list(ORIGINAL)
    else:
        raise ValueError(f"unknown condition: {condition}")
    docs = []
    for rel in files:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
            docs.append(f'<document path="{rel}">\n{fh.read()}\n</document>')
    return "Follow these engineering guidelines.\n\n" + "\n\n".join(docs)


def _write_atomic(path: str, text: str) -> None:
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=os.path.dirname(os.path.abspath(path)))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def invoke(
    runner: Runner,
    prompt: str,
    system: str,
    cwd: str,
    timeout: float,
    tracker: ProcessTracker,
) -> str:
    with tempfile.TemporaryDirectory(dir=cwd) as call_dir:
        cmd, use_shell, stdin_text = runner.prepare(prompt, system, call_dir)
        try:
            with tracker.spawn(cmd, shell=use_shell, has_stdin=(stdin_text is not None), cwd=cwd) as proc:
                stdout, stderr = proc.communicate(input=stdin_text, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            raise InvokeError(f"timed out after {timeout}s") from exc
        except OSError as exc:
            raise InvokeError(str(exc)) from exc

    if proc.returncode != 0:
        detail = (stderr.strip() or stdout.strip())[:300]
        raise InvokeError(f"exit {proc.returncode}: {detail}")
    output = stdout.strip()
    if not output:
        raise InvokeError("empty output")
    return output


def parse_grade(raw: str) -> tuple[str, str]:
    dec = json.JSONDecoder()
    match = None
    pos = 0
    while True:
        idx = raw.find("{", pos)
        if idx == -1:
            break
        try:
            obj, end = dec.raw_decode(raw, idx)
        except ValueError:
            pos = idx + 1
            continue
        pos = end
        if isinstance(obj, dict) and obj.get("verdict") in ("PASS", "FAIL"):
            match = (obj["verdict"], str(obj.get("reason", "")))
    return match if match else ("ERROR", f"invalid grader output: {raw[:300]}")


def _git_revision() -> str:
    try:
        rev = subprocess.check_output(
            ["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
            text=True, stderr=subprocess.DEVNULL, timeout=5,
        ).strip()
        dirty = bool(subprocess.check_output(
            ["git", "-C", ROOT, "status", "--porcelain"],
            text=True, stderr=subprocess.DEVNULL, timeout=5,
        ).strip())
        return f"{rev}-dirty" if dirty else rev
    except (subprocess.SubprocessError, OSError):
        return "unknown"


@contextmanager
def _sigterm_as_exit():
    if os.name != "posix" or threading.current_thread() is not threading.main_thread():
        yield
        return

    def _on_sigterm(_signum, _frame):
        raise SystemExit(143)

    prev = signal.signal(signal.SIGTERM, _on_sigterm)
    try:
        yield
    finally:
        if prev is not None:
            signal.signal(signal.SIGTERM, prev)


def _build_runners(args: argparse.Namespace) -> tuple[Runner, Runner]:
    if args.runner_cmd and args.model:
        raise ValueError("--model applies only to the default claude runner")
    if args.grader_cmd and args.grader_model:
        raise ValueError("--grader-model applies only to the default claude grader")

    subject: Runner = ShellRunner(args.runner_cmd, require_system=True) if args.runner_cmd else ClaudeRunner(args.model)
    if args.grader_cmd:
        grader: Runner = ShellRunner(args.grader_cmd, require_system=False)
    elif args.grader_model:
        grader = ClaudeRunner(args.grader_model)
    elif args.runner_cmd:
        grader = ShellRunner(args.runner_cmd, require_system=False)
    else:
        grader = ClaudeRunner()
    return subject, grader


def run_one(sc: Scenario, condition: str, repeat: int, plan: RunPlan, cwd: str, tracker: ProcessTracker) -> dict:
    extra = plan.guidelines[(condition, sc.packs)]
    system = f"{PREAMBLE}\n\n{extra}" if extra else PREAMBLE
    try:
        answer = invoke(plan.subject, f"{sc.situation}\n\n{sc.question}", system, cwd, plan.timeout, tracker)
    except InvokeError as exc:
        return {"scenario": sc.id, "condition": condition, "repeat": repeat, "verdict": "ERROR",
                "reason": f"subject: {exc}", "rules": sc.rules, "answer": ""}

    grader_prompt = GRADER_PROMPT.format(
        situation=sc.situation, question=sc.question, passing=sc.passing, failing=sc.failing, answer=answer,
    )
    try:
        g_out = invoke(plan.grader, grader_prompt, "", cwd, plan.timeout, tracker)
        verdict, reason = parse_grade(g_out)
    except InvokeError as exc:
        verdict, reason = "ERROR", f"grader: {exc}"
    return {"scenario": sc.id, "condition": condition, "repeat": repeat, "verdict": verdict,
            "reason": reason, "rules": sc.rules, "answer": answer}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-c", "--conditions", nargs="+", default=["distilled", "none"], choices=CONDITIONS)
    ap.add_argument("-s", "--scenarios", nargs="+", help="number prefixes, e.g. 01 07")
    ap.add_argument("--runner-cmd", default="", help="custom subject command (stdin, or {system_file}/{prompt_file})")
    ap.add_argument("--grader-cmd", default="", help="custom grader command (stdin, {prompt_file}, or both placeholders)")
    ap.add_argument("--model", default="", help="subject model alias (default claude runner only)")
    ap.add_argument("--grader-model", default="", help="grader model alias (default claude grader only)")
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--output-dir", default="")
    args = ap.parse_args(argv)

    conditions = list(dict.fromkeys(args.conditions))
    try:
        subject, grader = _build_runners(args)
    except ValueError as exc:
        ap.error(str(exc))
    if min(args.repeats, args.jobs, args.timeout) < 1:
        ap.error("--repeats, --jobs, and --timeout must be >= 1")
    if any(isinstance(r, ClaudeRunner) for r in (subject, grader)) and shutil.which("claude") is None:
        ap.error("default 'claude' CLI not found on PATH; pass --runner-cmd (and --grader-cmd if grading without claude)")

    all_files = sorted(f for f in os.listdir(SCENARIOS) if f.endswith(".md"))
    if not all_files:
        sys.exit(f"no scenario files found in {SCENARIOS}")
    if args.scenarios is not None:
        if any(not p for p in args.scenarios):
            ap.error("scenario prefix cannot be empty")
        unmatched = [p for p in args.scenarios if not any(f.startswith(p) for f in all_files)]
        if unmatched:
            ap.error(f"unmatched scenario prefix(es): {', '.join(unmatched)}")
        files = [f for f in all_files if any(f.startswith(p) for p in args.scenarios)]
    else:
        files = all_files
    scenarios = [parse_scenario(os.path.join(SCENARIOS, f)) for f in files]

    guidelines = {(c, sc.packs): guideline_text(c, sc.packs) for sc in scenarios for c in conditions}
    plan = RunPlan(subject=subject, grader=grader, timeout=args.timeout, guidelines=guidelines)

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    stamp = f"{now_utc.strftime('%Y%m%dT%H%M%SZ')}-{os.getpid()}"
    outdir = args.output_dir or os.path.join(ROOT, "evals", "results", stamp)
    os.makedirs(outdir, exist_ok=True)
    summary_path = os.path.join(outdir, "summary.md")
    try:
        os.unlink(summary_path)
    except FileNotFoundError:
        pass
    _write_atomic(
        os.path.join(outdir, "run_config.json"),
        json.dumps({
            "timestamp": now_utc.isoformat(), "git_rev": _git_revision(), "conditions": conditions,
            "scenarios": [s.id for s in scenarios], "subject": subject.label, "grader": grader.label,
            "repeats": args.repeats, "jobs": args.jobs, "timeout": args.timeout,
        }, indent=2) + "\n",
    )

    results = []
    res_path = os.path.join(outdir, "results.jsonl")
    jobs = [(sc, c, rep) for sc in scenarios for c in conditions for rep in range(1, args.repeats + 1)]
    tracker = ProcessTracker()

    with _sigterm_as_exit(), tempfile.TemporaryDirectory(prefix="guidelines-eval-") as cwd, open(res_path, "w", encoding="utf-8") as fh:
        pool = cf.ThreadPoolExecutor(max_workers=args.jobs)
        try:
            futures = [pool.submit(run_one, sc, c, rep, plan, cwd, tracker) for sc, c, rep in jobs]
            for fut in cf.as_completed(futures):
                r = fut.result()
                results.append(r)
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                print(f"{r['verdict']:<6} {r['condition']:<18} {r['scenario']}", flush=True)
        except BaseException as exc:
            tracker.cancel_all()
            if isinstance(exc, KeyboardInterrupt):
                print("\nInterrupted; stopped active runs.", file=sys.stderr)
                return 130
            if isinstance(exc, SystemExit) and exc.code == 143:
                print("\nTerminated; stopped active runs.", file=sys.stderr)
                return 143
            raise
        finally:
            pool.shutdown(wait=True, cancel_futures=True)

    results.sort(key=lambda r: (r["scenario"], r["condition"], r["repeat"]))
    _write_atomic(res_path, "".join(json.dumps(r) + "\n" for r in results))

    table: dict[str, dict[str, Tally]] = {}
    totals = {c: Tally() for c in conditions}
    for r in results:
        table.setdefault(r["scenario"], {}).setdefault(r["condition"], Tally()).add(r["verdict"])
        totals[r["condition"]].add(r["verdict"])

    lines = [f"Subject: `{subject.label}` | Grader: `{grader.label}` | Repeats: {args.repeats}", "",
             "| scenario | " + " | ".join(conditions) + " |",
             "|---|" + "---|" * len(conditions)]
    for sid in sorted(table):
        lines.append(f"| {sid} | " + " | ".join(table[sid][c].format() for c in conditions) + " |")
    lines.append("| **pass** | " + " | ".join(totals[c].format() for c in conditions) + " |")
    summary = "\n".join(lines) + "\n"
    _write_atomic(summary_path, summary)
    print("\n" + summary + f"\nResults: {outdir}")
    return 1 if any(r["verdict"] == "ERROR" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
