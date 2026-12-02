import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / ".agents/skills/seed-genjutsu"
GUIDE = BUNDLE / "references/scene-image.md"
CONTRACTS = {
    "Policy": (
        r"character-class object swaps only",
        r"absent.{0,80}default-on",
        r"explicit user off wins",
        r"invalid.{0,80}unresolved",
        r"outfit.{0,100}product.{0,100}prop.{0,100}location",
        r"location swaps and vfx.{0,80}unchanged",
        r"restyle.{0,80}motion transfer.{0,80}visual-reference.md",
        r"default-on is not authorization",
        r"existing authorized production scope",
        r"no-image-generation limits",
        r"do not require another per-stage approval",
    ),
    "Inputs And Lineage": (
        r"image1.{0,100}approved individual character view",
        r"image2.{0,100}actual unmodified source frame",
        r"measured timestamp", r"source_sha256", r"frame_sha256",
        r"frame_index", r"pts", r"time_base",
        r"board-origin crops.{0,100}forbidden",
        r"ambiguity.{0,100}blocks",
        r"face-only.{0,120}unresolved",
    ),
    "Capability Gate": (
        r"dola-seedream-5-5-261028",
        r"both.{0,100}full simultaneous.{0,100}combination",
        r"before.{0,80}dependent assets",
        r"exact model.{0,80}operation.{0,80}transport.{0,80}schema",
        r"two ordered images", r"one original video plus two images",
        r"all.{0,80}images",
        r"native draft.{0,80}promotion",
        r"unknown support.{0,80}unresolved",
        r"no silent downgrade.{0,100}omission",
        r"no sam.{0,80}acr.{0,80}kyc.{0,80}account.{0,80}prechecks",
        r"preserve.{0,80}explicit conflicting image-model pin.{0,80}ask",
        r"opaque.{0,100}source ratio.{0,100}2k-scale",
        r"supported tool settings",
    ),
    "Still Prompt": (
        r"exactly one still",
        r"image1.{0,120}identity",
        r"image2.{0,120}original scene",
        r"camera.{0,100}placement.{0,100}pose.{0,100}contacts.{0,100}occlusions",
        r"target body proportions and clothing win",
        r"keep source clothing",
        r"single full-scene image.{0,80}not a board",
        r"brands.{0,100}literal copy.{0,100}claims",
        r"uniform overall scale",
        r"joint positions and the outer.{0,40}outline may differ",
        r"do not stretch limbs.{0,100}copy source anatomy",
    ),
    "Downstream Authority": (
        r"@video1.{0,150}sole editing master.{0,100}motion.{0,100}camera.{0,100}timing",
        r"@image1.{0,120}identity",
        r"@image2.{0,120}scene appearance only",
        r"never.{0,100}first_frame.{0,100}mask.{0,100}editing master",
        r"source frame.{0,120}not.{0,80}downstream @image2",
        r"audio.{0,80}unchanged",
    ),
    "Writing-Only Handoff": (
        r"prompt-only.{0,100}two prompt blocks",
        r"pending scene slot",
        r"@image2: pending selected scene still",
        r"no uploads.{0,100}extraction.{0,100}generation.{0,100}registration",
        r"analysis-only.{0,100}no image prompt",
    ),
    "Production And Selection": (
        r"orchestrator.{0,100}authorization.{0,100}registration",
        r"review_mode.{0,80}approval_mode.{0,80}independently",
        r"default.{0,100}one.{0,100}strict.{0,100}three",
        r"prepare_request.py --register.{0,100}before.{0,100}submission",
        r"persist_output: true",
        r"provider success.{0,100}review.{0,100}not.{0,80}approved",
        r"approve_for_me.{0,100}agent decision",
        r"ask_for_approval.{0,100}wait",
        r"rebind.{0,100}after selection",
        r"draft_task_id.{0,100}unchanged",
        r"submission_unknown.{0,100}reconcile",
        r"variants.{0,100}review_candidate_<stem>.json",
        r"separate.{0,80}element_id.{0,80}original.{0,80}nonempty",
        r"do not rename the shot",
        r"do not silently sanitize.{0,80}missing/invalid",
        r"original shot id.{0,80}shot-manifest.{0,80}mode.{0,80}immutable",
        r"check collisions before any write",
        r"missing or conflicting association.{0,80}stop.{0,80}distinct unused",
        r"never overwrite.{0,80}rewrite historical lineage",
        r"elements/<element-id>/element.md",
        r"lock-element <project> <element-id> --decision",
    ),
    "Reuse And Invalidation": (
        r"reuse.{0,100}matching selected scene",
        r"source.{0,120}frame.{0,120}timestamp.{0,120}character",
        r"prompt.{0,100}parameters.{0,100}roles",
        r"changes invalidate.{0,100}decisions",
        r"upstream_sha256",
        r"immutable.{0,80}lineage_v<nn>.md",
        r"do not include.{0,80}own mutable.{0,80}element.md",
        r"retain history",
    ),
}


def contract_errors(document: object) -> list[str]:
    if not isinstance(document, str) or not document.strip():
        return ["missing scene-image contract"]
    errors = []
    for heading, patterns in CONTRACTS.items():
        sections = re.findall(
            rf"(?ms)^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", document,
        )
        if len(sections) != 1:
            errors.append(heading)
            continue
        text = " ".join(sections[0].lower().split())
        if any(re.search(pattern, text) is None for pattern in patterns):
            errors.append(heading)
    return errors


class SeedGenjutsuSceneImageTests(unittest.TestCase):
    def test_scene_contract_covers_enabled_optout_blocked_and_production_paths(self):
        self.assertTrue(GUIDE.is_file())
        self.assertEqual(contract_errors(GUIDE.read_text()), [])

    def test_empty_invalid_and_duplicate_sections_fail_closed(self):
        for document in (None, {}, [], "", " ", "## Policy\nscene_image: on"):
            with self.subTest(document=document):
                self.assertTrue(contract_errors(document))
        self.assertTrue(GUIDE.is_file())
        self.assertIn("Policy", contract_errors(GUIDE.read_text() + "\n## Policy\n"))

    def test_removing_each_safety_branch_is_detected(self):
        self.assertTrue(GUIDE.is_file())
        document = GUIDE.read_text()
        self.assertEqual(contract_errors(document), [])
        for heading, patterns in CONTRACTS.items():
            section_pattern = rf"(?ms)(^## {re.escape(heading)}\n)(.*?)(?=^## |\Z)"
            section = re.search(section_pattern, document).group(2)
            normalized = " ".join(section.lower().split())
            for pattern in patterns:
                with self.subTest(heading=heading, pattern=pattern):
                    changed, count = re.subn(pattern, "", normalized)
                    self.assertGreater(count, 0)
                    mutated = re.sub(
                        section_pattern,
                        lambda match, text=changed: match.group(1) + text + "\n",
                        document, count=1,
                    )
                    self.assertIn(heading, contract_errors(mutated))

    def test_entrypoint_execution_and_callers_discover_character_branch(self):
        for relative in (
            "SKILL.md", "references/object-swap.md", "references/swap-contract.md",
            "references/swap-templates.md", "references/swap-qa.md",
            "references/execution.md", "references/submission.md",
            "references/delivery-and-manifest.md", "references/recast-and-variants.md",
        ):
            with self.subTest(relative=relative):
                self.assertIn("scene-image.md", (BUNDLE / relative).read_text())
        for relative in (
            "AGENTS.md", ".agents/contracts/routing.md",
            ".agents/contracts/video-to-video-inputs.md",
            ".agents/skills/template-factory/SKILL.md",
            ".agents/skills/seedance-prompt/references/video-editing.md",
            ".agents/skills/prompt-review/references/checklist-seedance-edits.md",
        ):
            with self.subTest(relative=relative):
                self.assertIn("scene-image.md", (ROOT / relative).read_text())
        entry = (BUNDLE / "SKILL.md").read_text().lower()
        self.assertIn("default-on", entry)
        self.assertIn("character-class", entry)
        self.assertIn("orchestrator", entry)
        interface = (BUNDLE / "agents/openai.yaml").read_text()
        self.assertIn("default-on", interface)
        self.assertIn("explicit off", interface.lower())
        catalog = json.loads((ROOT / ".agents/catalog/skills.json").read_text())
        self.assertEqual(catalog["skills"]["seed-genjutsu"]["kind"], "orchestrator")
        self.assertIn("default-on", catalog["skills"]["seed-genjutsu"]["readme_summary"])

    def test_enabled_template_does_not_confuse_scene_with_second_character_view(self):
        text = (BUNDLE / "references/swap-templates.md").read_text()
        character = text.split("## Character swap\n", 1)[1].split(
            "\n## Prop or object swap", 1,
        )[0]
        self.assertIn("### Scene image on (default)", character)
        enabled, disabled = character.split("### Scene image off (explicit)", 1)
        for phrase in (
            "@Video1 is the sole editing master",
            "@Image1 defines", "@Image2 defines only scene appearance",
            "first_frame", "mask", "body proportions", "literal copy", "claims",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, enabled)
        self.assertNotIn("@Image 2 (full", enabled)
        self.assertIn("@Image 2 (full", disabled)
        self.assertIn("keep source clothing", character.lower())

    def test_evals_are_append_only_and_cover_portable_offline_scene_scenarios(self):
        cases = json.loads((BUNDLE / "evals/evals.json").read_text())["evals"]
        original = [
            case for case in cases
            if case.get("category") not in {"scene-image", "visual-reference"}
        ]
        serialized = json.dumps(
            original, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
        ) + "\n"
        self.assertEqual(
            hashlib.sha256(serialized.encode()).hexdigest(),
            "200d9224dafe098e88e2416a76def3b49b415bd6f5037d95fc7829a68cf87e0b",
        )
        selected = [case for case in cases if case.get("category") == "scene-image"]
        self.assertTrue({
            "enabled", "optout", "ambiguity", "unsupported", "missing",
            "modelpin", "noncharacter", "reuse", "production", "boards", "analysis",
        } <= {case.get("scenario") for case in selected})
        self.assertEqual(len({case["id"] for case in cases}), len(cases))
        for case in selected:
            with self.subTest(case=case["id"]):
                self.assertEqual(case["files"], [])
                self.assertTrue(case["prompt"].strip())
                self.assertTrue(case["expected_output"].strip())
                self.assertGreaterEqual(len(case["assertions"]), 3)
                self.assertIn("no media or generation", " ".join(case["assertions"]).lower())
                self.assertNotRegex(json.dumps(case), r"https?://|file://|/Users/|/home/")


if __name__ == "__main__":
    unittest.main()
