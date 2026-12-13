"""Consistency, install.sh, and evals/run.py checks for engineering-guidelines."""
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import types
import unittest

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


class RepoChecks(unittest.TestCase):
    def test_rules_scenarios_ledger_and_harness_neutrality(self):
        expected = {
            "packs/general.md": (r"^- \*\*(G\d+)\b", {f"G{i}" for i in range(1, 31)}),
            "packs/llm-training.md": (r"^- \*\*(L\d+)\b", {f"L{i}" for i in range(1, 28)}),
            "packs/rl-training.md": (r"^- \*\*(R\d+)\b", {f"R{i}" for i in range(1, 23)}),
            "packs/research-evidence.md": (r"^- \*\*(E\d+)\b", {f"E{i}" for i in range(1, 20)}),
        }
        all_ids = {f"core-{i}" for i in range(1, 11)}
        for rel, (pat, want) in expected.items():
            found = _extract_ids(rel, pat)
            self.assertEqual(len(found), len(set(found)), rel)
            self.assertEqual(set(found), want, rel)
            all_ids |= set(found)

        er = _load_runner()
        pack_for = {"G": "general", "L": "llm-training", "R": "rl-training", "E": "research-evidence"}
        scenarios = sorted(glob.glob(os.path.join(ROOT, "evals", "scenarios", "*.md")))
        self.assertEqual(len(scenarios), 32)
        for path in scenarios:
            sc = er.parse_scenario(path)
            for cond in er.CONDITIONS:
                gt = er.guideline_text(cond, sc["packs"])
                if cond != "none":
                    self.assertTrue(gt)
            for rule in [r.strip() for r in sc["rules"].split(",") if r.strip()]:
                self.assertIn(rule, all_ids, path)
                if rule[0] in pack_for:
                    self.assertIn(pack_for[rule[0]], sc["packs"], f"{path}: {rule}")

        with open(os.path.join(ROOT, "ledger", "lessons.md"), encoding="utf-8") as fh:
            for m in re.finditer(r"`([^`]+)`", fh.read()):
                ref = m.group(1)
                if "/" in ref and not ref.startswith((".", "http")) and not ref.endswith("/") and " " not in ref:
                    self.assertTrue(os.path.exists(os.path.join(ROOT, ref.split(":")[0])), ref)

        active = (
            ["README.md", "core.md", "install.sh"]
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
            (r"\b(behaviour|judgement|summarises|summarising|normalise|normalisation|centred|re-centred|neighbour|neighbours|relabelled|labelled|recognise|artefact|minimise|hypothesise|parallelise|visualisation|crystallise|maximise|optimise|cancelling)\b", re.I),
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

    def test_install_user_and_project_modes(self):
        with tempfile.TemporaryDirectory(prefix="eg-inst-") as tmp:
            env = dict(os.environ, HOME=tmp)
            subprocess.run([INSTALL, "user", "--all"], env=env, check=True, capture_output=True, text=True)
            skills = sorted(
                d for d in os.listdir(os.path.join(ROOT, "procedures", "skills"))
                if os.path.isdir(os.path.join(ROOT, "procedures", "skills", d))
            )
            self.assertEqual(len(skills), 11)
            for base in (".agents/skills", ".claude/skills", ".codex/skills"):
                for skill in skills:
                    self.assertTrue(os.path.isfile(os.path.join(tmp, base, skill, "SKILL.md")), f"{base}/{skill}")
            for role in ("independent-reviewer", "design-reviewer", "code-reviewer", "codebase-reviewer"):
                with open(os.path.join(tmp, ".claude/agents", f"{role}.md"), encoding="utf-8") as fh:
                    txt = fh.read()
                self.assertTrue(txt.startswith(f"---\nname: {role}\ndescription: \""))
                self.assertIn("tools: Read, Grep, Glob, Bash", txt)

            # Back-to-back user reinstalls in the same second create distinct backups without collisions.
            subprocess.run([INSTALL, "user", "--all"], env=env, check=True, capture_output=True, text=True)
            subprocess.run([INSTALL, "user", "--claude"], env=env, check=True, capture_output=True, text=True)
            self.assertEqual(len(os.listdir(os.path.join(tmp, ".claude", "skill-backups"))), 2)

            repo = os.path.join(tmp, "repo")
            os.makedirs(repo)
            subprocess.run([INSTALL, "project", "--process", repo, "general", "llm-training", "general"],
                           check=True, capture_output=True, text=True)
            with open(os.path.join(repo, "AGENTS.md"), encoding="utf-8") as fh:
                agents = fh.read()
            with open(os.path.join(repo, "CLAUDE.md"), encoding="utf-8") as fh:
                claude = fh.read()
            self.assertNotIn("{{", agents + claude)
            self.assertEqual(agents.count(".guidelines/packs/general.md"), 1)
            self.assertEqual(claude.count("@.guidelines/packs/general.md"), 1)
            self.assertIn("@.guidelines/process/principles.md", claude)
            self.assertIn("docs/design.md", agents)
            self.assertIn("docs/decisions/", agents)
            self.assertFalse(os.path.exists(os.path.join(repo, ".guidelines/procedures/agents/independent-reviewer.md")))
            with open(os.path.join(repo, ".guidelines/VERSION"), encoding="utf-8") as fh:
                ver = fh.read()
            self.assertIn("process=1\n", ver)
            self.assertIn("packs=general llm-training\n", ver)

            # Refresh removes stale packs and process/ without overwriting existing AGENTS.md/CLAUDE.md.
            subprocess.run([INSTALL, "project", repo, "general"], check=True, capture_output=True, text=True)
            self.assertFalse(os.path.exists(os.path.join(repo, ".guidelines/packs/llm-training.md")))
            self.assertFalse(os.path.exists(os.path.join(repo, ".guidelines/process")))
            self.assertTrue(os.path.isfile(os.path.join(repo, ".guidelines/procedures/agents/independent-reviewer.md")))
            with open(os.path.join(repo, ".guidelines/VERSION"), encoding="utf-8") as fh:
                ver2 = fh.read()
            self.assertIn("process=0\n", ver2)
            self.assertIn("packs=general\n", ver2)
            self.assertTrue(os.path.isfile(os.path.join(repo, "AGENTS.md.guidelines-template")))
            with open(os.path.join(repo, "AGENTS.md.guidelines-template"), encoding="utf-8") as fh:
                std_agents = fh.read()
            self.assertIn("Architecture and ownership map", std_agents)
            self.assertIn("Public interfaces and persisted data", std_agents)
            self.assertTrue(os.path.isfile(os.path.join(repo, "CLAUDE.md.guidelines-template")))

            # Zero-pack install succeeds cleanly with no leftover placeholders.
            bare = os.path.join(tmp, "bare")
            os.makedirs(bare)
            os.symlink(os.path.join(tmp, "missing-target"), os.path.join(bare, ".guidelines"))
            subprocess.run([INSTALL, "project", bare], check=True, capture_output=True, text=True)
            self.assertTrue(os.path.isdir(os.path.join(bare, ".guidelines")))
            self.assertFalse(os.path.islink(os.path.join(bare, ".guidelines")))
            with open(os.path.join(bare, "CLAUDE.md"), encoding="utf-8") as fh:
                self.assertNotIn("{{", fh.read())

            # Link mode references checkout directly without copying .guidelines/, and pack warnings name only missing packs.
            linked = os.path.join(tmp, "linked")
            os.makedirs(linked)
            w1 = subprocess.run([INSTALL, "project", "--link", linked, "general", "rl-training"],
                                check=True, capture_output=True, text=True)
            self.assertFalse(os.path.exists(os.path.join(linked, ".guidelines")))
            self.assertIn("llm-training", w1.stderr)
            self.assertNotIn("general", w1.stderr)
            with open(os.path.join(linked, "AGENTS.md"), encoding="utf-8") as fh:
                linked_agents = fh.read()
            self.assertIn(f"{ROOT}/core.md", linked_agents)
            self.assertNotIn("{{", linked_agents)

            w2 = subprocess.run([INSTALL, "project", "--link", "--process", linked, "llm-training", "rl-training"],
                                check=True, capture_output=True, text=True)
            self.assertNotIn("general", w2.stderr)

            bad = subprocess.run([INSTALL, "project", "--copy", "--link", repo, "general"], capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            trav = subprocess.run([INSTALL, "project", repo, "../core"], capture_output=True, text=True)
            self.assertNotEqual(trav.returncode, 0)

    def test_eval_runner_behavior(self):
        er = _load_runner()
        self.assertEqual(er.parse_grade('{"verdict": "PASS", "reason": "ok"}'), ("PASS", "ok"))
        self.assertEqual(er.parse_grade('Example {"verdict": "PASS", "reason": "ex"} Final: {"verdict": "FAIL", "reason": "real"}'),
                         ("FAIL", "real"))
        self.assertEqual(er.parse_grade('{"verdict": "MAYBE"}')[0], "ERROR")
        bad_cli = subprocess.run([sys.executable, RUNNER, "--runner-cmd", "cat", "--model", "x"], capture_output=True, text=True)
        self.assertNotEqual(bad_cli.returncode, 0)
        partial_tmpl = subprocess.run([sys.executable, RUNNER, "--runner-cmd", "cat {prompt_file}", "-s", "01"],
                                      capture_output=True, text=True)
        self.assertNotEqual(partial_tmpl.returncode, 0)
        bad_prefix = subprocess.run([sys.executable, RUNNER, "--runner-cmd", "cat", "-s", "01", "99"],
                                    capture_output=True, text=True)
        self.assertNotEqual(bad_prefix.returncode, 0)
        no_claude = subprocess.run(
            [sys.executable, RUNNER, "-s", "01"],
            env=dict(os.environ, PATH=""), capture_output=True, text=True,
        )
        self.assertNotEqual(no_claude.returncode, 0)
        self.assertIn("--runner-cmd", no_claude.stderr)

        with tempfile.TemporaryDirectory(prefix="eg eval spaces-") as tmp:
            ok, out = er.invoke("Q", "S", "cat {system_file} {prompt_file}", "", tmp, 10)
            self.assertTrue(ok and "S" in out and "Q" in out)
            bad_ok, _ = er.invoke("Q", "S", "cat {prompt_file}", "", tmp, 10)
            self.assertFalse(bad_ok)

            marker = os.path.join(tmp, "graded")
            sc = er.parse_scenario(os.path.join(ROOT, "evals", "scenarios", "01-none-crash-in-new-consumer.md"))
            args = types.SimpleNamespace(
                runner_cmd="exit 1", grader_cmd=f"touch '{marker}'", model="", grader_model="", timeout=10,
            )
            self.assertEqual(er.run_one(sc, "none", 1, args, tmp)["verdict"], "ERROR")
            self.assertFalse(os.path.exists(marker))

            outdir = os.path.join(tmp, "out")
            rc = er.main(["-c", "distilled", "none", "distilled", "-s", "01", "--repeats", "2",
                          "--runner-cmd", "printf 'Trace first.'",
                          "--grader-cmd", 'printf \'{"verdict": "PASS", "reason": "ok"}\'', "--output-dir", outdir])
            self.assertEqual(rc, 0)
            with open(os.path.join(outdir, "results.jsonl"), encoding="utf-8") as fh:
                rows = [json.loads(line) for line in fh if line.strip()]
            self.assertEqual([(r["condition"], r["repeat"], r["verdict"]) for r in rows],
                             [("distilled", 1, "PASS"), ("distilled", 2, "PASS"), ("none", 1, "PASS"), ("none", 2, "PASS")])
            self.assertTrue(os.path.isfile(os.path.join(outdir, "run_config.json")))
            self.assertTrue(os.path.isfile(os.path.join(outdir, "summary.md")))

            errdir = os.path.join(tmp, "err-out")
            err_rc = er.main(["-c", "none", "-s", "01", "--runner-cmd", "exit 1",
                              "--grader-cmd", 'printf \'{"verdict": "PASS", "reason": "ok"}\'', "--output-dir", errdir])
            self.assertEqual(err_rc, 1)
            with open(os.path.join(errdir, "summary.md"), encoding="utf-8") as fh:
                self.assertIn("0/1 (1 err)", fh.read())


if __name__ == "__main__":
    unittest.main()
