#!/usr/bin/env python3
"""Measure structural decay signals in Python code and show how a change moves them.

Per-change review is blind to accumulation: each added guard, optional, or
private reach-through looks reasonable on its own. This tool makes the total
and the per-change delta visible. It counts, per file (via the AST):

  none_compares   `x is None` / `x is not None` comparisons
  optionals       annotations that admit None (`Optional[T]`, `T | None`)
  private_reach   attribute access to another object's `_private` member
                  (not `self._x`, `cls._x`, `super()._x`, or in test files)
  duck_typing     `hasattr(...)` and three-argument `getattr(...)`
  broad_excepts   bare `except:` / `except Exception` / `except BaseException`
  asserts         `assert` statements outside test files
  host_syncs      `.item()`, `.tolist()`, `.cpu()` calls outside test files
  collectives     calls named like torch.distributed collectives

Densities are reported per 1,000 code lines. No density is "acceptable"; the
numbers show direction, and a change that only adds is worth a second look.

Usage:
  structure_metrics.py report [PATH ...]      totals and the densest files
  structure_metrics.py diff [--base REV] [--strict] [PATH ...]
                                              per-file deltas vs REV (default HEAD)
  structure_metrics.py hook                   Claude Code PostToolUse hook: reads
                                              the event JSON on stdin and reports
                                              increases in the edited file

Standard library only (Python 3.8+). Run inside a git repository for
`report` without paths and for `diff`/`hook`.
"""
import argparse
import ast
import io
import json
import os
import subprocess
import sys
import tokenize

METRICS = ("none_compares", "optionals", "private_reach", "duck_typing",
           "broad_excepts", "asserts", "host_syncs", "collectives")
# Metrics whose increase is flagged by `diff --strict` and the hook.
DECAY = ("none_compares", "optionals", "private_reach", "duck_typing",
         "broad_excepts", "asserts", "host_syncs")
COLLECTIVE_NAMES = {
    "all_reduce", "all_gather", "all_gather_object", "all_gather_into_tensor",
    "broadcast", "broadcast_object_list", "reduce", "reduce_scatter",
    "reduce_scatter_tensor", "barrier", "gather", "gather_object", "scatter",
    "all_to_all", "all_to_all_single",
}
LABELS = {
    "none_compares": "None-comparisons",
    "optionals": "optional annotations",
    "private_reach": "private reach-throughs",
    "duck_typing": "hasattr/getattr-default probes",
    "broad_excepts": "broad excepts",
    "asserts": "asserts in non-test code",
    "host_syncs": "host syncs (.item/.tolist/.cpu)",
    "collectives": "collective calls",
}


def is_test_path(path):
    parts = path.replace("\\", "/").split("/")
    name = parts[-1]
    return ("tests" in parts or "test" in parts or name.startswith("test_")
            or name.endswith("_test.py") or name == "conftest.py")


def code_lines(source):
    """Count lines holding code tokens (comments, blanks and docstrings excluded)."""
    lines = set()
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return sum(1 for l in source.splitlines() if l.strip() and not l.strip().startswith("#"))
    prev_significant = None
    for tok in tokens:
        if tok.type in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE,
                        tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
            continue
        # A string that starts a logical line on its own is a docstring or bare literal.
        if tok.type == tokenize.STRING and prev_significant in (None, tokenize.NEWLINE,
                                                               tokenize.INDENT, tokenize.DEDENT):
            prev_significant = tok.type
            continue
        lines.update(range(tok.start[0], tok.end[0] + 1))
        prev_significant = tok.type
    return len(lines)


def _admits_none(node):
    if node is None:
        return False
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        try:
            node = ast.parse(node.value, mode="eval").body
        except SyntaxError:
            return "Optional[" in node.value or "None" in node.value
    if isinstance(node, ast.Subscript):
        base = node.value
        name = base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", None)
        if name == "Optional":
            return True
        if name == "Union":
            elts = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
            return any(isinstance(e, ast.Constant) and e.value is None for e in elts)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        return any(isinstance(s, ast.Constant) and s.value is None for s in (node.left, node.right)) \
            or _admits_none(node.left) or _admits_none(node.right)
    return False


class Counter(ast.NodeVisitor):
    def __init__(self, test_file):
        self.test_file = test_file
        self.counts = dict.fromkeys(METRICS, 0)

    def visit_Compare(self, node):
        operands = [node.left] + node.comparators
        for op, left, right in zip(node.ops, operands, operands[1:]):
            if isinstance(op, (ast.Is, ast.IsNot)) and any(
                    isinstance(x, ast.Constant) and x.value is None for x in (left, right)):
                self.counts["none_compares"] += 1
        self.generic_visit(node)

    def _annotation(self, ann):
        if _admits_none(ann):
            self.counts["optionals"] += 1

    def visit_arg(self, node):
        self._annotation(node.annotation)
        self.generic_visit(node)

    def visit_AnnAssign(self, node):
        self._annotation(node.annotation)
        self.generic_visit(node)

    def _function(self, node):
        self._annotation(node.returns)
        self.generic_visit(node)

    visit_FunctionDef = _function
    visit_AsyncFunctionDef = _function

    def visit_Attribute(self, node):
        attr = node.attr
        if attr.startswith("_") and not (attr.startswith("__") and attr.endswith("__")):
            owner = node.value
            own = isinstance(owner, ast.Name) and owner.id in ("self", "cls")
            parent = (isinstance(owner, ast.Call) and isinstance(owner.func, ast.Name)
                      and owner.func.id == "super")
            if not (own or parent or self.test_file):
                self.counts["private_reach"] += 1
        self.generic_visit(node)

    def visit_Call(self, node):
        func = node.func
        name = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else None
        if name == "hasattr" or (name == "getattr" and len(node.args) >= 3):
            self.counts["duck_typing"] += 1
        if isinstance(func, ast.Attribute):
            if func.attr in ("item", "tolist", "cpu") and not node.args and not self.test_file:
                self.counts["host_syncs"] += 1
            if func.attr in COLLECTIVE_NAMES:
                self.counts["collectives"] += 1
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        t = node.type
        if t is None or (isinstance(t, ast.Name) and t.id in ("Exception", "BaseException")):
            self.counts["broad_excepts"] += 1
        self.generic_visit(node)

    def visit_Assert(self, node):
        if not self.test_file:
            self.counts["asserts"] += 1
        self.generic_visit(node)


def measure(source, path):
    """Return metric counts plus `code_lines`; None if the source does not parse."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    counter = Counter(is_test_path(path))
    counter.visit(tree)
    result = dict(counter.counts)
    result["code_lines"] = code_lines(source)
    return result


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def repo_root(start="."):
    out = git("rev-parse", "--show-toplevel", cwd=start)
    return out.stdout.strip() if out.returncode == 0 else None


def tracked_python(root):
    out = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "*.py", cwd=root)
    return [p for p in out.stdout.split("\0") if p]


def per_kloc(count, lines):
    return 1000.0 * count / lines if lines else 0.0


def cmd_report(args):
    if args.paths:
        files = []
        for p in args.paths:
            if os.path.isdir(p):
                for d, _, names in os.walk(p):
                    files += [os.path.join(d, n) for n in names if n.endswith(".py")]
            else:
                files.append(p)
        base = "."
    else:
        base = repo_root()
        if not base:
            sys.exit("report: not in a git repository; pass paths explicitly")
        files = tracked_python(base)
    rows, totals, skipped = [], dict.fromkeys(METRICS + ("code_lines",), 0), []
    for f in files:
        full = os.path.join(base, f) if not os.path.isabs(f) else f
        try:
            with open(full, encoding="utf-8") as fh:
                m = measure(fh.read(), f)
        except (OSError, UnicodeDecodeError):
            m = None
        if m is None:
            skipped.append(f)
            continue
        rows.append((f, m))
        for k in totals:
            totals[k] += m[k]
    lines = totals["code_lines"]
    print(f"{len(rows)} Python files, {lines} code lines" + (f" ({len(skipped)} unparsed)" if skipped else ""))
    print(f"{'metric':<34}{'count':>8}{'per 1k code lines':>20}")
    for k in METRICS:
        print(f"{LABELS[k]:<34}{totals[k]:>8}{per_kloc(totals[k], lines):>20.1f}")
    guards = lambda m: m["none_compares"] + m["optionals"]
    dense = sorted((r for r in rows if r[1]["code_lines"] >= 50),
                   key=lambda r: per_kloc(guards(r[1]), r[1]["code_lines"]), reverse=True)[:args.top]
    if dense:
        print(f"\nDensest files (None-comparisons + optionals per 1k code lines, >=50 lines):")
        for f, m in dense:
            print(f"  {per_kloc(guards(m), m['code_lines']):7.1f}  {m['code_lines']:>6} lines  {f}")
    return 0


def file_at(rev, path, root):
    out = git("show", f"{rev}:{path}", cwd=root)
    return out.stdout if out.returncode == 0 else None


def changed_python(base, root):
    out = git("diff", "--name-only", base, "--", "*.py", cwd=root)
    names = set(p for p in out.stdout.splitlines() if p)
    untracked = git("ls-files", "--others", "--exclude-standard", "--", "*.py", cwd=root)
    names.update(p for p in untracked.stdout.splitlines() if p)
    return sorted(names)


def delta(path, base, root):
    """Return (before, after) metric dicts for one repo-relative path; None if unparsable."""
    old_src = file_at(base, path, root) or ""
    full = os.path.join(root, path)
    new_src = ""
    if os.path.exists(full):
        with open(full, encoding="utf-8", errors="replace") as fh:
            new_src = fh.read()
    before, after = measure(old_src, path), measure(new_src, path)
    if before is None or after is None:
        return None
    return before, after


def describe(changes):
    return ", ".join(f"{'+' if d > 0 else ''}{d} {LABELS[k]}" for k, d in changes)


def cmd_diff(args):
    root = repo_root()
    if not root:
        sys.exit("diff: not in a git repository")
    paths = args.paths or changed_python(args.base, root)
    increased, net = False, dict.fromkeys(METRICS, 0)
    for p in paths:
        rel = os.path.relpath(os.path.abspath(p), root) if args.paths else p
        d = delta(rel, args.base, root)
        if d is None:
            print(f"  {rel}: does not parse; skipped")
            continue
        before, after = d
        changes = [(k, after[k] - before[k]) for k in METRICS if after[k] != before[k]]
        for k, v in changes:
            net[k] += v
        if changes:
            print(f"  {rel}: {describe(changes)}")
            increased |= any(v > 0 for k, v in changes if k in DECAY)
    summary = [(k, v) for k, v in net.items() if v]
    print(f"net vs {args.base}: {describe(summary) if summary else 'no change in counted signals'}")
    return 1 if (args.strict and increased) else 0


def cmd_hook(_args):
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    path = (event.get("tool_input") or {}).get("file_path") or ""
    if not path.endswith(".py") or not os.path.exists(path):
        return 0
    root = repo_root(os.path.dirname(os.path.abspath(path)))
    if not root:
        return 0
    rel = os.path.relpath(os.path.abspath(path), root)
    d = delta(rel, "HEAD", root)
    if d is None:
        return 0
    before, after = d
    ups = [(k, after[k] - before[k]) for k in DECAY if after[k] > before[k]]
    if not ups:
        return 0
    print(
        f"structure_metrics: {rel} now has {describe(ups)} compared with HEAD.\n"
        "Each added optional or None-comparison needs a real producer that emits None and a "
        "consumer that acts on it; each check needs a traced reason; private reach-throughs "
        "suggest a missing owner (core rules 4-6, general pack G4/G9/G10). Restructure, or "
        "state the producer/consumer justification in your handoff. This is feedback, not a block.",
        file=sys.stderr)
    return 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report")
    r.add_argument("paths", nargs="*")
    r.add_argument("--top", type=int, default=10)
    r.set_defaults(fn=cmd_report)
    d = sub.add_parser("diff")
    d.add_argument("paths", nargs="*")
    d.add_argument("--base", default="HEAD")
    d.add_argument("--strict", action="store_true", help="exit 1 if any decay signal increased")
    d.set_defaults(fn=cmd_diff)
    h = sub.add_parser("hook")
    h.set_defaults(fn=cmd_hook)
    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
