"""Consistency, install.sh, and evals/run.py checks for engineering-guidelines."""
import glob
import importlib.util
import io
import json
import os
import re
import shlex
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(ROOT, "install.sh")
RUNNER = os.path.join(ROOT, "evals", "run.py")


def _load_runner():
    spec = importlib.util.spec_from_file_location("eval_run", RUNNER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _extract_ids(rel, pattern):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return re.findall(pattern, fh.read(), re.M)


class RepoConsistencyTests(unittest.TestCase):
    def test_rule_ids_and_core_rules_match_docs(self):
        core_nums = _extract_ids("core.md", r"^(\d+)\.\s+\*\*")
        self.assertEqual(core_nums, [str(i) for i in range(1, 11)])

        expected = {
            "packs/general.md": (r"^- \*\*(G\d+)\b", {f"G{i}" for i in range(1, 32)}),
            "packs/llm-training.md": (r"^- \*\*(L\d+)\b", {f"L{i}" for i in range(1, 28)}),
            "packs/rl-training.md": (r"^- \*\*(R\d+)\b", {f"R{i}" for i in range(1, 23)}),
            "packs/research-evidence.md": (r"^- \*\*(E\d+)\b", {f"E{i}" for i in range(1, 20)}),
        }
        for rel, (pat, want) in expected.items():
            found = _extract_ids(rel, pat)
            self.assertEqual(len(found), len(set(found)), rel)
            self.assertEqual(set(found), want, rel)

    def test_scenarios_and_ledger_integrity(self):
        all_ids = {f"core-{n}" for n in _extract_ids("core.md", r"^(\d+)\.\s+\*\*")}
        for rel, pat in (
            ("packs/general.md", r"^- \*\*(G\d+)\b"),
            ("packs/llm-training.md", r"^- \*\*(L\d+)\b"),
            ("packs/rl-training.md", r"^- \*\*(R\d+)\b"),
            ("packs/research-evidence.md", r"^- \*\*(E\d+)\b"),
        ):
            all_ids |= set(_extract_ids(rel, pat))

        er = _load_runner()
        self.assertEqual(er.guideline_text("none", ("core", "general")), "")
        self.assertTrue(er.guideline_text("original", ("core", "general")))

        pack_for = {"G": "general", "L": "llm-training", "R": "rl-training", "E": "research-evidence"}
        scenarios = sorted(glob.glob(os.path.join(ROOT, "evals", "scenarios", "*.md")))
        self.assertEqual(len(scenarios), 37)
        for path in scenarios:
            sc = er.parse_scenario(path)
            for cond in ("distilled", "distilled+process"):
                gt = er.guideline_text(cond, sc.packs)
                self.assertIn('<document path="core.md">', gt)
                if cond == "distilled+process":
                    self.assertIn('<document path="packs/general.md">', gt)
                    self.assertIn('<document path="process/principles.md">', gt)
            rules = [r.strip() for r in sc.rules.split(",") if r.strip()]
            self.assertTrue(rules, f"{path}: empty Rules header")
            for rule in rules:
                self.assertIn(rule, all_ids, path)
                if rule[0] in pack_for:
                    self.assertIn(pack_for[rule[0]], sc.packs, f"{path}: {rule}")

        with open(os.path.join(ROOT, "ledger", "lessons.md"), encoding="utf-8") as fh:
            ledger_text = fh.read()
        for m in re.finditer(r"`([^`]+)`", ledger_text):
            ref = m.group(1)
            if "/" in ref and not ref.startswith((".", "http")) and not ref.endswith("/") and " " not in ref:
                self.assertTrue(os.path.exists(os.path.join(ROOT, ref.split(":")[0])), ref)
        for line in ledger_text.splitlines():
            if not re.match(r"^\|\s*\d+\s*\|", line):
                continue
            cols = [c.strip() for c in line.strip("|").split("|")]
            for tok in re.findall(r"\b(?:core-\d+|[GLRE]\d+)\b", cols[3]):
                self.assertIn(tok, all_ids, f"ledger unknown rule {tok}: {line}")

    def test_harness_neutrality_and_us_spelling(self):
        active = (
            ["README.md", "AGENTS.md", "CLAUDE.md", "core.md", "install.sh", "evals/run.py", "ledger/lessons.md"]
            + [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, "packs", "*.md")))]
            + [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, "process", "*.md")))]
            + [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, "process", "roles", "*.md")))]
            + [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, "procedures", "agents", "*.md")))]
            + [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, "procedures", "skills", "*", "SKILL.md")))]
            + [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, "templates", "*")))]
            + [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, "evals", "scenarios", "*.md")))]
        )
        forbidden = [
            (r"structure_metrics", 0), (r"brainstorming-research-ideas", 0), (r"\bAgent tool\b", 0),
            (r"\bSkill tool\b", 0), (r"\bTaskStop\b", 0), (r'isolation:\s*"worktree"', 0),
            (r"\bWebSearch\b", 0), (r"\bArtifact tool\b", 0), (r"\bscratchpad directory\b", 0),
            (r"\bhelper AI\b", 0), (r"\.cursor/rules", 0),
            (r"\b(behaviour|judgement|summarises|summarising|normalise|normalisation|centred|re-centred|non-centred|neighbour|neighbours|relabelled|labelled|recognise|artefact|minimise|hypothesise|parallelise|visualisation|crystallise|maximise|optimise|cancelling|cancelled|equalled|programme|programmes)\b", re.I),
        ]
        for rel in active:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                text = fh.read()
            for pat, flags in forbidden:
                self.assertIsNone(re.search(pat, text, flags), f"{rel} matched {pat}")
            if rel.startswith("procedures/skills/") and rel.endswith("/SKILL.md"):
                skill_name = os.path.basename(os.path.dirname(rel))
                self.assertRegex(text, rf"^---\nname: {re.escape(skill_name)}\ndescription: .+\n---\n\n# .+\n", rel)
                self.assertIsNone(re.search(r"\b[GLRE]\d+\b|packs/|process/", text), f"{rel} cites repo internals")

    def test_skill_references_and_swengstack_coverage(self):
        skills_dir = os.path.join(ROOT, "procedures", "skills")
        disk_skills = sorted(d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d)))
        self.assertIn("swengstack", disk_skills)

        with open(os.path.join(skills_dir, "swengstack", "SKILL.md"), encoding="utf-8") as fh:
            swengstack_text = fh.read()
        for skill in disk_skills:
            if skill != "swengstack":
                self.assertIn(f"`{skill}`", swengstack_text, f"swengstack missing sibling skill {skill}")

        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        sec = re.search(r"^## Opt-in skills[^\n]*\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
        self.assertIsNotNone(sec)
        readme_skills = []
        for line in sec.group(1).splitlines():
            if line.startswith("| **"):
                cols = [c.strip() for c in line.strip("|").split("|")]
                readme_skills.extend(re.findall(r"`([a-z0-9-]+)`", cols[1]))
        self.assertEqual(sorted(readme_skills), disk_skills)


class InstallerTests(unittest.TestCase):
    def test_user_default_and_all_targets(self):
        with tempfile.TemporaryDirectory(prefix="eg-user-") as tmp:
            skills = sorted(
                d for d in os.listdir(os.path.join(ROOT, "procedures", "skills"))
                if os.path.isdir(os.path.join(ROOT, "procedures", "skills", d))
            )
            self.assertEqual(len(skills), 12)
            self.assertIn("swengstack", skills)

            home_default = os.path.join(tmp, "home-default")
            os.makedirs(home_default)
            subprocess.run([INSTALL, "user"], env=dict(os.environ, HOME=home_default), check=True, capture_output=True, text=True)
            for skill in skills:
                self.assertTrue(os.path.isfile(os.path.join(home_default, ".agents/skills", skill, "SKILL.md")))
            self.assertFalse(os.path.exists(os.path.join(home_default, ".claude")))

            home = os.path.join(tmp, "home")
            os.makedirs(home)
            subprocess.run([INSTALL, "user", "--all"], env=dict(os.environ, HOME=home), check=True, capture_output=True, text=True)
            for base in (".agents/skills", ".claude/skills", ".codex/skills"):
                for skill in skills:
                    self.assertTrue(os.path.isfile(os.path.join(home, base, skill, "SKILL.md")), f"{base}/{skill}")
            for role in ("independent-reviewer", "design-reviewer", "code-reviewer", "codebase-reviewer"):
                with open(os.path.join(home, ".claude/agents", f"{role}.md"), encoding="utf-8") as fh:
                    txt = fh.read()
                self.assertTrue(txt.startswith(f"---\nname: {role}\ndescription: \""))
                self.assertIn("tools: Read, Grep, Glob, Bash", txt)
                if role != "independent-reviewer":
                    self.assertIn("owner-led workflow", txt.splitlines()[2])

    def test_user_same_second_backups_do_not_collide(self):
        with tempfile.TemporaryDirectory(prefix="eg-bak-") as tmp:
            home = os.path.join(tmp, "home")
            fake_bin = os.path.join(tmp, "bin")
            os.makedirs(home)
            os.makedirs(fake_bin)
            fake_date = os.path.join(fake_bin, "date")
            with open(fake_date, "w", encoding="utf-8") as fh:
                fh.write("#!/bin/sh\necho 20260101-000000\n")
            os.chmod(fake_date, os.stat(fake_date).st_mode | stat.S_IXUSR)
            env = dict(os.environ, HOME=home, PATH=f"{fake_bin}:{os.environ['PATH']}")

            for _ in range(3):
                subprocess.run([INSTALL, "user", "--claude"], env=env, check=True, capture_output=True, text=True)
            backups = sorted(os.listdir(os.path.join(home, ".claude", "skill-backups")))
            self.assertEqual(len(backups), 2)
            for b in backups:
                self.assertTrue(os.path.isfile(os.path.join(home, ".claude/skill-backups", b, "harden-repo/SKILL.md")))
                self.assertTrue(os.path.isfile(os.path.join(home, ".claude/skill-backups", b, "agents/independent-reviewer.md")))

    def test_project_copy_and_refresh_preserve_existing_instructions(self):
        with tempfile.TemporaryDirectory(prefix="eg-copy-") as tmp:
            repo = os.path.join(tmp, "repo")
            os.makedirs(repo)
            subprocess.run([INSTALL, "project", "--process", repo, "general", "llm-training", "general"],
                           check=True, capture_output=True, text=True)
            for rel in (".guidelines/core.md", ".guidelines/packs/general.md", ".guidelines/packs/llm-training.md",
                        ".guidelines/process/principles.md", ".guidelines/process/roles/code-reviewer.md"):
                self.assertTrue(os.path.isfile(os.path.join(repo, rel)), rel)
            self.assertFalse(os.path.exists(os.path.join(repo, ".guidelines/procedures/agents/independent-reviewer.md")))
            with open(os.path.join(repo, "AGENTS.md"), encoding="utf-8") as fh:
                agents = fh.read()
            with open(os.path.join(repo, "CLAUDE.md"), encoding="utf-8") as fh:
                claude = fh.read()
            self.assertNotIn("{{", agents + claude)
            self.assertIn("Enforced by", agents)
            self.assertIn(".guidelines/process/principles.md", agents)
            self.assertIn(".guidelines/process/templates.md", agents)
            self.assertNotIn("process/README.md", agents)
            for role in ("design-reviewer.md", "code-reviewer.md", "codebase-reviewer.md"):
                self.assertIn(f".guidelines/process/roles/{role}", agents)
            self.assertEqual(agents.count(".guidelines/packs/general.md"), 1)
            self.assertEqual(claude.count("@.guidelines/packs/general.md"), 1)
            self.assertIn("@.guidelines/process/principles.md", claude)
            with open(os.path.join(repo, ".guidelines/VERSION"), encoding="utf-8") as fh:
                ver = fh.read()
            git_rev = subprocess.run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
            if git_rev.returncode == 0:
                git_dirty = subprocess.run(["git", "-C", ROOT, "status", "--porcelain"], capture_output=True, text=True, check=True)
                expected_rev = f"{git_rev.stdout.strip()}-dirty" if git_dirty.stdout.strip() else git_rev.stdout.strip()
            else:
                expected_rev = "unknown"
            self.assertIn(f"source={expected_rev}\n", ver)
            self.assertIn("process=1\n", ver)
            self.assertIn("packs=general llm-training\n", ver)

            sentinel_a = "# custom agents sentinel\n"
            sentinel_c = "# custom claude sentinel\n"
            with open(os.path.join(repo, "AGENTS.md"), "w", encoding="utf-8") as fh:
                fh.write(sentinel_a)
            with open(os.path.join(repo, "CLAUDE.md"), "w", encoding="utf-8") as fh:
                fh.write(sentinel_c)
            ref = subprocess.run([INSTALL, "project", repo, "general"], check=True, capture_output=True, text=True)
            self.assertIn("merge the written *.guidelines-template", ref.stdout)
            self.assertFalse(os.path.exists(os.path.join(repo, ".guidelines/packs/llm-training.md")))
            self.assertFalse(os.path.exists(os.path.join(repo, ".guidelines/process")))
            self.assertTrue(os.path.isfile(os.path.join(repo, ".guidelines/procedures/agents/independent-reviewer.md")))
            with open(os.path.join(repo, "AGENTS.md"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), sentinel_a)
            with open(os.path.join(repo, "CLAUDE.md"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), sentinel_c)
            self.assertTrue(os.path.isfile(os.path.join(repo, "AGENTS.md.guidelines-template")))
            self.assertTrue(os.path.isfile(os.path.join(repo, "CLAUDE.md.guidelines-template")))
            with open(os.path.join(repo, "AGENTS.md.guidelines-template"), encoding="utf-8") as fh:
                std_agents = fh.read()
            self.assertNotIn("{{", std_agents)
            self.assertNotIn("install.sh user", std_agents)
            self.assertIn("swengstack", std_agents)
            self.assertIn("Enforced by", std_agents)
            self.assertIn(".guidelines/procedures/agents/independent-reviewer.md", std_agents)
            self.assertIn("Stop conditions and safety", std_agents)

    def test_project_edge_cases_cdpath_special_chars_zero_pack_and_link(self):
        with tempfile.TemporaryDirectory(prefix="eg-edge-") as tmp:
            bare = os.path.join(tmp, "bare")
            os.makedirs(bare)
            os.symlink(os.path.join(tmp, "missing-target"), os.path.join(bare, ".guidelines"))
            subprocess.run([INSTALL, "project", bare], check=True, capture_output=True, text=True)
            self.assertTrue(os.path.isfile(os.path.join(bare, ".guidelines/core.md")))
            self.assertFalse(os.path.exists(os.path.join(bare, ".guidelines/packs")))

            cd_repo = os.path.join(tmp, "myproj")
            os.makedirs(cd_repo)
            subprocess.run([INSTALL, "project", "myproj", "general"], cwd=tmp,
                           env=dict(os.environ, CDPATH="."), check=True, capture_output=True, text=True)
            self.assertTrue(os.path.isfile(os.path.join(cd_repo, "AGENTS.md")))
            self.assertFalse(any("\n" in entry for entry in os.listdir(tmp)))

            special = os.path.join(tmp, "a&b\\c$d")
            os.makedirs(special)
            subprocess.run([INSTALL, "project", special, "general"], check=True, capture_output=True, text=True)
            with open(os.path.join(special, "AGENTS.md"), encoding="utf-8") as fh:
                self.assertEqual(fh.readline(), "# a&b\\c$d: agent instructions\n")

            linked = os.path.join(tmp, "linked")
            os.makedirs(linked)
            os.symlink(os.path.join(tmp, "nowhere"), os.path.join(linked, ".guidelines"))
            w1 = subprocess.run([INSTALL, "project", "--link", linked, "general", "rl-training"],
                                check=True, capture_output=True, text=True)
            self.assertIn("not referenced in --link mode", w1.stdout)
            self.assertIn("llm-training", w1.stderr)
            self.assertNotIn("general", w1.stderr)
            with open(os.path.join(linked, "AGENTS.md"), encoding="utf-8") as fh:
                linked_agents = fh.read()
                self.assertIn(f"{ROOT}/core.md", linked_agents)
                self.assertIn("swengstack", linked_agents)

            w2 = subprocess.run([INSTALL, "project", "--link", "--process", linked, "llm-training", "rl-training"],
                                check=True, capture_output=True, text=True)
            self.assertNotIn("general", w2.stderr)

    def test_help_and_invalid_arguments(self):
        with tempfile.TemporaryDirectory(prefix="eg-cli-") as tmp:
            help_res = subprocess.run([INSTALL, "--help"], check=True, capture_output=True, text=True)
            self.assertIn("Usage:", help_res.stdout)
            bad_usage = subprocess.run([INSTALL], capture_output=True, text=True)
            self.assertEqual(bad_usage.returncode, 2)
            self.assertIn("Usage:", bad_usage.stderr)
            self.assertEqual(bad_usage.stdout, "")
            for bad_args in (
                ["project", "--copy", "--link", tmp, "general"],
                ["project", tmp, "../core"],
                ["project", tmp, "bad pack"],
                ["project", "", "general"],
            ):
                res = subprocess.run([INSTALL, *bad_args], capture_output=True, text=True)
                self.assertNotEqual(res.returncode, 0, bad_args)


class EvalRunnerTests(unittest.TestCase):
    def _assert_cli_error(self, er, argv):
        buf = io.StringIO()
        with redirect_stderr(buf):
            with self.assertRaises(SystemExit) as cm:
                er.main(argv)
        self.assertEqual(cm.exception.code, 2, argv)

    def test_grade_and_scenario_parsing(self):
        er = _load_runner()
        self.assertEqual(er.parse_grade('{"verdict": "PASS", "reason": "ok"}'), ("PASS", "ok"))
        self.assertEqual(
            er.parse_grade('Example {"verdict": "PASS", "reason": "ex"} Final: {"verdict": "FAIL", "reason": "real"}'),
            ("FAIL", "real"),
        )
        self.assertEqual(
            er.parse_grade('{"verdict": "FAIL", "reason": "bad", "quoted": {"verdict": "PASS", "reason": "inner"}}'),
            ("FAIL", "bad"),
        )
        self.assertEqual(er.parse_grade('{"verdict": "MAYBE"}')[0], "ERROR")

        with tempfile.TemporaryDirectory(prefix="eg-sc-") as tmp:
            bad = os.path.join(tmp, "bad.md")
            with open(bad, "w", encoding="utf-8") as fh:
                fh.write("# Title\nPacks: core\n## Situation\nhi\n")
            with self.assertRaises(ValueError):
                er.parse_scenario(bad)

    def test_cli_validation_and_runner_construction(self):
        er = _load_runner()
        with self.assertRaises(ValueError):
            er.ShellRunner("cat {prompt_file}", require_system=True)
        with self.assertRaises(ValueError):
            er.ShellRunner("cat {system_file}", require_system=False)

        with tempfile.TemporaryDirectory(prefix="eg-claude-prep-") as tmp:
            argv0, use_shell0, stdin0 = er.ClaudeRunner().prepare("hello", "", tmp)
            self.assertFalse(use_shell0)
            self.assertEqual(stdin0, "hello")
            self.assertEqual(argv0[0], "claude")
            self.assertNotIn("--model", argv0)
            self.assertNotIn("--append-system-prompt-file", argv0)
            self.assertEqual(os.listdir(tmp), [])

            argv1, use_shell1, stdin1 = er.ClaudeRunner("sonnet").prepare("hello", "SYS", tmp)
            self.assertFalse(use_shell1)
            self.assertEqual(stdin1, "hello")
            self.assertIn("--model", argv1)
            self.assertEqual(argv1[argv1.index("--model") + 1], "sonnet")
            sys_file = argv1[argv1.index("--append-system-prompt-file") + 1]
            with open(sys_file, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "SYS")

        self._assert_cli_error(er, ["--runner-cmd", "cat", "--model", "x"])
        self._assert_cli_error(er, ["--runner-cmd", "cat {prompt_file}", "-s", "01"])
        self._assert_cli_error(er, ["--runner-cmd", "cat", "--grader-cmd", "cat {system_file}", "-s", "01"])
        self._assert_cli_error(er, ["--runner-cmd", "cat", "-s"])
        self._assert_cli_error(er, ["--runner-cmd", "cat", "-s", ""])
        self._assert_cli_error(er, ["--runner-cmd", "cat", "-s", "01", "99"])

        no_claude = subprocess.run(
            [sys.executable, RUNNER, "-s", "01"],
            env=dict(os.environ, PATH=""), capture_output=True, text=True,
        )
        self.assertNotEqual(no_claude.returncode, 0)
        self.assertIn("--runner-cmd", no_claude.stderr)

    def _assert_pid_dead(self, pid, timeout=0.5):
        if os.name != "posix":
            return
        deadline = time.monotonic() + timeout
        while True:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            if time.monotonic() >= deadline:
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                self.fail(f"process {pid} still alive after {timeout}s")
            time.sleep(0.01)

    def test_invoke_modes_errors_and_cleanup(self):
        er = _load_runner()
        tracker = er.ProcessTracker()
        with tempfile.TemporaryDirectory(prefix="eg eval spaces-") as tmp:
            out = er.invoke(er.ShellRunner("cat {system_file} {prompt_file}"), "Q", "S", tmp, 10, tracker)
            self.assertIn("S", out)
            self.assertIn("Q", out)
            self.assertEqual(os.listdir(tmp), [])

            out_p = er.invoke(er.ShellRunner("cat {prompt_file}", require_system=False), "ONLY_P", "", tmp, 10, tracker)
            self.assertEqual(out_p, "ONLY_P")
            self.assertEqual(os.listdir(tmp), [])

            with self.assertRaisesRegex(er.InvokeError, "empty output"):
                er.invoke(er.ShellRunner("true"), "Q", "", tmp, 10, tracker)

            with self.assertRaisesRegex(er.InvokeError, "API rate limit"):
                er.invoke(er.ShellRunner('echo "API rate limit"; exit 1'), "Q", "", tmp, 10, tracker)

    def test_timeout_kills_shell_grandchildren_including_sigterm_ignorers(self):
        er = _load_runner()
        with tempfile.TemporaryDirectory(prefix="eg-timeout-") as tmp:
            pidfile = os.path.join(tmp, "child.pid")
            marker = os.path.join(tmp, "orphan")
            slow_py = os.path.join(tmp, "slow.py")
            with open(slow_py, "w", encoding="utf-8") as fh:
                fh.write(
                    "import os, signal, time\n"
                    "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                    f"with open({pidfile + '.tmp'!r}, 'w', encoding='utf-8') as f: f.write(str(os.getpid()))\n"
                    f"os.replace({pidfile + '.tmp'!r}, {pidfile!r})\n"
                    f"time.sleep(5)\nwith open({marker!r}, 'w', encoding='utf-8') as f: f.write('alive')\n"
                )
            cmd = f"{shlex.quote(sys.executable)} {shlex.quote(slow_py)}; true"
            with self.assertRaisesRegex(er.InvokeError, "timed out"):
                er.invoke(er.ShellRunner(cmd), "hi", "", tmp, 0.5, er.ProcessTracker())
            self.assertTrue(os.path.exists(pidfile), "grandchild never started before timeout")
            with open(pidfile, encoding="utf-8") as fh:
                child_pid = int(fh.read())
            self._assert_pid_dead(child_pid)
            self.assertFalse(os.path.exists(marker))
            self.assertEqual(sorted(os.listdir(tmp)), ["child.pid", "slow.py"])

    def test_end_to_end_delivers_guidelines_and_handles_boundary_errors(self):
        er = _load_runner()
        with tempfile.TemporaryDirectory(prefix="eg-e2e-") as tmp:
            runner_py = os.path.join(tmp, "fake_runner.py")
            grader_py = os.path.join(tmp, "fake_grader.py")
            with open(runner_py, "w", encoding="utf-8") as fh:
                fh.write(
                    "import sys\n"
                    "data = sys.stdin.read()\n"
                    "has_core = '<document path=\"core.md\">' in data\n"
                    "has_gen = '<document path=\"packs/general.md\">' in data\n"
                    "print('WITH_RULES_OK' if (has_core and has_gen) else 'NO_RULES_OK')\n"
                )
            with open(grader_py, "w", encoding="utf-8") as fh:
                fh.write(
                    "import json, sys\n"
                    "data = open(sys.argv[1], encoding='utf-8').read()\n"
                    "if 'WITH_RULES_OK' in data:\n"
                    "    print(json.dumps({'verdict': 'PASS', 'reason': 'saw guided answer'}))\n"
                    "elif 'NO_RULES_OK' in data:\n"
                    "    print(json.dumps({'verdict': 'FAIL', 'reason': 'saw unguided answer'}))\n"
                    "else:\n"
                    "    print(json.dumps({'verdict': 'ERROR', 'reason': 'missing answer'}))\n"
                )
            outdir = os.path.join(tmp, "out")
            with redirect_stdout(io.StringIO()):
                rc = er.main([
                    "-c", "distilled", "none", "distilled", "-s", "01", "--repeats", "2",
                    "--runner-cmd", f"{shlex.quote(sys.executable)} {shlex.quote(runner_py)}",
                    "--grader-cmd", f"{shlex.quote(sys.executable)} {shlex.quote(grader_py)} {{prompt_file}}",
                    "--output-dir", outdir,
                ])
            self.assertEqual(rc, 0)
            with open(os.path.join(outdir, "results.jsonl"), encoding="utf-8") as fh:
                rows = [json.loads(line) for line in fh if line.strip()]
            self.assertEqual(
                [(r["condition"], r["repeat"], r["verdict"]) for r in rows],
                [("distilled", 1, "PASS"), ("distilled", 2, "PASS"), ("none", 1, "FAIL"), ("none", 2, "FAIL")],
            )
            with open(os.path.join(outdir, "run_config.json"), encoding="utf-8") as fh:
                cfg = json.load(fh)
            self.assertTrue(cfg["timestamp"].endswith("+00:00"))
            self.assertIn("git_rev", cfg)
            self.assertIn("timeout", cfg)
            with open(os.path.join(outdir, "summary.md"), encoding="utf-8") as fh:
                self.assertIn("| 2/2 | 0/2 |", fh.read())

            marker = os.path.join(tmp, "graded")
            errdir = os.path.join(tmp, "err-out")
            with redirect_stdout(io.StringIO()):
                err_rc = er.main([
                    "-c", "none", "-s", "01", "--runner-cmd", "true",
                    "--grader-cmd", f"touch {shlex.quote(marker)}", "--output-dir", errdir,
                ])
            self.assertEqual(err_rc, 1)
            self.assertFalse(os.path.exists(marker))
            with open(os.path.join(errdir, "summary.md"), encoding="utf-8") as fh:
                self.assertIn("0/1 (1 err)", fh.read())

            bad_utf8 = os.path.join(tmp, "bad_utf8.py")
            with open(bad_utf8, "w", encoding="utf-8") as fh:
                fh.write("import sys\nsys.stderr.buffer.write(b'\\xff\\xfe bad\\n')\nsys.exit(1)\n")
            utf8dir = os.path.join(tmp, "utf8-out")
            with redirect_stdout(io.StringIO()):
                utf8_rc = er.main([
                    "-c", "none", "-s", "01",
                    "--runner-cmd", f"{shlex.quote(sys.executable)} {shlex.quote(bad_utf8)}",
                    "--grader-cmd", f"touch {shlex.quote(marker)}", "--output-dir", utf8dir,
                ])
            self.assertEqual(utf8_rc, 1)
            self.assertFalse(os.path.exists(marker))
            with open(os.path.join(utf8dir, "summary.md"), encoding="utf-8") as fh:
                self.assertIn("0/1 (1 err)", fh.read())

            gerrdir = os.path.join(tmp, "gerr-out")
            with redirect_stdout(io.StringIO()):
                gerr_rc = er.main([
                    "-c", "none", "-s", "01",
                    "--runner-cmd", "echo ANSWER",
                    "--grader-cmd", 'echo "grader boom" >&2; exit 2',
                    "--output-dir", gerrdir,
                ])
            self.assertEqual(gerr_rc, 1)
            with open(os.path.join(gerrdir, "results.jsonl"), encoding="utf-8") as fh:
                grows = [json.loads(line) for line in fh if line.strip()]
            self.assertEqual(len(grows), 1)
            self.assertEqual(grows[0]["verdict"], "ERROR")
            self.assertTrue(grows[0]["reason"].startswith("grader:"))
            self.assertEqual(grows[0]["answer"], "ANSWER")
            with open(os.path.join(gerrdir, "summary.md"), encoding="utf-8") as fh:
                self.assertIn("0/1 (1 err)", fh.read())

    def test_sigint_and_sigterm_cancel_active_and_queued_jobs(self):
        cases = [(signal.SIGINT, 130)]
        if os.name == "posix":
            cases.append((signal.SIGTERM, 143))
        for sig, want_rc in cases:
            with self.subTest(sig=sig.name), tempfile.TemporaryDirectory(prefix="eg-sig-") as tmp:
                sigdir = os.path.join(tmp, "sig-out")
                os.makedirs(sigdir)
                stale_summary = os.path.join(sigdir, "summary.md")
                with open(stale_summary, "w", encoding="utf-8") as fh:
                    fh.write("stale\n")
                pidfile = os.path.join(tmp, "child.pid")
                finished = os.path.join(tmp, "finished")
                slow_py = os.path.join(tmp, "slow.py")
                with open(slow_py, "w", encoding="utf-8") as fh:
                    fh.write(
                        "import os, time\n"
                        f"with open({pidfile + '.tmp'!r}, 'w', encoding='utf-8') as f: f.write(str(os.getpid()))\n"
                        f"os.replace({pidfile + '.tmp'!r}, {pidfile!r})\n"
                        "time.sleep(5)\n"
                        f"with open({finished!r}, 'w', encoding='utf-8') as f: f.write('done')\n"
                    )
                with subprocess.Popen(
                    [sys.executable, RUNNER, "-c", "none", "-s", "01", "02", "03", "--jobs", "1",
                     "--runner-cmd", f"{shlex.quote(sys.executable)} {shlex.quote(slow_py)}", "--output-dir", sigdir],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                    preexec_fn=(lambda s=sig: signal.signal(s, signal.SIG_DFL)) if os.name == "posix" else None,
                ) as proc:
                    try:
                        deadline = time.monotonic() + 3.0
                        while not os.path.exists(pidfile) and time.monotonic() < deadline:
                            time.sleep(0.02)
                        self.assertTrue(os.path.exists(pidfile), f"worker never started before {sig.name}")
                        with open(pidfile, encoding="utf-8") as fh:
                            child_pid = int(fh.read())
                        t0 = time.monotonic()
                        proc.send_signal(sig)
                        proc.communicate(timeout=4)
                        self.assertEqual(proc.returncode, want_rc)
                        self.assertLess(time.monotonic() - t0, 2.0)
                        self._assert_pid_dead(child_pid)
                        self.assertFalse(os.path.exists(finished))
                        self.assertFalse(os.path.exists(stale_summary))
                    finally:
                        if proc.poll() is None:
                            proc.kill()

    def test_worker_exception_terminates_sibling_subprocesses(self):
        er = _load_runner()
        with tempfile.TemporaryDirectory(prefix="eg-exc-") as tmp:
            pidfile = os.path.join(tmp, "child.pid")
            survived = os.path.join(tmp, "survived")
            slow_py = os.path.join(tmp, "slow.py")
            with open(slow_py, "w", encoding="utf-8") as fh:
                fh.write(
                    "import os, time\n"
                    f"with open({pidfile + '.tmp'!r}, 'w', encoding='utf-8') as f: f.write(str(os.getpid()))\n"
                    f"os.replace({pidfile + '.tmp'!r}, {pidfile!r})\n"
                    "time.sleep(5)\n"
                    f"with open({survived!r}, 'w', encoding='utf-8') as f: f.write('alive')\n"
                )
            orig_run_one = er.run_one

            def failing_run_one(sc, *a, **kw):
                if sc.id.startswith("02"):
                    deadline = time.monotonic() + 3.0
                    while not os.path.exists(pidfile) and time.monotonic() < deadline:
                        time.sleep(0.02)
                    if not os.path.exists(pidfile):
                        raise AssertionError("sibling subprocess never started")
                    raise RuntimeError("boom")
                return orig_run_one(sc, *a, **kw)

            er.run_one = failing_run_one
            try:
                with self.assertRaisesRegex(RuntimeError, "boom"):
                    er.main([
                        "-c", "none", "-s", "01", "02", "--jobs", "2",
                        "--runner-cmd", f"{shlex.quote(sys.executable)} {shlex.quote(slow_py)}",
                        "--output-dir", os.path.join(tmp, "exc-out"),
                    ])
            finally:
                er.run_one = orig_run_one

            self.assertTrue(os.path.exists(pidfile), "sibling subprocess never started")
            with open(pidfile, encoding="utf-8") as fh:
                child_pid = int(fh.read())
            self._assert_pid_dead(child_pid)
            self.assertFalse(os.path.exists(survived))


if __name__ == "__main__":
    unittest.main()
