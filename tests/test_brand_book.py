from __future__ import annotations

import base64
import json
import re
import subprocess
import sys
from html import unescape

from test_brand_kit import ROOT, BrandKitTestCase, digest, run

SCRIPT = ROOT / ".agents/skills/brand-kit/scripts/brand_book.py"
LOGO = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 40"><path d="M0 0H100L50 40Z"/></svg>'


class BrandBookTests(BrandKitTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.path = self.approved_kit()
        self.output = self.library.parent / "review"
        self.logo = self.path.parent / "assets/logo_primary.svg"
        self.logo.write_bytes(LOGO)
        self.kit = json.loads(self.path.read_text())
        self.kit["logos"][0]["sha256"] = digest(LOGO)
        self.write(self.kit)

    def export(self, *arguments: str, success: bool = True) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(self.path),
                "--out",
                str(self.output),
                "--html-only",
                *arguments,
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        if not success:
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse((self.output / "index.html").exists())

    def test_pinned_book_escapes_names_and_excludes_private_kit_fields(self) -> None:
        name = 'A & B <script>alert("test")</script>'
        self.edit(self.path, name=name)
        _, pin = run("pin", str(self.path))
        self.export("--expect", pin["sha256"])
        html = (self.output / "index.html").read_text()
        css = (self.output / "book.css").read_text()
        self.assertIn(name, unescape(html))
        self.assertNotIn("<script>", html)
        self.assertNotIn(self.kit["source"]["authorized_by"], html + css)
        self.assertNotIn("acme-home.example", html + css)
        self.assertTrue(any(p.read_bytes() == LOGO for p in self.output.rglob("*.svg")))
        self.assertFalse(list(self.output.rglob("*.woff2")))
        self.assertFalse(list(self.output.rglob("*.pdf")))
        portable = (self.output / "brand-book.html").read_text()
        self.assertIn(name, unescape(portable))
        self.assertNotIn("<script>", portable)
        self.assertNotIn(self.kit["source"]["authorized_by"], portable)
        self.assertNotIn("data:font/", portable)
        self.assertNotIn("BytePlus", portable)
        self.assertNotIn("VYLO", portable)
        self.assertIn("data:image/svg+xml;base64," + base64.b64encode(LOGO).decode(), portable)

    def test_draft_requires_opt_in_and_visible_draft_label(self) -> None:
        self.edit(self.path, status="draft", approval=None)
        self.export(success=False)
        self.export("--allow-draft")
        html = (self.output / "index.html").read_text()
        text = re.sub("<[^>]*>", " ", html.split("<body", 1)[-1])
        self.assertIn("draft", text.lower())

    def test_refuses_a_stale_pin_and_changed_logo_bytes(self) -> None:
        self.export("--expect", "0" * 64, success=False)
        self.logo.write_bytes(LOGO + b" ")
        self.export(success=False)

    def test_existing_destination_is_preserved(self) -> None:
        self.output.mkdir()
        original = self.output / "book.css"
        original.write_text("protected")
        self.export(success=False)
        self.assertEqual(original.read_text(), "protected")

    def test_missing_measurements_do_not_create_numeric_brand_rules(self) -> None:
        self.kit["logos"][0].update(min_height_px=None, clear_space_ratio=None)
        self.kit["typography"] = []
        self.kit["missing"].extend(["logos.0.min_height_px", "logos.0.clear_space_ratio", "typography"])
        self.write(self.kit)
        self.export()
        html = (self.output / "index.html").read_text()
        text = unescape(re.sub("<[^>]*>", " ", html.split("<body", 1)[-1]))
        self.assertNotRegex(text, r"\d\s*(?:px\b|mm\b|°|[xX×]\s*logo height)")

    def test_complete_example_includes_drawings_and_font_license_and_rejects_stale_notes(self) -> None:
        example = SCRIPT.parents[1] / "assets/example/vylo"
        self.path = example / "brand.json"
        notes = example / "notes.json"
        stale = self.library.parent / "stale.json"
        stale.write_text(json.dumps({**json.loads(notes.read_text()), "kit_sha256": "0" * 64}))
        self.export("--allow-draft", "--notes", str(stale), success=False)
        self.export("--allow-draft", "--notes", str(notes), "--include-fonts")
        html = (self.output / "index.html").read_text()
        self.assertEqual(html.count("<section "), 14)
        self.assertEqual(html.count("DRAFT"), 14)
        for name in ("curve-study.svg", "letter-study.svg", "OFL-inter.txt"):
            data = (example / "assets" / name).read_bytes()
            self.assertTrue(any(p.read_bytes() == data for p in (self.output / "assets").iterdir()))
        self.assertIn("data:font/woff2", (self.output / "book.css").read_text())
        portable = (self.output / "brand-book.html").read_text()
        self.assertIn("data:font/woff2", portable)
        self.assertIn("SIL OPEN FONT LICENSE", portable.upper())
        self.assertEqual(portable.count("DRAFT"), 14)
        self.assertEqual(portable.count("<img "), html.count("<img "))
        self.assertNotRegex(portable, r'<link |src="(?!data:)|<script')
        self.assertIn('href="#p2"', portable)
        targets = set(re.findall(r'href="#(p\d+)"', portable))
        self.assertTrue(targets <= set(re.findall(r'id="(p\d+)"', portable)))

    def test_font_notices_are_inert_in_portable_html(self) -> None:
        notice = self.logo.parent / "license.txt"
        notice.write_text('Notice */ </style></template><script>alert("test")</script>')
        _, pin = run("pin", str(self.path))
        notes = self.library.parent / "notes.json"
        notes.write_text(
            json.dumps(
                {
                    "brand_id": self.kit["brand_id"],
                    "kit_sha256": pin["sha256"],
                    "font_notices": [{"file": "assets/license.txt", "sha256": digest(notice.read_bytes())}],
                }
            )
        )
        self.export("--notes", str(notes), "--include-fonts")
        html = (self.output / "brand-book.html").read_text()
        self.assertIn(notice.read_text(), unescape(html))
        self.assertNotIn("<script>", html)

    def test_application_requires_its_own_verified_artwork_and_links_to_the_page(self) -> None:
        _, pin = run("pin", str(self.path))
        notes = self.library.parent / "notes.json"
        drawing = {"file": "assets/placement.svg", "sha256": digest(LOGO)}
        data = {
            "brand_id": self.kit["brand_id"],
            "kit_sha256": pin["sha256"],
            "applications": [{"title": "Print & packaging", "drawing": drawing, "facts": {"Side": "Front"}}],
        }
        notes.write_text(json.dumps(data))
        artwork = self.logo.parent / "placement.svg"
        artwork.write_bytes(LOGO + b" ")
        self.export("--notes", str(notes), success=False)
        artwork.write_bytes(LOGO)
        self.export("--notes", str(notes))
        html = (self.output / "brand-book.html").read_text()
        self.assertIn("Print &amp; packaging", html)
        self.assertIn("Front", html)
        pages = dict(re.findall(r'<section [^>]*id="(p\d+)"[^>]*aria-label="([^"]+)"', html))
        targets = re.findall(r'href="#(p\d+)"[^>]*>(?:<b>\d+</b>)?Applications', html)
        self.assertEqual([pages[t] for t in targets], ["Print &amp; packaging"])

    def test_respects_restricted_logo_backgrounds(self) -> None:
        logo = self.kit["logos"][0]
        logo["allowed_backgrounds"] = ["photo"]
        self.write(self.kit)
        self.export(success=False)
        logo["allowed_backgrounds"] = ["brand-color"]
        self.kit["palette"][1]["hex"] = "#ffffff"
        self.write(self.kit)
        self.export()
        html = (self.output / "index.html").read_text()
        self.assertNotIn("on paper", html)
        self.assertIn("on acme red", html)
        self.assertIn("--sample:#D7261E", html)

    def test_blocks_active_or_remote_content_even_when_its_hash_matches(self) -> None:
        for content in (b"<script>alert(1)</script>", b'<use href="https://example.org/logo.svg"/>'):
            with self.subTest(content=content):
                data = LOGO.replace(b"</svg>", content + b"</svg>")
                self.logo.write_bytes(data)
                self.kit["logos"][0]["sha256"] = digest(data)
                self.write(self.kit)
                self.export(success=False)
