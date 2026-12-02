import hashlib
import json
import re
import unittest
from pathlib import Path

from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
BUNDLE = SKILLS / "seed-genjutsu"
RETIRED = (
    "seedance-object-swap", "seedance-motion-recast", "seedance-restyle",
    "seedance-vfx-prompt", "seedance-vfx-pipeline", "source-subject-map",
)
MODES = (
    "object-swap", "motion-recast", "restyle", "vfx-edit", "execution",
    "source-analysis",
)
BASELINE = "26116107cd3e54c2482da5b488df60218e3aadd4"
RETIRED_HASHES = {
    "seedance-object-swap": "f39b630874956453ca36a1b1e0d8de6b7223a4f4c8b48a8467dc14edb49f188d",
    "seedance-motion-recast": "bddfc83b57e882ee2a14bb8f1cfa4732123d76c775354ecfd09630299797d0c4",
    "seedance-restyle": "cfc1be2e766c09735f484fe196fbf5e4f3772b9375d286010a6770ff7809a00f",
    "seedance-vfx-prompt": "1df0d1b8c1715f33e40aefc5f53dedbe6d7bf9d43f2e325b6d7e7ac1265c15a6",
    "seedance-vfx-pipeline": "5eb82d708371ac8fa30359f5b77e548777404938423c475789cf0830accc6f3b",
    "source-subject-map": "e7a3f832aaee54cb0752cf45324192b88080e9e1bf9da7d036c3be06aa7b06e9",
}


class SeedGenjutsuConsolidationTests(unittest.TestCase):
    def test_single_entrypoint_alias_and_interface_replace_six_registrations(self):
        self.assertTrue((BUNDLE / "SKILL.md").is_file())
        alias = ROOT / ".claude/skills/seed-genjutsu"
        self.assertTrue(alias.is_symlink())
        self.assertEqual(alias.resolve(), BUNDLE.resolve())
        for name in RETIRED:
            with self.subTest(skill=name):
                self.assertFalse((SKILLS / name).exists())
                self.assertFalse((ROOT / ".claude/skills" / name).is_symlink())
                self.assertFalse((ROOT / ".claude/skills" / name).exists())
        self.assertEqual(list(BUNDLE.rglob("openai.yaml")),
                         [BUNDLE / "agents/openai.yaml"])
        interface = YAML(typ="safe").load(
            (BUNDLE / "agents/openai.yaml").read_text()
        )["interface"]
        self.assertIn("$seed-genjutsu", interface["default_prompt"])

    def test_active_callers_and_metadata_have_no_retired_routes(self):
        paths = [ROOT / "AGENTS.md", ROOT / "README.md"]
        paths.extend(path for path in (ROOT / ".agents").rglob("*")
                     if path.is_file() and path.suffix in {".md", ".json", ".yaml", ".py"})
        offenders = [
            str(path.relative_to(ROOT)) for path in paths
            if any(name in path.read_text() for name in RETIRED)
        ]
        self.assertEqual(offenders, [])
        for relative in ("skills-lock.json", ".agents/catalog/skills.json"):
            names = json.loads((ROOT / relative).read_text())["skills"]
            self.assertIn("seed-genjutsu", names)
            self.assertTrue(set(RETIRED).isdisjoint(names))
        lock = json.loads((ROOT / "skills-lock.json").read_text())["skills"]
        active = {
            name: {key: value for key, value in entry.items()
                   if key != "historicalSources"}
            for name, entry in lock.items()
        }
        self.assertFalse(any(name in json.dumps(active) for name in RETIRED))
        readme = (ROOT / "README.md").read_text()
        self.assertEqual(readme.count("| **seed-genjutsu** |"), 1)
        self.assertIn(f"**{len(list(SKILLS.glob('*/SKILL.md')))} skills**", readme)

    def test_lock_retains_exact_retired_source_records_without_active_aliases(self):
        lock = json.loads((ROOT / "skills-lock.json").read_text())["skills"]
        history = lock["seed-genjutsu"].get("historicalSources")
        self.assertIsInstance(history, dict)
        self.assertEqual(history["baselineCommit"], BASELINE)
        self.assertEqual(set(history["skills"]), set(RETIRED))
        for name, expected_hash in RETIRED_HASHES.items():
            with self.subTest(source=name):
                self.assertEqual(history["skills"][name], {
                    "source": "./local",
                    "sourceType": "local",
                    "skillPath": f".agents/skills/{name}/SKILL.md",
                    "computedHash": expected_hash,
                })
                self.assertNotIn(name, lock)

    def test_compact_entrypoint_routes_to_all_mode_guides(self):
        text = (BUNDLE / "SKILL.md").read_text()
        self.assertLess(len(text.splitlines()), 200)
        self.assertIn("orchestrator", text.lower())
        for mode in MODES:
            with self.subTest(mode=mode):
                self.assertIn(f"(references/{mode}.md)", text)
                self.assertTrue((BUNDLE / f"references/{mode}.md").is_file())
        self.assertEqual(len(list((BUNDLE / "references").glob("*.md"))), 34)
        self.assertTrue((BUNDLE / "references/scene-image.md").is_file())

    def test_worked_examples_are_byte_preserved_behind_optional_same_directory_links(self):
        examples = (
            ("restyle-grammar.md", "restyle-example.md",
             "Hypothetical example: product demo to claymation",
             "2a0b08c97ab528cd0680635ad3ce1a6705de6d004f26c63c11892bb0e6d75a39"),
            ("recast-grammar.md", "recast-example.md",
             "Worked example: two dancers, new cast, new location",
             "f1522ff11462f4247feff12915b40fbc1d6ba6143ef4d07e43ff0a6e6a6db89b"),
            ("swap-templates.md", "swap-example.md",
             "Worked example: hand-held can to product",
             "e7d8126dde4a56cfc1e3694a74ddeef486bb26a9c7c29d451f349d8b9afbbece"),
        )
        for source, target, heading, digest in examples:
            with self.subTest(source=source):
                source_path = BUNDLE / "references" / source
                target_path = source_path.with_name(target)
                payload = target_path.read_bytes()
                self.assertEqual(hashlib.sha256(payload).hexdigest(), digest)
                self.assertTrue(payload.startswith(f"## {heading}\n\n".encode()))
                text = source_path.read_text()
                anchor = re.sub(r"[^a-z0-9 -]", "", heading.lower()).replace(" ", "-")
                self.assertIn(f"(#{anchor})", text)
                body = text.split(f"## {heading}\n\n", 1)[1]
                self.assertEqual(
                    body,
                    f"Optional: read the [worked example]({target}) only when a complete\n"
                    "example is needed; it is not required for ordinary prompt assembly.\n",
                )
                callers = [
                    path for path in BUNDLE.rglob("*.md")
                    if f"]({target})" in path.read_text()
                    or f"](references/{target})" in path.read_text()
                ]
                self.assertEqual(callers, [source_path])

    def test_analysis_and_prompt_only_do_not_acquire_execution_side_effects(self):
        text = " ".join((BUNDLE / "SKILL.md").read_text().lower().split())
        for phrase in (
            "analysis-only", "prompt-only", "no upload", "no generation",
            "no production state", "no task registration", "no studio",
            "only when needed", "words-only", "unresolved", "no pixel",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        analysis = (BUNDLE / "references/source-analysis.md").read_text().lower()
        self.assertIn("local", analysis)
        self.assertIn("explicit", analysis)
        self.assertIn("blocked", analysis)
        self.assertIn("observable descriptors", analysis)

    def test_execution_requires_current_capabilities_and_independent_gates(self):
        text = " ".join((BUNDLE / "SKILL.md").read_text().lower().split())
        for phrase in (
            "selected exact model", "operation", "transport", "schema",
            "generation authorization", "review_mode", "approval_mode",
            "prepare_request.py --register", "submission_unknown",
            "draft: true", "audio tails", "provider", "direct",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        for mode in ("object-swap", "motion-recast", "restyle", "vfx-edit"):
            guide = (BUNDLE / f"references/{mode}.md").read_text()
            self.assertIn("execution.md", guide)

    def test_evals_preserve_all_former_ids_assertions_and_distinct_modes(self):
        data = json.loads((BUNDLE / "evals/evals.json").read_text())
        self.assertEqual(data["skill_name"], "seed-genjutsu")
        cases = {case["id"]: case for case in data["evals"]}
        self.assertEqual(len(cases), len(data["evals"]))
        original_ids = {
            "object-swap": range(1, 7),
            "motion-recast": [*range(1, 6), *range(101, 109)],
            "restyle": range(1, 7),
            "execution": range(1, 4),
            "source-analysis": range(1, 5),
        }
        for mode, identifiers in original_ids.items():
            for identifier in identifiers:
                with self.subTest(mode=mode, identifier=identifier):
                    case = cases[f"{mode}-{identifier}"]
                    self.assertTrue(case["prompt"].strip())
                    self.assertTrue(case["expected_output"].strip())
                    self.assertGreaterEqual(
                        len(case.get("assertions", case.get("expectations", []))), 3
                    )
        self.assertTrue(any(identifier.startswith("vfx-edit-") for identifier in cases))
        self.assertTrue(all(
            any(identifier.startswith(mode + "-") for mode in MODES)
            or cases[identifier].get("category") in {"scene-image", "visual-reference"}
            for identifier in cases
        ))

    def test_stable_rules_have_focused_owners_and_review_provenance(self):
        rules = json.loads((ROOT / ".agents/contracts/rules.json").read_text())["rules"]
        by_id = {rule["id"]: rule for rule in rules}
        provenance = json.loads(
            (SKILLS / "prompt-review/references/rule-provenance.json").read_text()
        )
        for identifier, mode in (
            ("swap.residual_original", "object-swap"),
            ("swap.timeline_inheritance", "object-swap"),
            ("restyle.content_preserved", "restyle"),
            ("restyle.style_reference_only", "restyle"),
        ):
            with self.subTest(rule=identifier):
                self.assertEqual(
                    by_id[identifier]["owner_path"],
                    f".agents/skills/seed-genjutsu/references/{mode}.md",
                )
                self.assertIn(identifier, provenance["rule_ids"])

    def test_separate_capabilities_remain_installed(self):
        for name in (
            "seedream-character-sheet", "seedance-virtual-portrait",
            "template-factory", "seedance-prompt",
        ):
            with self.subTest(skill=name):
                self.assertTrue((SKILLS / name / "SKILL.md").is_file())
                self.assertTrue((ROOT / ".claude/skills" / name).is_symlink())

    def test_internal_mode_routes_are_links_not_recursive_skill_calls(self):
        invocation = re.compile(
            r"\b(?:load|invoke|call|delegate to|run)\s+(?:the\s+)?"
            r"`(?:seed-genjutsu|seedance-[a-z0-9-]+|seedream-[a-z0-9-]+)`",
            re.IGNORECASE,
        )
        for path in BUNDLE.rglob("*.md"):
            with self.subTest(reference=path.name):
                text = path.read_text()
                self.assertNotRegex(text, invocation)
                self.assertNotRegex(text, r"`seed-genjutsu`(?:,\s*| and )`seed-genjutsu`")
                for relative in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
                    if "://" not in relative:
                        self.assertTrue((path.parent / relative).is_file(), relative)

    def test_subject_map_dispositions_belong_to_transformation_consumers(self):
        text = (BUNDLE / "references/manifest-format.md").read_text()
        self.assertIn("source-analysis mode never writes", text)
        self.assertNotIn("This skill never writes", text)
        for mode in ("motion-recast", "recast-and-variants"):
            text = (BUNDLE / f"references/{mode}.md").read_text()
            self.assertIn("disposition", text.lower())

    def test_entrypoint_keeps_marketing_and_direct_input_boundaries(self):
        text = " ".join((BUNDLE / "SKILL.md").read_text().lower().split())
        for phrase in (
            "campaign pins", "exact copy", "claims", "product identity",
            "disclosure/localization decisions", "supplied real-person",
            "supported roles", "provider manages", "native audio unchanged",
            "do not automatically switch", "required human",
        ):
            with self.subTest(boundary=phrase):
                self.assertIn(phrase, text)
        policy = (ROOT / "AGENTS.md").read_text()
        for phrase in (
            "L3 to L5", "ad.disclosure_recorded", "localize.native_review",
            "library.pin_current",
        ):
            with self.subTest(marketing_gate=phrase):
                self.assertIn(phrase, policy)


if __name__ == "__main__":
    unittest.main()
