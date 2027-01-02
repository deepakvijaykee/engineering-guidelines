"""Installer and repository sanity checks for engineering-guidelines."""
import glob
import json
import os
import re
import stat
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(ROOT, "install.sh")

PACK_RULES = {
    "packs/general.md": (r"^- \*\*(G\d+)\b", {f"G{i}" for i in range(1, 32)}),
    "packs/llm-training.md": (r"^- \*\*(L\d+)\b", {f"L{i}" for i in range(1, 28)}),
    "packs/rl-training.md": (r"^- \*\*(R\d+)\b", {f"R{i}" for i in range(1, 23)}),
    "packs/research-evidence.md": (r"^- \*\*(E\d+)\b", {f"E{i}" for i in range(1, 20)}),
}


def _read(rel: str) -> str:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def _tiered_skills() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for tier in ("core", "auxiliary"):
        tier_dir = os.path.join(ROOT, "procedures", "skills", tier)
        out[tier] = sorted(d for d in os.listdir(tier_dir) if os.path.isdir(os.path.join(tier_dir, d)))
    return out


def _skills() -> list[str]:
    tiered = _tiered_skills()
    return sorted(tiered["core"] + tiered["auxiliary"])


def _parse_skill_frontmatter(text: str, label: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n\n# .+\n", text, re.S)
    if not m:
        raise ValueError(f"{label}: missing valid YAML frontmatter and title heading")
    data: dict[str, str] = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^([a-z0-9_-]+):[ \t]+(.+)$", line)
        if not kv:
            raise ValueError(f"{label}: unsupported frontmatter line {line!r}")
        key, raw_val = kv.group(1), kv.group(2)
        if key in data:
            raise ValueError(f"{label}: duplicate frontmatter key {key!r}")
        if key == "name":
            if not re.fullmatch(r"[a-z0-9-]+", raw_val):
                raise ValueError(f"{label}: invalid skill name {raw_val!r}")
            data[key] = raw_val
        elif key == "description":
            if not (len(raw_val) >= 2 and raw_val.startswith('"') and raw_val.endswith('"')):
                raise ValueError(f"{label}: description must be a double-quoted JSON/YAML string")
            try:
                val = json.loads(raw_val)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{label}: invalid quoted description: {exc}") from exc
            if not val.strip():
                raise ValueError(f"{label}: empty description")
            data[key] = val
        else:
            raise ValueError(f"{label}: unexpected frontmatter key {key!r}")
    if set(data) != {"name", "description"}:
        raise ValueError(f"{label}: expected keys name and description, got {sorted(data)}")
    return data


class RepoSanityTests(unittest.TestCase):
    def test_rule_ids(self):
        core_text = _read("core.md")
        core_nums = re.findall(r"^(\d+)\.\s+\*\*", core_text, re.M)
        self.assertEqual(core_nums, [str(i) for i in range(1, 11)])

        for rel, (pat, want) in PACK_RULES.items():
            found = re.findall(pat, _read(rel), re.M)
            self.assertEqual(len(found), len(set(found)), rel)
            self.assertEqual(set(found), want, rel)

    def test_skills_frontmatter_and_wiring(self):
        tiered = _tiered_skills()
        core_skills, aux_skills = tiered["core"], tiered["auxiliary"]
        self.assertEqual(len(core_skills), 6)
        self.assertEqual(len(aux_skills), 5)
        self.assertTrue(set(core_skills).isdisjoint(aux_skills))
        self.assertIn("swengstack", core_skills)

        skills_root = os.path.join(ROOT, "procedures", "skills")
        self.assertEqual(sorted(e for e in os.listdir(skills_root) if e != ".DS_Store"), ["auxiliary", "core"])

        skills = _skills()
        for tier, names in tiered.items():
            for skill in names:
                rel = f"procedures/skills/{tier}/{skill}/SKILL.md"
                text = _read(rel)
                fm = _parse_skill_frontmatter(text, rel)
                self.assertEqual(fm["name"], skill, rel)
                self.assertIsNone(re.search(r"\b[GLRE]\d+\b|packs/|process/", text), f"{rel} cites repo internals")

        reviewer_rel = "procedures/agents/independent-reviewer.md"
        self.assertIsNone(
            re.search(r"\b[GLRE]\d+\b|packs/|process/", _read(reviewer_rel)),
            f"{reviewer_rel} cites repo internals",
        )

        swengstack = _read("procedures/skills/core/swengstack/SKILL.md")
        for skill in skills:
            if skill != "swengstack":
                self.assertIn(f"`{skill}`", swengstack, f"swengstack missing sibling skill {skill}")

        readme = _read("README.md")
        for heading, expected in (("### Core spine", core_skills), ("### Auxiliary specialists", aux_skills)):
            sec = re.search(rf"^{re.escape(heading)}[^\n]*\n(.*?)(?=^##+ |\Z)", readme, re.M | re.S)
            self.assertIsNotNone(sec, heading)
            found = []
            for line in sec.group(1).splitlines():
                if not line.startswith("|") or line.startswith(("| Skill", "|---")):
                    continue
                cols = [c.strip() for c in line.strip("|").split("|")]
                found.extend(re.findall(r"`([a-z0-9-]+)`", cols[0]))
            self.assertEqual(sorted(found), expected, heading)

    def test_frontmatter_validator_rejects_broken_yaml(self):
        good_cases = (
            '---\nname: demo\ndescription: "Plain description."\n---\n\n# Demo\n',
            '---\nname: demo\ndescription: "Quoted: colon, # hash, and \\"quotes\\""\n---\n\n# Demo\n',
        )
        want_descs = ("Plain description.", 'Quoted: colon, # hash, and "quotes"')
        for sample, want_desc in zip(good_cases, want_descs):
            fm = _parse_skill_frontmatter(sample, "good")
            self.assertEqual(fm["name"], "demo")
            self.assertEqual(fm["description"], want_desc)

        bad_cases = (
            '---\nname:demo\ndescription: "Missing space after key"\n---\n\n# Demo\n',
            "---\nname: demo\ndescription: Unquoted description\n---\n\n# Demo\n",
            "---\nname: demo\ndescription: Unquoted: colon\n---\n\n# Demo\n",
            "---\nname: demo\ndescription: 0x10\n---\n\n# Demo\n",
            "---\nname: demo\ndescription: off\n---\n\n# Demo\n",
            '---\nname: demo\ndescription: "   "\n---\n\n# Demo\n',
            '---\nname: demo\ndescription: "dup"\ndescription: "second"\n---\n\n# Demo\n',
            '---\nname: demo\ndescription: "unterminated\n---\n\n# Demo\n',
            '---\nname: demo\ndescription: "bad \\x escape"\n---\n\n# Demo\n',
            '---\nname: demo\ndescription: "ok"\nextra: "nope"\n---\n\n# Demo\n',
        )
        for sample in bad_cases:
            with self.assertRaises(ValueError, msg=sample):
                _parse_skill_frontmatter(sample, "bad")

    def test_ledger_links_and_tool_neutrality(self):
        all_ids = {f"core-{i}" for i in range(1, 11)}
        for _, ids in PACK_RULES.values():
            all_ids |= ids

        ledger = _read("ledger/lessons.md")
        for m in re.finditer(r"`([^`]+)`", ledger):
            ref = m.group(1)
            if "/" in ref and not ref.startswith((".", "http")) and " " not in ref:
                self.assertTrue(os.path.exists(os.path.join(ROOT, ref.split(":")[0])), ref)
        for line in ledger.splitlines():
            if not re.match(r"^\|\s*\d+\s*\|", line):
                continue
            cols = [c.strip() for c in line.strip("|").split("|")]
            for tok in re.findall(r"\b(?:core-\d+|[GLRE]\d+)\b", cols[3]):
                self.assertIn(tok, all_ids, f"ledger unknown rule {tok}: {line}")

        active = ["README.md", "AGENTS.md", "CLAUDE.md", "core.md", "install.sh", "ledger/lessons.md"]
        for pat in ("packs/*.md", "procedures/agents/*.md", "procedures/skills/*/*/SKILL.md", "templates/*"):
            active.extend(sorted(glob.glob(pat, root_dir=ROOT)))
        forbidden = (
            r"\bAgent tool\b", r"\bSkill tool\b", r"\bTaskStop\b",
            r'isolation:\s*"worktree"', r"\bWebSearch\b", r"\bArtifact tool\b",
            r"\bscratchpad directory\b", r"\bhelper AI\b", r"\.cursor/rules",
        )
        for rel in active:
            text = _read(rel)
            for pat in forbidden:
                self.assertIsNone(re.search(pat, text), f"{rel} matched {pat}")


class InstallerTests(unittest.TestCase):
    def _assert_rendered_refs_exist(self, repo: str, text: str):
        self.assertNotIn("{{", text)
        refs = re.findall(r"(?:@|`)((?:\.guidelines|/)[^`\s]+)", text)
        self.assertTrue(refs, "expected at least one rendered guideline path")
        for ref in refs:
            target = ref if os.path.isabs(ref) else os.path.join(repo, ref)
            self.assertTrue(os.path.exists(target), f"rendered ref missing on disk: {ref}")

    def test_user_install_and_backup(self):
        skills = _skills()
        with tempfile.TemporaryDirectory(prefix="eg-user-") as tmp:
            home_default = os.path.join(tmp, "home-default")
            os.makedirs(home_default)
            subprocess.run([INSTALL, "user"], env=dict(os.environ, HOME=home_default), check=True, capture_output=True, text=True)
            for skill in skills:
                self.assertTrue(os.path.isfile(os.path.join(home_default, ".agents/skills", skill, "SKILL.md")))
            self.assertFalse(os.path.exists(os.path.join(home_default, ".claude")))
            self.assertFalse(os.path.exists(os.path.join(home_default, ".config", "opencode")))
            self.assertFalse(os.path.exists(os.path.join(home_default, ".pi")))

            home = os.path.join(tmp, "home")
            os.makedirs(home)
            env = dict(os.environ, HOME=home)
            res = subprocess.run([INSTALL, "user", "--all"], env=env, check=True, capture_output=True, text=True)
            self.assertIn("Claude Code agents", res.stdout)
            self.assertIn("OpenCode agents", res.stdout)
            self.assertIn("Pi agents", res.stdout)
            self.assertFalse(os.path.exists(os.path.join(home, ".agents", "skill-backups")))
            for base in (".agents/skills", ".claude/skills", ".codex/skills"):
                for skill in skills:
                    self.assertTrue(os.path.isfile(os.path.join(home, base, skill, "SKILL.md")), f"{base}/{skill}")
            for agents_dir, extra_pat in (
                (os.path.join(home, ".claude", "agents"), r"tools: Read, Grep, Glob, Bash"),
                (
                    os.path.join(home, ".config", "opencode", "agents"),
                    r'mode: subagent\npermissions:\n  - action: edit\n    resource: "\*"\n    effect: deny\n  - action: subagent\n    resource: "\*"\n    effect: deny',
                ),
                (os.path.join(home, ".pi", "agent", "agents"), r"tools: read, grep, find, ls, bash\nacceptanceRole: read-only"),
            ):
                self.assertEqual(os.listdir(agents_dir), ["independent-reviewer.md"])
                with open(os.path.join(agents_dir, "independent-reviewer.md"), encoding="utf-8") as fh:
                    agent_txt = fh.read()
                m = re.match(rf'^---\nname: independent-reviewer\ndescription: "([^"\n]+)"\n{extra_pat}\n---\n\n', agent_txt)
                self.assertIsNotNone(m, agent_txt[:320])
                desc = m.group(1)
                self.assertLessEqual(len(desc), 200)
                self.assertNotIn("**", desc)
                self.assertNotIn("`", desc)

            subprocess.run([INSTALL, "user", "--claude"], env=env, check=True, capture_output=True, text=True)
            backups = os.listdir(os.path.join(home, ".claude", "skill-backups"))
            self.assertEqual(len(backups), 1)
            self.assertTrue(os.path.isfile(os.path.join(home, ".claude/skill-backups", backups[0], "agents/independent-reviewer.md")))

            # Verify --core installs only core skills (defaulting to ~/.agents/skills)
            tiered = _tiered_skills()
            home_core = os.path.join(tmp, "home-core")
            os.makedirs(home_core)
            subprocess.run([INSTALL, "user", "--core"], env=dict(os.environ, HOME=home_core), check=True, capture_output=True, text=True)
            for skill in tiered["core"]:
                self.assertTrue(os.path.isfile(os.path.join(home_core, ".agents/skills", skill, "SKILL.md")), skill)
            for skill in tiered["auxiliary"]:
                self.assertFalse(os.path.exists(os.path.join(home_core, ".agents/skills", skill)), skill)

            # Verify owned retired skills are backed up and removed without touching unrelated user skills
            home_retire = os.path.join(tmp, "home-retire")
            legacy_contents = {
                "blast-radius": "---\nname: blast-radius\n---\n\n# Blast Radius\n\n## Proof ladder\n",
                "interrogate": "---\nname: interrogate\n---\n\n# Interrogate\n\nSee `blast-radius` and `cursor/plugins`.\n",
                "custom-user-skill": "# custom-user-skill\n",
            }
            for legacy, body in legacy_contents.items():
                d = os.path.join(home_retire, ".agents/skills", legacy)
                os.makedirs(d)
                with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as fh:
                    fh.write(body)
            # --core omits stress-test so legacy auxiliary skills stay intact
            core_retire = subprocess.run(
                [INSTALL, "user", "--core"], env=dict(os.environ, HOME=home_retire), check=True, capture_output=True, text=True
            )
            self.assertNotIn("retired", core_retire.stdout)
            for legacy in ("blast-radius", "interrogate"):
                self.assertTrue(os.path.isfile(os.path.join(home_retire, ".agents/skills", legacy, "SKILL.md")), legacy)

            retire_res = subprocess.run([INSTALL, "user"], env=dict(os.environ, HOME=home_retire), check=True, capture_output=True, text=True)
            self.assertIn("retired", retire_res.stdout)
            for legacy in ("blast-radius", "interrogate"):
                self.assertFalse(os.path.exists(os.path.join(home_retire, ".agents/skills", legacy)), legacy)
            self.assertTrue(os.path.isfile(os.path.join(home_retire, ".agents/skills/stress-test/SKILL.md")))
            self.assertTrue(os.path.isfile(os.path.join(home_retire, ".agents/skills/custom-user-skill/SKILL.md")))
            retire_backups = os.listdir(os.path.join(home_retire, ".agents/skill-backups"))
            self.assertEqual(len(retire_backups), 1)
            for legacy in ("blast-radius", "interrogate"):
                self.assertTrue(os.path.isfile(os.path.join(home_retire, ".agents/skill-backups", retire_backups[0], legacy, "SKILL.md")))

            # Verify unrelated same-name user skills are left active and untouched
            home_unrelated = os.path.join(tmp, "home-unrelated")
            for legacy in ("blast-radius", "interrogate"):
                d = os.path.join(home_unrelated, ".agents/skills", legacy)
                os.makedirs(d)
                with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as fh:
                    fh.write(f"---\nname: {legacy}\n---\n\n# Third-party {legacy} tool\n")
            unrelated_res = subprocess.run(
                [INSTALL, "user"], env=dict(os.environ, HOME=home_unrelated), check=True, capture_output=True, text=True
            )
            self.assertIn("  kept ", unrelated_res.stdout)
            self.assertNotIn("  retired ", unrelated_res.stdout)
            for legacy in ("blast-radius", "interrogate"):
                self.assertTrue(os.path.isfile(os.path.join(home_unrelated, ".agents/skills", legacy, "SKILL.md")), legacy)
            self.assertFalse(os.path.exists(os.path.join(home_unrelated, ".agents/skill-backups")))

            for flag, agent_rel, backup_root, absent_dirs in (
                ("--opencode", ".config/opencode/agents/independent-reviewer.md", ".config/opencode/skill-backups", (".claude", ".codex", ".pi")),
                ("--pi", ".pi/agent/agents/independent-reviewer.md", ".pi/agent/skill-backups", (".claude", ".codex", ".config/opencode")),
            ):
                home_target = os.path.join(tmp, f"home-{flag.lstrip('-')}")
                os.makedirs(home_target)
                env_target = dict(os.environ, HOME=home_target)
                subprocess.run([INSTALL, "user", flag], env=env_target, check=True, capture_output=True, text=True)
                for skill in skills:
                    self.assertTrue(os.path.isfile(os.path.join(home_target, ".agents/skills", skill, "SKILL.md")))
                self.assertTrue(os.path.isfile(os.path.join(home_target, agent_rel)))
                for absent in absent_dirs:
                    self.assertFalse(os.path.exists(os.path.join(home_target, absent)), f"{flag} unexpectedly created {absent}")

                subprocess.run([INSTALL, "user", flag], env=env_target, check=True, capture_output=True, text=True)
                target_backups = os.listdir(os.path.join(home_target, backup_root))
                self.assertEqual(len(target_backups), 1)
                self.assertTrue(os.path.isfile(os.path.join(home_target, backup_root, target_backups[0], "agents/independent-reviewer.md")))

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
                self.assertTrue(b.startswith("20260101-000000-"), b)
                self.assertTrue(os.path.isfile(os.path.join(home, ".claude/skill-backups", b, "harden-repo/SKILL.md")))
                self.assertTrue(os.path.isfile(os.path.join(home, ".claude/skill-backups", b, "agents/independent-reviewer.md")))

    def test_project_install_preserves_existing_instructions(self):
        with tempfile.TemporaryDirectory(prefix="eg-proj-") as tmp:
            bare = os.path.join(tmp, "bare")
            os.makedirs(bare)
            subprocess.run([INSTALL, "project", bare], check=True, capture_output=True, text=True)
            self.assertTrue(os.path.isfile(os.path.join(bare, ".guidelines/core.md")))
            self.assertFalse(os.path.exists(os.path.join(bare, ".guidelines/packs")))
            for fn in ("AGENTS.md", "CLAUDE.md"):
                with open(os.path.join(bare, fn), encoding="utf-8") as fh:
                    self._assert_rendered_refs_exist(bare, fh.read())

            repo = os.path.join(tmp, "repo")
            os.makedirs(repo)
            subprocess.run([INSTALL, "project", repo, "general", "llm-training", "general"],
                           check=True, capture_output=True, text=True)
            for rel in (".guidelines/core.md", ".guidelines/packs/general.md", ".guidelines/packs/llm-training.md",
                        ".guidelines/procedures/agents/independent-reviewer.md", ".guidelines/VERSION"):
                self.assertTrue(os.path.isfile(os.path.join(repo, rel)), rel)
            with open(os.path.join(repo, ".guidelines/VERSION"), encoding="utf-8") as fh:
                ver = fh.read()
            self.assertRegex(ver, r"(?m)^source=\S+$")
            self.assertIn("packs=general llm-training\n", ver)
            self.assertNotIn("process=", ver)
            with open(os.path.join(repo, "AGENTS.md"), encoding="utf-8") as fh:
                agents = fh.read()
            with open(os.path.join(repo, "CLAUDE.md"), encoding="utf-8") as fh:
                claude = fh.read()
            self._assert_rendered_refs_exist(repo, agents)
            self._assert_rendered_refs_exist(repo, claude)
            self.assertEqual(agents.count(".guidelines/packs/general.md"), 1)
            self.assertEqual(claude.count("@.guidelines/packs/general.md"), 1)

            # Dropping a pack still referenced by active AGENTS.md/CLAUDE.md fails loud before mutating
            blocked = subprocess.run([INSTALL, "project", repo, "general"], capture_output=True, text=True)
            self.assertNotEqual(blocked.returncode, 0)
            self.assertIn("AGENTS.md references .guidelines/packs/llm-training.md", blocked.stderr)
            self.assertIn("CLAUDE.md references .guidelines/packs/llm-training.md", blocked.stderr)
            self.assertTrue(os.path.isfile(os.path.join(repo, ".guidelines/packs/llm-training.md")))
            self.assertFalse(os.path.exists(os.path.join(repo, "AGENTS.md.guidelines-template")))

            sentinel_a, sentinel_c = "# custom agents\n", "# custom claude\n"
            with open(os.path.join(repo, "AGENTS.md"), "w", encoding="utf-8") as fh:
                fh.write(sentinel_a)
            with open(os.path.join(repo, "CLAUDE.md"), "w", encoding="utf-8") as fh:
                fh.write(sentinel_c)
            ref = subprocess.run([INSTALL, "project", repo, "general"], check=True, capture_output=True, text=True)
            self.assertIn("merge the written *.guidelines-template", ref.stdout)
            self.assertFalse(os.path.exists(os.path.join(repo, ".guidelines/packs/llm-training.md")))
            with open(os.path.join(repo, "AGENTS.md"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), sentinel_a)
            with open(os.path.join(repo, "CLAUDE.md"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), sentinel_c)
            for fn in ("AGENTS.md.guidelines-template", "CLAUDE.md.guidelines-template"):
                with open(os.path.join(repo, fn), encoding="utf-8") as fh:
                    self._assert_rendered_refs_exist(repo, fh.read())

            linked = os.path.join(tmp, "linked")
            os.makedirs(linked)
            res = subprocess.run([INSTALL, "project", "--link", linked, "general", "rl-training"],
                                 check=True, capture_output=True, text=True)
            self.assertIn("llm-training", res.stderr)
            self.assertIn("local-machine paths", res.stdout)
            for fn in ("AGENTS.md", "CLAUDE.md"):
                with open(os.path.join(linked, fn), encoding="utf-8") as fh:
                    txt = fh.read()
                self._assert_rendered_refs_exist(linked, txt)
                self.assertIn(f"{ROOT}/core.md", txt)
            with open(os.path.join(linked, "AGENTS.md"), "w", encoding="utf-8") as fh:
                fh.write(sentinel_a)
            os.remove(os.path.join(linked, "CLAUDE.md"))
            relink = subprocess.run([INSTALL, "project", "--link", linked, "general"],
                                    check=True, capture_output=True, text=True)
            self.assertIn("merge the written *.guidelines-template", relink.stdout)
            self.assertIn("local-machine paths", relink.stdout)
            with open(os.path.join(linked, "AGENTS.md"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), sentinel_a)
            for fn in ("AGENTS.md.guidelines-template", "CLAUDE.md"):
                with open(os.path.join(linked, fn), encoding="utf-8") as fh:
                    self._assert_rendered_refs_exist(linked, fh.read())

    def test_project_edge_cases_cdpath_special_chars_and_dangling_symlink(self):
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
            res = subprocess.run([INSTALL, "project", "--link", linked, "general"],
                                 check=True, capture_output=True, text=True)
            self.assertIn("not referenced in --link mode", res.stdout)
            with open(os.path.join(linked, "AGENTS.md"), encoding="utf-8") as fh:
                self._assert_rendered_refs_exist(linked, fh.read())

            # Unmanaged .guidelines directory or live symlink is never overwritten
            unmanaged = os.path.join(tmp, "unmanaged")
            os.makedirs(os.path.join(unmanaged, ".guidelines"))
            note = os.path.join(unmanaged, ".guidelines", "notes.md")
            with open(note, "w", encoding="utf-8") as fh:
                fh.write("user-owned\n")
            res = subprocess.run([INSTALL, "project", unmanaged, "general"], capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("not managed by engineering-guidelines", res.stderr)
            with open(note, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "user-owned\n")
            self.assertFalse(os.path.exists(os.path.join(unmanaged, "AGENTS.md")))

            live_link_repo = os.path.join(tmp, "live-link")
            live_target = os.path.join(tmp, "external-dir")
            os.makedirs(live_link_repo)
            os.makedirs(live_target)
            with open(os.path.join(live_target, "VERSION"), "w", encoding="utf-8") as fh:
                fh.write("source=abc123\n")
            os.symlink(live_target, os.path.join(live_link_repo, ".guidelines"))
            res = subprocess.run([INSTALL, "project", live_link_repo, "general"], capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("not managed by engineering-guidelines", res.stderr)
            self.assertTrue(os.path.islink(os.path.join(live_link_repo, ".guidelines")))
            self.assertTrue(os.path.isdir(live_target))

    def test_invalid_arguments(self):
        with tempfile.TemporaryDirectory(prefix="eg-cli-") as tmp:
            help_res = subprocess.run([INSTALL, "--help"], check=True, capture_output=True, text=True)
            self.assertIn("Usage:", help_res.stdout)
            self.assertIn("general", help_res.stdout)
            bad_usage = subprocess.run([INSTALL], capture_output=True, text=True)
            self.assertEqual(bad_usage.returncode, 2)
            self.assertIn("Usage:", bad_usage.stderr)
            self.assertEqual(bad_usage.stdout, "")
            bad_pack = subprocess.run([INSTALL, "project", tmp, "nosuchpack"], capture_output=True, text=True)
            self.assertNotEqual(bad_pack.returncode, 0)
            self.assertIn("general", bad_pack.stderr)
            for bad_args in (
                ["project", "--copy", "--link", tmp, "general"],
                ["project", "--process", tmp, "general"],
                ["project", tmp, "../core"],
                ["project", tmp, "bad pack"],
                ["project", "", "general"],
            ):
                res = subprocess.run([INSTALL, *bad_args], capture_output=True, text=True)
                self.assertNotEqual(res.returncode, 0, bad_args)


if __name__ == "__main__":
    unittest.main()
