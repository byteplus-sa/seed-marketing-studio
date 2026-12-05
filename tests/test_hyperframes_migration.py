import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents/skills"
RETAINED = {"hyperframes", "hyperframes-cli", "hyperframes-registry"}
RETIRED = {
    f"hyperframes-{domain}"
    for domain in ("core", "animation", "keyframes", "creative", "studio", "audio")
}
UPSTREAM_HASHES = {
    "hyperframes": "bb68ab14f214cf53a3c863863b7aca90d662417094a1180a33b6976cdf3c4506",
    "hyperframes-cli": "a1c6605f1eac6e0145082024543ea232de29ef3de9c6219d678236412dffdef7",
    "hyperframes-registry": "dc17b1d44ad2cf992e5ab7e3edb83ce0d7ad847ebc660ec513b0c40e660abf09",
}


def normalized(path):
    return " ".join(path.read_text().split()).lower()


class HyperframesMigrationTests(unittest.TestCase):
    def test_readme_skill_count_matches_the_shipped_catalog(self):
        catalog = json.loads((ROOT / ".agents/catalog/skills.json").read_text())["skills"]
        readme = (ROOT / "README.md").read_text()
        self.assertIn(f"The workspace ships **{len(catalog)} skills** locally.", readme)

    def test_only_consolidated_entrypoints_and_resolving_aliases_remain(self):
        self.assertEqual(
            {path.parent.name for path in SKILLS.glob("hyperframes*/SKILL.md")},
            RETAINED,
        )
        for name in RETAINED:
            with self.subTest(skill=name):
                alias = ROOT / ".claude/skills" / name
                self.assertTrue(alias.is_symlink())
                self.assertEqual(alias.resolve(), SKILLS / name)
        for name in RETIRED | {"media-use"}:
            with self.subTest(retired=name):
                self.assertFalse((SKILLS / name).exists())
                alias = ROOT / ".claude/skills" / name
                self.assertFalse(alias.exists() or alias.is_symlink())

    def test_catalog_and_lock_preserve_upstream_hash_semantics(self):
        catalog = json.loads((ROOT / ".agents/catalog/skills.json").read_text())["skills"]
        lock = json.loads((ROOT / "skills-lock.json").read_text())["skills"]
        integrity = json.loads((ROOT / ".agents/catalog/integrity.json").read_text())["files"]
        for name, expected in UPSTREAM_HASHES.items():
            with self.subTest(skill=name):
                self.assertEqual(catalog[name]["source_revision"], "v0.10.15")
                self.assertEqual(catalog[name]["upstream_hash"], expected)
                self.assertEqual(lock[name]["computedHash"], expected)
                self.assertEqual(lock[name]["sourceType"], "github")
                path = SKILLS / name / "SKILL.md"
                installed = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(integrity[str(path.relative_to(ROOT))], installed)
                self.assertNotEqual(installed, expected)
        self.assertFalse(RETIRED & set(catalog))
        self.assertFalse(RETIRED & set(lock))

    def test_callers_use_consolidated_references(self):
        callers = (
            ROOT / ".agents/contracts/production-policy.md",
            ROOT / ".agents/contracts/routing.md",
            SKILLS / "ad-motion-graphics/SKILL.md",
            SKILLS / "film-production/SKILL.md",
            ROOT / "README.md",
        )
        for path in callers:
            text = path.read_text()
            for name in RETIRED:
                with self.subTest(path=path.name, retired=name):
                    self.assertNotIn(name, text)
        for name in ("format", "motion", "look", "runtimes", "mixing", "workspace-overlay"):
            self.assertTrue((SKILLS / f"hyperframes/references/{name}.md").is_file())

    def test_runtime_pin_and_launcher_security_floor_are_independent(self):
        wrapper = (ROOT / ".agents/scripts/studio_project.py").read_text()
        launcher = (SKILLS / "hyperframes/scripts/plugin-cli.mjs").read_text()
        self.assertIn('HYPERFRAMES_VERSION = "0.8.141"', wrapper)
        self.assertIn('const CLI_FLOOR = "0.9.80"', launcher)
        overlay = normalized(SKILLS / "hyperframes/references/workspace-overlay.md")
        for phrase in (
            "not evidence", "capability gap", "temporary local fixture",
            "do not use the launcher", "unreviewed received project",
            "hyperframes_skip_skills=1", "hyperframes_no_update_check=1",
            "hyperframes_no_telemetry=1", "do_not_track=1",
            "do not send usage beacons", "explicit user scope",
        ):
            with self.subTest(policy=phrase):
                self.assertIn(phrase, overlay)

    def test_audio_helpers_remain_local_and_authorization_gated(self):
        for relative in (
            "audio/scripts/carve.mjs",
            "audio/scripts/lib/audio-carve.mjs",
            "audio/scripts/extract-audio-data.py",
            "audio/scripts/trusted_program.py",
            "scripts/lib/regular-file.mjs",
        ):
            self.assertTrue((SKILLS / "hyperframes" / relative).is_file())
        mixing = normalized(SKILLS / "hyperframes/references/mixing.md")
        for phrase in (
            "explicitly requested", "--dry-run", "not mandatory",
            "preserve source masters", "pinned renderer", "listen",
        ):
            self.assertIn(phrase, mixing)
        self.assertNotIn("recipe-store", (SKILLS / "hyperframes/audio/scripts/carve.mjs").read_text())

    def test_marketing_overlay_preserves_claims_and_production_authority(self):
        text = normalized(SKILLS / "hyperframes/references/workspace-overlay.md")
        for phrase in (
            "ad-motion-graphics", "film-production", "supported", "perishable",
            "exact copy", "cta", "product identity", "campaign pins",
            "paid-ad disclosure", "native-review", "ad-compliance.md",
            "ad-platforms.md", "generation-access.md",
            "safe-zone", "prompt-only", "approve_for_me",
        ):
            with self.subTest(policy=phrase):
                self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
