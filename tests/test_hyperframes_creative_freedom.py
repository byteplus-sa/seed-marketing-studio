import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/hyperframes"


def normalized(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split()).lower()


class HyperframesCreativeFreedomTests(unittest.TestCase):
    def test_house_choices_do_not_override_brief_or_require_decoration(self):
        text = normalized(SKILL / "references/workspace-overlay.md")
        for phrase in (
            "tech, cinema, finance → dark",
            "one accent hue. same background across all scenes",
            "2-5 per scene",
            "a scene with 1 decorative is under-dressed",
            "all decoratives should have slow ambient",
        ):
            self.assertNotIn(phrase, text)
        for concept in ("brief", "optional", "sparse", "stillness", "brand"):
            self.assertIn(concept, text)

    def test_composition_and_motion_have_no_universal_aesthetic_quotas(self):
        for name in ("look.md", "motion.md", "spec.md"):
            with self.subTest(reference=name):
                text = normalized(SKILL / "references" / name)
                self.assertTrue(text.startswith("**workspace override:**"))
                self.assertIn("workspace-overlay.md", text)
                self.assertIn("brief-led choices", text)
                self.assertIn("override conflicting upstream recipes", text)
        policy = normalized(SKILL / "references/workspace-overlay.md")
        for phrase in ("stillness", "no minimum", "no universal hard-cut quota"):
            self.assertIn(phrase, policy)

    def test_expansion_and_beats_do_not_require_enrichment_or_motion(self):
        for name in ("story.md", "spec.md"):
            text = normalized(SKILL / "references" / name)
            self.assertTrue(text.startswith("**workspace override:**"))
            self.assertIn("workspace-overlay.md", text)
        policy = normalized(SKILL / "references/workspace-overlay.md")
        self.assertIn("a settled brief needs no forced alternatives or enrichment", policy)
        self.assertIn("do not invent new scenes, copy or assets", policy)

    def test_expansion_and_beats_preserve_intent_and_technical_safeguards(self):
        text = normalized(SKILL / "references/workspace-overlay.md")
        for concept in (
            "brief", "optional", "sparse", "stillness", "source scope",
            "locked brand", "readability", "seekable", "no minimum",
            "review and approval modes", "explicit user scope",
        ):
            with self.subTest(concept=concept):
                self.assertIn(concept, text)

    def test_brand_locks_and_seekable_runtime_safeguards_remain(self):
        text = normalized(SKILL / "references/workspace-overlay.md")
        self.assertIn("font families and weights match", text)
        self.assertIn("no substitutions", text)
        self.assertNotIn("no per-scene color invention", text)
        look = normalized(SKILL / "references/look.md")
        self.assertIn("frontmatter is normative", look)
        self.assertIn("quote hex values, families and weights exactly", look)
        for concept in (
            "never overlap conflicting transform tweens",
            "no iframes for captured content",
            "seekable",
            "hyperframes alone controls `.clip` lifecycle",
        ):
            self.assertIn(concept, text)

    def test_local_overlay_is_discoverable_before_house_references(self):
        text = normalized(SKILL / "SKILL.md")
        self.assertLess(text.index("workspace-overlay.md"), text.index("# hyperframes"))
        policy = normalized(SKILL / "references/workspace-overlay.md")
        self.assertIn("re-vendoring", policy)
        self.assertIn("not acceptance gates", policy)

    def test_behavior_fixtures_cover_freedom_locks_and_missing_input(self):
        path = ROOT / "tests/fixtures/hyperframes_creative_freedom.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["status"], "not_run")
        self.assertEqual(data["skill_name"], "hyperframes")
        cases = data["evals"]
        required = {
            "sparse_title", "maximalist", "bright_technology", "dark_food",
            "brand_locked", "missing_spec", "palette_transition", "still_multiscene",
        }
        self.assertEqual(required, {case["id"] for case in cases})
        for case in cases:
            self.assertTrue(case["prompt"].strip())
            self.assertGreaterEqual(len(case["expectations"]), 3)
            self.assertNotIn("observed_result", case)


if __name__ == "__main__":
    unittest.main()
