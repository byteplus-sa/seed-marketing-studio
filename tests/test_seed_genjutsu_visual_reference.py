import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / ".agents/skills/seed-genjutsu"
GUIDE = BUNDLE / "references/visual-reference.md"
CONTRACTS = {
    "Policy": (
        r"restyle.{0,80}motion.{0,80}default-on",
        r"absent.{0,80}scene_image: on",
        r"explicit off.{0,80}words-only.{0,80}no-image-generation.{0,80}wins",
        r"missing user image.{0,80}not.{0,80}opt-out",
        r"invalid.{0,80}pending",
        r"character.{0,100}scene-image.md",
        r"other swap classes.{0,80}vfx.{0,80}unchanged",
    ),
    "Inputs And Authority": (
        r"image1.{0,100}actual.{0,80}source frame",
        r"optional image2\+.{0,100}style.{0,100}identity.{0,100}scene",
        r"measured timestamp", r"source_sha256", r"frame_sha256",
        r"frame_index", r"pts", r"time_base", r"full.frame",
        r"restyle.{0,120}same people.{0,80}place.{0,80}layout",
        r"style refs.{0,100}only.{0,80}medium",
        r"motion.{0,100}explicit.{0,100}mapping",
        r"target anatomy.{0,80}wardrobe.{0,80}donor",
        r"contacts.{0,80}coherent",
        r"no supplied images.{0,100}approved brief.{0,100}target",
        r"never invent.{0,100}ambiguous.{0,100}canon.{0,100}brand",
        r"board-origin.{0,80}forbidden",
    ),
    "Capability Gate": (
        r"dola-seedream-5-5-261028",
        r"preserve explicit image.{0,80}video pins",
        r"conflict.{0,80}ask",
        r"both complete combinations.{0,100}before dependent assets",
        r"frame-only image synthesis",
        r"original video.{0,100}n\+1 images",
        r"model.{0,80}operation.{0,80}transport.{0,80}schema",
        r"unknown.{0,80}unsupported.{0,80}unavailable.{0,80}pending",
        r"no silent downgrade",
        r"no sam.{0,80}acr.{0,80}prechecks",
    ),
    "Downstream Binding": (
        r"supplied refs.{0,80}image1\.\.n",
        r"selected generated image.{0,80}imagen\+1",
        r"image1 if none",
        r"raw source frame.{0,80}not added downstream",
        r"original video.{0,80}motion.{0,80}camera.{0,80}timing",
        r"never.{0,100}first_frame.{0,80}master.{0,80}mask.{0,80}motion authority",
        r"no donor identity.{0,80}scenery carryover.{0,80}replaced",
        r"selected.{0,80}output hash",
    ),
    "Scope And Lifecycle": (
        r"production.{0,100}announces.{0,80}prep",
        r"existing authorization",
        r"prompt-only.{0,80}two prompts.{0,80}pending",
        r"analysis.{0,80}no image prompt",
        r"scene-image.md#production-and-selection",
        r"prepare_request.py --register",
        r"immutable.{0,80}upstream_sha256",
        r"mutable.{0,80}element.md.{0,80}self.invalidat",
        r"submission_unknown.{0,80}reconcile",
        r"default.{0,80}one.{0,80}strict.{0,80}three",
        r"native.{0,80}draft.{0,80}unchanged",
        r"claims.{0,80}copy.{0,80}campaign pins.{0,80}disclosure",
        r"native human signoff.{0,80}access.{0,80}preferences.{0,80}independent",
        r"no.{0,80}audio mux",
        r"separate.{0,80}element_id.{0,80}original.{0,80}nonempty",
        r"do not rename the shot",
        r"do not silently sanitize.{0,80}missing/invalid",
        r"original shot id.{0,80}shot-manifest.{0,80}mode.{0,80}immutable",
        r"check collisions before any write",
        r"restyle versus motion-recast sharing the suffix",
        r"missing or conflicting association.{0,80}stop.{0,80}distinct unused",
        r"never overwrite.{0,80}rewrite historical lineage",
        r"elements/<element-id>/element.md",
        r"lock-element <project> <element-id> --decision",
    ),
    "Reuse And Invalidation": (
        r"mode.{0,80}source/frame.{0,80}brief.{0,80}refs.{0,80}roles",
        r"prompt.{0,80}params.{0,80}model/operation/transport/schema",
        r"output hash/selection",
        r"changes invalidate.{0,80}reviews.{0,80}requests.{0,80}draft promotion",
        r"retain.{0,80}history",
    ),
}


def contract_errors(document: object) -> list[str]:
    if not isinstance(document, str) or not document.strip():
        return ["missing visual-reference contract"]
    errors = []
    for heading, patterns in CONTRACTS.items():
        sections = re.findall(
            rf"(?ms)^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", document,
        )
        if len(sections) != 1:
            errors.append(heading)
            continue
        normalized = " ".join(sections[0].lower().split())
        if any(re.search(pattern, normalized) is None for pattern in patterns):
            errors.append(heading)
    return errors


class SeedGenjutsuVisualReferenceTests(unittest.TestCase):
    def test_visual_contract_covers_both_modes_and_failure_paths(self):
        self.assertTrue(GUIDE.is_file())
        self.assertEqual(contract_errors(GUIDE.read_text()), [])

    def test_empty_invalid_and_duplicate_contracts_fail_closed(self):
        for document in (None, {}, [], "", " ", "## Policy\nscene_image: on"):
            with self.subTest(document=document):
                self.assertTrue(contract_errors(document))
        self.assertTrue(GUIDE.is_file())
        self.assertIn("Policy", contract_errors(GUIDE.read_text() + "\n## Policy\n"))

    def test_each_required_safety_clause_is_checked(self):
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

    def test_callers_discover_visual_branch_without_stale_mode_exclusions(self):
        for relative in (
            "SKILL.md", "references/restyle.md", "references/motion-recast.md",
            "references/restyle-grammar.md", "references/recast-grammar.md",
            "references/restyle-qa.md", "references/guards-and-failures.md",
            "references/execution.md", "references/submission.md",
            "references/delivery-and-manifest.md", "references/recast-and-variants.md",
        ):
            with self.subTest(relative=relative):
                self.assertIn("visual-reference.md", (BUNDLE / relative).read_text())
        for relative in (
            "AGENTS.md", ".agents/contracts/routing.md",
            ".agents/contracts/video-to-video-inputs.md",
            ".agents/skills/template-factory/SKILL.md",
            ".agents/skills/seedance-prompt/references/video-editing.md",
            ".agents/skills/prompt-review/references/checklist-seedance-edits.md",
        ):
            with self.subTest(relative=relative):
                self.assertIn("visual-reference.md", (ROOT / relative).read_text())
        for path in BUNDLE.rglob("*.md"):
            normalized = " ".join(path.read_text().lower().split())
            self.assertNotRegex(
                normalized,
                r"(?:other modes|recast, restyle and vfx|motion-recast, restyle and vfx)"
                r".{0,40}(?:remain|are|stay) unchanged",
                path.name,
            )

    def test_image_and_video_templates_do_not_transfer_still_motion(self):
        self.assertTrue(GUIDE.is_file())
        text = GUIDE.read_text()
        for phrase in (
            "### Restyle still", "### Motion transfer still",
            "### Video role block", "Image1 is the actual source frame",
            "@Image <N+1>", "No supplied refs: @Image1",
            "Target anatomy and wardrobe win over donor silhouette",
            "The still supplies appearance only",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_metadata_and_append_only_evals_cover_extended_policy(self):
        catalog = json.loads((ROOT / ".agents/catalog/skills.json").read_text())
        summary = catalog["skills"]["seed-genjutsu"]["readme_summary"].lower()
        self.assertIn("restyle", summary)
        self.assertIn("motion", summary)
        interface = (BUNDLE / "agents/openai.yaml").read_text().lower()
        self.assertIn("default-on", interface)
        self.assertIn("frame-first", interface)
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
        selected = [case for case in cases if case.get("category") == "visual-reference"]
        historical = [case for case in cases if case.get("category") != "visual-reference"]
        serialized_history = json.dumps(
            historical, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
        ) + "\n"
        self.assertEqual(
            hashlib.sha256(serialized_history.encode()).hexdigest(),
            "9d35034b94d9956ff0191012b588c52b79703017da7f9e79cf6684cb1499447b",
        )
        self.assertTrue({
            "restyle", "motion", "frame-only", "optout", "ambiguity", "unsupported",
            "missing", "modelpin", "reuse", "production", "boards", "analysis",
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
