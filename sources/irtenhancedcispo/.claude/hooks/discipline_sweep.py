#!/usr/bin/env python3
"""PostToolUse discipline sweep — after every Edit/Write/MultiEdit the harness scans the changed project .py
for the MECHANICALLY-CHECKABLE anti-patterns documented in (a) docs/coding_protocol/coding_protocol.md (the
"Anti-patterns — hard no" list, the 15-row generated-code checklist, the Code-discipline section) and (b)
docs/redesign/CURRENT_ISSUES.md (the catalogued old-code patterns A1–E4 the redesign must not repeat). A hit
is surfaced to Claude (exit 2) and fixed before the next step, so the protocol's mechanical rules are enforced
by the harness, not recalled. Structural rules run on the AST (a match is a real construct, never a substring
in a string or comment); comment rules run on real comment tokens.

CHECKED HERE (one file's syntax decides each):
  protocol hard-nos / checklist / code-discipline —
    isinstance/hasattr/getattr dispatch; inline imports; broad/bare except; assert guards (allowed in tests);
    class-identity branches (type(x)==/is); quoted forward-ref annotations; complexity threshold (nesting
    depth > 2 or > 7 conditionals per function); import-direction (the library never imports scripts/); and in
    comments — review-history/finding labels, TODO/FIXME/XXX/HACK markers, lint/type suppressions, and
    external-library file.py:line citations (they rot); plus syntax breakage.
  redesign structural invariants (CURRENT_ISSUES) —
    framework imports leaking into the framework-free core (only adapters/); A4 reach-through (another object's
    private); B1/B2 raw torch.distributed outside the sole collective surface (distributed.py); E4 a forbidden
    TRL override (only _get_train_sampler and _generate_and_score_completions are allowed; never the loss).

NOT CHECKED HERE — these need whole-tree, semantic, cadence, or caller-trace context one file's syntax cannot
supply, so a grep would be noise or wrong; they belong to the dated audits and the handoff self-review:
  A1/A2/A3/A5 stateful subsystems · diffuse ownership / one-writer · scratch-state temporal coupling ·
    sentinel routes / stateful side channels · redistributing abstractions  →  `architecture-audit`.
  B1/B4 rank-0-broadcast & scale · B3 hot-path host-syncs (.item()) · rank-local gating of a collective ·
    reduce-sums-not-means · C1/C2 presence-inference (`"k" in state`) / decode-before-mutate / atomic
    checkpoint · D1/D2/D4/D5 positional row-identity, fail-loud, dtype boundaries, magic numbers · cast-before-
    arithmetic · ambiguous truthiness on typed values · flag-arguments / correlated-optionals · D3 duplicated
    metric formulas  →  `discipline-review`.
  E1 paper-drift  →  the exact-equation unit tests (Gate 1) + method-fidelity review;  E2/E3 accretion &
    config god-object  →  `debt-audit`.  Plus the whole judgment half (earns-its-place, deletion test,
    simplest-principled-form, full-scope reasoning) — the handoff self-review. (Placeholder `...` bodies are
    intentional at the skeleton stage, so they are not flagged.)
  The proven-broken truthiness class (root-cause audit §5: `if <Optional/str/list/tensor>:` → `is None` /
    `len()==0`) needs per-operand TYPE-tracing, so it is a `discipline-review` remedy-sweep, not a per-file
    grep; unused imports / dead code are a standard linter's job (ruff F401 / vulture), not this hook.
  COMPLETENESS FRAME: full anti-pattern coverage is the 14-axis charter in
    docs/code_review_2026_06_16_root_cause_structural_audit.md §9; most axes (DDP liveness, checkpoint
    atomicity, numerical envelope, determinism, perf/sync, config-matrix, lineage, scientific validity, test
    fitness) are runtime or whole-tree by the audit's own conclusion (the "static-analysis ceiling"). This hook
    is the per-file STATIC slice; the runtime regime and the audit instruments above close the rest.

Input: the PostToolUse hook JSON on stdin (tool_input.file_path, cwd — both guaranteed by the hook contract,
read directly so they fail loud if it ever changes). Output: the findings on stderr, exit 2.
"""
import ast
import json
import re
import sys
import tokenize
from pathlib import Path
from typing import NamedTuple

FRAMEWORK = ("trl", "transformers")
DISPATCH = ("isinstance", "hasattr", "getattr")
BROAD_EXC = ("Exception", "BaseException")
FORBIDDEN_OVERRIDES = ("_compute_loss", "_save_checkpoint", "_get_per_token_logps_and_entropies", "get_train_dataloader")
SELF_NAMES = ("self", "cls")
NESTING = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith)
MAX_DEPTH = 2       # coding_protocol.md complexity threshold: refactor before adding a branch past depth 2
MAX_CONDITIONALS = 7
LABEL_RE = re.compile(r"\([PCF]\d|[—-]\s?[PCF]\d\b|\bF[45]-|REVIEW_PASS|\bpass-\d")  # review-history / finding labels
MARKER_RE = re.compile(r"\b(?:TODO|FIXME|XXX|HACK)\b")
SUPPRESS_RE = re.compile(r"type:\s*ignore|noqa")
PYLINE_RE = re.compile(r"[\w/]+\.py:\d+")  # external-library line-number citation (rots across versions)


class Finding(NamedTuple):
    line: int
    message: str


def _complexity(func: ast.AST) -> tuple[int, int]:
    """Max control-flow nesting depth and conditional count within `func`'s own body — nested functions and
    classes own their own complexity, so the walk stops at them."""
    max_depth = 0
    n_conditional = 0

    def walk(node: ast.AST, depth: int) -> None:
        nonlocal max_depth, n_conditional
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            child_depth = depth + 1 if isinstance(child, NESTING) else depth
            max_depth = max(max_depth, child_depth)
            if isinstance(child, ast.If):
                n_conditional += 1
            walk(child, child_depth)

    walk(func, 0)
    return max_depth, n_conditional


class DisciplineVisitor(ast.NodeVisitor):
    """One AST pass; all path-sensitivity is derived once from the file path. Function nesting is tracked so an
    import inside a body is caught."""

    def __init__(self, path: Path) -> None:
        parts = path.parts
        self.is_library = "irt_grpo" in parts
        self.in_core = self.is_library and "adapters" not in parts       # no framework import here
        self.is_dist_surface = path.name == "distributed.py"             # the only place raw torch.distributed may appear
        self.is_test = "tests" in parts or path.name.startswith("test_")  # asserts are legitimate in tests
        self.found: list[Finding] = []
        self._in_function = 0

    def _add(self, node: ast.AST, message: str) -> None:
        self.found.append(Finding(node.lineno, message))

    def visit_Import(self, node: ast.Import) -> None:
        self._imports(node, [alias.name for alias in node.names])

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        self._imports(node, [node.module or ""])

    def _imports(self, node: ast.AST, modules: list[str]) -> None:
        if self._in_function:
            self._add(node, "inline import — imports belong at module top, not inside a function or class body")
        if self.in_core and any(m.split(".")[0] in FRAMEWORK for m in modules):
            self._add(node, "framework import in the framework-free core — only adapters/ may import trl/transformers")
        if self.is_library and any(m == "scripts" or m.startswith("scripts.") for m in modules):
            self._add(node, "the library imports scripts/ — import direction must hold; scripts depend on the library, never the reverse")
        if not self.is_dist_surface and any(m == "torch.distributed" or m.startswith("torch.distributed.") for m in modules):
            self._add(node, "raw torch.distributed outside distributed.py — route every collective through the "
                            "sole distributed surface (CURRENT_ISSUES B1/B2)")

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        if node.name in FORBIDDEN_OVERRIDES:
            self._add(node, f"overriding `{node.name}` reintroduces a forbidden TRL override — the adapter has "
                            "exactly two (_get_train_sampler, _generate_and_score_completions) and never the loss (E4)")
        a = node.args
        for arg in a.posonlyargs + a.args + a.kwonlyargs:
            self._quoted(arg.annotation, arg)
        self._quoted(node.returns, node)
        depth, conditionals = _complexity(node)
        if depth > MAX_DEPTH:
            self._add(node, f"nesting depth {depth} (> {MAX_DEPTH}) in `{node.name}` — refactor before adding a "
                            "branch (plan / strategy / typed-state object), coding_protocol complexity threshold")
        if conditionals > MAX_CONDITIONALS:
            self._add(node, f"{conditionals} conditionals (> {MAX_CONDITIONALS}) in `{node.name}` — refactor "
                            "before adding a branch, coding_protocol complexity threshold")
        self._in_function += 1
        self.generic_visit(node)
        self._in_function -= 1

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        self._quoted(node.annotation, node)
        self.generic_visit(node)

    def _quoted(self, annotation: ast.AST | None, node: ast.AST) -> None:
        if isinstance(annotation, ast.Constant) and isinstance(annotation.value, str):
            self._add(node, "quoted forward-ref annotation — `from __future__ import annotations` makes every "
                            "annotation lazy, so the quotes are never needed")

    def visit_Attribute(self, node: ast.Attribute) -> None:
        # A4: reaching into another object's private. `self`/`cls` access their own; `super()._x` is the
        # sanctioned override-and-extend call (distinct from the old `ClassName._x(self,…)` MRO-bypass); dunders
        # are not reach-through.
        value = node.value
        own = isinstance(value, ast.Name) and value.id in SELF_NAMES
        sup = isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == "super"
        if node.attr.startswith("_") and not node.attr.startswith("__") and not own and not sup:
            self._add(node, f"reach-through — accessing another object's private `{node.attr}`; call an "
                            "intent-level method instead (CURRENT_ISSUES A4)")
        self.generic_visit(node)

    def visit_Assert(self, node: ast.Assert) -> None:
        if not self.is_test:
            self._add(node, "assert for a runtime invariant — use explicit if/raise (assert is stripped under python -O)")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name) and node.func.id in DISPATCH:
            self._add(node, f"{node.func.id}() — type/attribute dispatch; restructure so the type carries the "
                            "behaviour (legitimate only at a real library/data boundary — confirm)")
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        if (isinstance(node.left, ast.Call) and isinstance(node.left.func, ast.Name)
                and node.left.func.id == "type" and isinstance(node.ops[0], (ast.Eq, ast.Is))):
            self._add(node, "class-identity branch (`type(x) == / is ...`) — branch on an explicit capability, not the class")
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None or (isinstance(node.type, ast.Name) and node.type.id in BROAD_EXC):
            self._add(node, "broad/bare except — never swallow; catch the specific error or let it raise "
                            "(reporting-only diagnostics and cooperative-DDP boundaries are the only exceptions — confirm)")
        self.generic_visit(node)


def comment_findings(path: Path) -> list[Finding]:
    found: list[Finding] = []
    with tokenize.open(str(path)) as handle:
        for tok in tokenize.generate_tokens(handle.readline):
            if tok.type != tokenize.COMMENT:
                continue
            if LABEL_RE.search(tok.string):
                found.append(Finding(tok.start[0], "review-history / finding label in a comment — cite the "
                                                    "invariant, not the review pass that produced it"))
            if MARKER_RE.search(tok.string):
                found.append(Finding(tok.start[0], "leftover TODO/FIXME/XXX/HACK marker — resolve it or file it, "
                                                   "do not leave it in the code"))
            if SUPPRESS_RE.search(tok.string):
                found.append(Finding(tok.start[0], "lint/type suppression — fix the underlying issue, do not "
                                                   "silence the checker"))
            if PYLINE_RE.search(tok.string):
                found.append(Finding(tok.start[0], "external-library line number in a comment — line numbers rot "
                                                   "across versions; state the behaviour and name the library"))
    return found


def scan(path: Path) -> list[Finding]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError as exc:  # narrow + reporting-only: a broken edit is itself the finding
        return [Finding(exc.lineno or 1, f"the edit left invalid Python: {exc.msg}")]
    visitor = DisciplineVisitor(path)
    visitor.visit(tree)
    return sorted(visitor.found + comment_findings(path))


def main() -> None:
    event = json.load(sys.stdin)
    path = Path(event["tool_input"]["file_path"])
    cwd = Path(event["cwd"])
    # the research codebase only: skip non-.py, /tmp spikes, and harness tooling under .claude/ (a linter must
    # not scan the files that define its own patterns — its AST checks legitimately use the constructs it polices).
    if path.suffix != ".py" or ".claude" in path.parts or not path.is_relative_to(cwd):
        return
    found = scan(path)
    if found:
        report = "\n".join(f"  {path}:{f.line}  {f.message}" for f in found)
        sys.stderr.write("DISCIPLINE SWEEP — fix before continuing (coding_protocol.md / CURRENT_ISSUES anti-patterns):\n"
                         + report + "\n")
        sys.exit(2)


main()
