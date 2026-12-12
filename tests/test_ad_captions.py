from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".agents/skills/ad-captions/scripts/make_captions.py"
SPEC = importlib.util.spec_from_file_location("make_captions", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)

CaptionError = MODULE.CaptionError
RLM = "\u200f"
ZWSP = "\u200b"


def make_line(line_id, start_s, end_s, **text):
    return MODULE.Line(
        line_id, "Speaker", round(start_s * 1000), round(end_s * 1000), text
    )


def settings_for(language="en", **overrides):
    return MODULE.resolve_settings(language, **overrides)


def build(lines, language="en", overlap="trim", **overrides):
    return MODULE.build_cues(
        lines, language, settings_for(language, **overrides), overlap=overlap
    )


class TimestampAndRenderTests(unittest.TestCase):
    def test_srt_block_has_index_comma_timestamps_and_trailing_newline(self):
        cues, warnings = build([make_line("a", 1.0, 3.5, en="Hello there.")])
        self.assertEqual(
            MODULE.render_srt(cues),
            "1\n00:00:01,000 --> 00:00:03,500\nHello there.\n",
        )
        self.assertEqual(warnings, [])

    def test_timestamp_rolls_over_hours_minutes_and_seconds(self):
        self.assertEqual(MODULE.format_timestamp(3_723_456, ","), "01:02:03,456")
        self.assertEqual(MODULE.format_timestamp(0, "."), "00:00:00.000")

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required for subtitle decoding")
    def test_literal_subtitle_copy_survives_the_target_decoder(self):
        for text, fmt in [("Shop now.", "srt"), ("R&D costs < 5%", "srt"), ("Fresh & <cold> all day.", "vtt")]:
            with self.subTest(text=text, fmt=fmt):
                cues, _ = build([make_line("sale", 0, 3, en=text)])
                if fmt == "vtt":
                    with self.assertRaisesRegex(CaptionError, "WebVTT"):
                        MODULE.render_srt(cues)
                content = MODULE.render_srt(cues) if fmt == "srt" else MODULE.render_vtt(cues)
                decoded = subprocess.run([
                    "ffmpeg", "-v", "error", "-f", "srt" if fmt == "srt" else "webvtt",
                    "-i", "pipe:0", "-c:s", "ass", "-f", "ass", "pipe:1",
                ], input=content, text=True, capture_output=True, check=True)
                self.assertEqual(decoded.stdout.splitlines()[-1].split(",", 9)[-1], text)

    def test_webvtt_has_header_dot_timestamps_and_escapes_markup(self):
        cues, _ = build([make_line("a", 0.5, 2.5, en="Tom & Jerry <run>")])
        document = MODULE.render_vtt(cues)
        self.assertTrue(
            document.startswith("WEBVTT\n\n00:00:00.500 --> 00:00:02.500\n")
        )
        self.assertIn("Tom &amp; Jerry &lt;run&gt;", document)

    def test_cues_are_numbered_in_time_order_even_if_input_is_not(self):
        cues, _ = build(
            [
                make_line("late", 4.0, 6.0, en="Second."),
                make_line("early", 0.0, 2.0, en="First."),
            ]
        )
        self.assertEqual([cue.lines[0] for cue in cues], ["First.", "Second."])
        self.assertTrue(MODULE.render_srt(cues).startswith("1\n00:00:00,000"))


class GraphemeTests(unittest.TestCase):
    def test_combining_marks_stay_with_their_base(self):
        self.assertEqual(MODULE.grapheme_clusters("éa"), ["é", "a"])
        self.assertEqual(len(MODULE.grapheme_clusters("كَتَبَ")), 3)

    def test_virama_conjunct_is_one_cluster(self):
        self.assertEqual(len(MODULE.grapheme_clusters("क्ष")), 1)

    def test_zero_width_space_is_a_break_opportunity_and_is_dropped(self):
        tokens = MODULE.tokenize("ab" + ZWSP + "cd")
        self.assertEqual([token.text for token in tokens], ["ab", "cd"])
        self.assertEqual(tokens[1].glue, "")


class WrappingTests(unittest.TestCase):
    def test_cjk_wraps_by_character_without_orphaned_punctuation(self):
        text = "你早就知道了，却从来没有对我说过一个字，一个字都没有。"
        cues, _ = build([make_line("a", 0, 6, zh=text)], "zh")
        self.assertEqual(len(cues), 1)
        rendered = cues[0].lines
        self.assertEqual("".join(rendered), text)
        self.assertEqual(len(rendered), 2)
        for line in rendered:
            self.assertLessEqual(len(line), 16)
            self.assertNotIn(line[0], "，。！？、")

    def test_cjk_punctuation_is_not_pushed_to_the_next_line_start(self):
        for body in (
            "一二三四五六七八九十甲乙丙丁戊己",
            "一二三四五六七八九十甲乙丙丁戊",
        ):
            text = body + "，庚辛。"
            cues, _ = build([make_line("a", 0, 6, zh=text)], "zh")
            for cue in cues:
                for line in cue.lines:
                    self.assertNotIn(line[0], "，。")

    def test_arabic_wraps_at_spaces_only_and_marks_each_line_right_to_left(self):
        text = "كنتَ تعرف طوال الوقت، ولم تقل لي كلمة واحدة أبداً."
        cues, _ = build([make_line("a", 0, 5, ar=text)], "ar", max_chars=24)
        original_words = set(text.split())
        rendered = [line for cue in cues for line in cue.lines]
        self.assertGreater(len(rendered), 1)
        for line in rendered:
            self.assertTrue(line.startswith(RLM))
            self.assertLessEqual(len(MODULE.grapheme_clusters(line)) - 1, 24)
            self.assertTrue(set(line.lstrip(RLM).split()) <= original_words)

    def test_left_to_right_language_gets_no_direction_marks(self):
        cues, _ = build([make_line("a", 0, 3, en="Not here.")])
        self.assertNotIn(RLM, cues[0].lines[0])

    def test_rtl_detection_covers_codes_and_script_subtags(self):
        self.assertTrue(MODULE.is_right_to_left("ar"))
        self.assertTrue(MODULE.is_right_to_left("he-IL"))
        self.assertTrue(MODULE.is_right_to_left("ku-Arab"))
        self.assertFalse(MODULE.is_right_to_left("en"))

    def test_rtl_detection_ignores_subtags_after_a_singleton(self):
        self.assertFalse(MODULE.is_right_to_left("en-x-arab"))
        self.assertTrue(MODULE.is_right_to_left("ar-x-test"))

    def test_balanced_two_line_wrap(self):
        cues, _ = build(
            [make_line("a", 0, 4, en="You knew all along and never said a word")],
            max_chars=24,
        )
        first, second = cues[0].lines
        self.assertLessEqual(abs(len(first) - len(second)), 6)

    def test_unbroken_run_longer_than_a_line_is_split_with_a_warning(self):
        text = "ก" * 30
        cues, warnings = build([make_line("a", 0, 6, th=text)], "th", max_chars=10)
        self.assertEqual("".join(line for cue in cues for line in cue.lines), text)
        self.assertTrue(any("U+200B" in warning for warning in warnings))


class SplittingAndTimingTests(unittest.TestCase):
    def test_overlong_text_splits_into_contiguous_cues_covering_the_span(self):
        words = [f"alpha{number:02d}" for number in range(16)]
        cues, _ = build(
            [make_line("a", 0, 8, en=" ".join(words))], max_chars=20, max_lines=2
        )
        self.assertEqual(len(cues), 4)
        self.assertEqual(cues[0].start_ms, 0)
        self.assertEqual(cues[-1].end_ms, 8000)
        spoken = " ".join(" ".join(cue.lines) for cue in cues).split()
        self.assertEqual(spoken, words)
        for cue in cues:
            self.assertLessEqual(len(cue.lines), 2)
            for line in cue.lines:
                self.assertLessEqual(len(line), 20)
        for earlier, later in pairwise(cues):
            self.assertLessEqual(earlier.end_ms, later.start_ms)

    def test_cue_longer_than_max_duration_is_split_by_time(self):
        cues, _ = build(
            [make_line("a", 0, 20, en="one two three four five six")],
            max_duration_s=7.0,
        )
        self.assertEqual(len(cues), 3)
        for cue in cues:
            self.assertLessEqual(cue.end_ms - cue.start_ms, 7000)

    def test_short_cue_is_extended_to_minimum_duration(self):
        cues, _ = build([make_line("a", 0, 0.3, en="Hi.")])
        self.assertEqual(cues[0].end_ms, 1000)

    def test_extension_stops_before_the_next_cue_and_warns(self):
        cues, warnings = build(
            [
                make_line("a", 0, 0.3, en="Hi."),
                make_line("b", 0.6, 3.0, en="Hello again, friend."),
            ]
        )
        self.assertEqual(cues[0].end_ms, 560)
        self.assertTrue(any("minimum" in warning for warning in warnings))

    def test_line_too_short_for_its_text_raises_a_caption_error(self):
        words = " ".join(f"word{number:02d}" for number in range(20))
        with self.assertRaisesRegex(CaptionError, "a: .*no duration"):
            build([make_line("a", 1.0, 1.001, en=words)])

    def test_reading_speed_over_limit_is_reported(self):
        _, warnings = build(
            [make_line("a", 0, 1, en="This sentence is far too long for one second.")],
            max_chars=60,
            max_duration_s=1.0,
        )
        self.assertTrue(any("cps" in warning for warning in warnings))


class OverlapTests(unittest.TestCase):
    lines = (
        make_line("a", 0, 2.0, en="First line here."),
        make_line("b", 1.5, 3.5, en="Second line."),
    )

    def test_trim_policy_ends_the_earlier_cue_before_the_later_one(self):
        cues, warnings = build(list(self.lines))
        self.assertEqual(cues[0].end_ms, 1460)
        self.assertEqual(cues[1].start_ms, 1500)
        self.assertTrue(any("trimmed" in warning for warning in warnings))

    def test_error_policy_rejects_overlap(self):
        with self.assertRaisesRegex(CaptionError, "overlap"):
            build(list(self.lines), overlap="error")

    def test_simultaneous_starts_cannot_be_trimmed(self):
        with self.assertRaisesRegex(CaptionError, "cannot trim"):
            build(
                [
                    make_line("a", 1.0, 3.0, en="Both talk."),
                    make_line("b", 1.0, 3.0, en="At once."),
                ]
            )


class ValidationTests(unittest.TestCase):
    def test_missing_language_names_the_line_and_language(self):
        with self.assertRaisesRegex(CaptionError, "a .*no fr text"):
            build([make_line("a", 0, 2, en="Hello.")], "fr")

    def test_blank_language_text_is_rejected(self):
        with self.assertRaisesRegex(CaptionError, "no en text"):
            build([make_line("a", 0, 2, en="   ")])

    def test_text_of_only_zero_width_spaces_is_rejected(self):
        with self.assertRaisesRegex(CaptionError, "no en text"):
            build([make_line("a", 0, 2, en=ZWSP)])

    def test_invalid_language_code_is_rejected(self):
        with self.assertRaisesRegex(CaptionError, "invalid language code"):
            MODULE.normalize_language("en/../x")

    def test_cue_after_master_duration_is_rejected(self):
        with self.assertRaisesRegex(CaptionError, "master duration"):
            MODULE.build_cues(
                [make_line("a", 9.0, 12.0, en="Too late.")],
                "en",
                settings_for("en"),
                master_duration_ms=10_000,
            )

    def test_cjk_defaults_are_narrower_than_latin(self):
        self.assertEqual(settings_for("zh-Hans").max_chars, 16)
        self.assertEqual(settings_for("en").max_chars, 32)
        self.assertEqual(settings_for("zh", chars_for={"zh": 12}).max_chars, 12)
        self.assertEqual(settings_for("en", max_chars=40).max_chars, 40)


class InputFileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def write(self, document, name="dialogue.json"):
        path = self.directory / name
        path.write_text(json.dumps(document), encoding="utf-8")
        return path

    def document(self, **overrides):
        document = {
            "schema_version": 1,
            "lines": [
                {
                    "id": "s01-l01",
                    "speaker": "Ana",
                    "start_s": 1.0,
                    "end_s": 3.0,
                    "text": {"en": "Hello.", "es": "Hola."},
                }
            ],
        }
        document.update(overrides)
        return document

    def test_file_offset_and_cli_offset_both_shift_timestamps(self):
        path = self.write(self.document(offset_s=10))
        lines = MODULE.load_lines(path, extra_offset_ms=2500)
        self.assertEqual((lines[0].start_ms, lines[0].end_ms), (13_500, 15_500))

    def test_offset_that_moves_a_line_before_zero_is_rejected(self):
        path = self.write(self.document(offset_s=-5))
        with self.assertRaisesRegex(CaptionError, "before zero"):
            MODULE.load_lines(path)

    def test_end_before_start_is_rejected(self):
        document = self.document()
        document["lines"][0]["end_s"] = 0.5
        with self.assertRaisesRegex(CaptionError, "end after it starts"):
            MODULE.load_lines(self.write(document))

    def test_speaker_is_optional_for_voiceover_lines(self):
        document = self.document()
        del document["lines"][0]["speaker"]
        lines = MODULE.load_lines(self.write(document))
        self.assertEqual(lines[0].speaker, "voice")

    def test_blank_speaker_and_missing_text_are_rejected(self):
        document = self.document()
        document["lines"][0]["speaker"] = "  "
        with self.assertRaisesRegex(CaptionError, "speaker"):
            MODULE.load_lines(self.write(document))
        document = self.document()
        document["lines"][0]["text"] = {}
        with self.assertRaisesRegex(CaptionError, "text object"):
            MODULE.load_lines(self.write(document, "other.json"))

    def test_wrong_schema_version_and_bad_json_are_rejected(self):
        with self.assertRaisesRegex(CaptionError, "schema_version"):
            MODULE.load_lines(self.write(self.document(schema_version=2)))
        broken = self.directory / "broken.json"
        broken.write_text("{", encoding="utf-8")
        with self.assertRaisesRegex(CaptionError, "invalid JSON"):
            MODULE.load_lines(broken)

    def test_default_ids_from_different_files_keep_the_minimum_gap(self):
        first = self.document()
        del first["lines"][0]["id"]
        first["lines"][0].update(start_s=0.0, end_s=1.0)
        second = self.document()
        del second["lines"][0]["id"]
        second["lines"][0].update(start_s=1.0, end_s=3.0)
        lines = MODULE.load_lines(self.write(first, "a.json")) + MODULE.load_lines(
            self.write(second, "b.json")
        )
        self.assertNotEqual(lines[0].line_id, lines[1].line_id)
        cues, _ = MODULE.build_cues(lines, "en", settings_for("en"))
        self.assertEqual(cues[0].end_ms, 960)
        self.assertEqual(cues[1].start_ms, 1000)

    def test_duplicate_line_ids_are_rejected(self):
        with self.assertRaisesRegex(CaptionError, "duplicate line id 'same'"):
            build(
                [
                    make_line("same", 0, 1.0, en="One."),
                    make_line("same", 1.0, 2.0, en="Two."),
                ]
            )

    def test_string_seconds_are_rejected(self):
        document = self.document()
        document["lines"][0]["start_s"] = "1.0"
        with self.assertRaisesRegex(CaptionError, "number of seconds"):
            MODULE.load_lines(self.write(document))


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.source = self.directory / "dialogue.json"
        self.source.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "lines": [
                        {
                            "id": "l1",
                            "speaker": "Ana",
                            "start_s": 0.5,
                            "end_s": 3.0,
                            "text": {
                                "en": "You knew.",
                                "ar": "كنتَ تعرف.",
                                "zh": "你早就知道了。",
                            },
                        },
                        {
                            "id": "l2",
                            "speaker": "Ben",
                            "start_s": 3.5,
                            "end_s": 5.0,
                            "text": {
                                "en": "Not here.",
                                "ar": "ليس هنا.",
                                "zh": "别在这里。",
                            },
                        },
                    ],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        self.out = self.directory / "out"

    def run_cli(self, *extra):
        arguments = [
            "--input",
            str(self.source),
            "--master-stem",
            "brand_hero_9x16_v01",
            "--out-dir",
            str(self.out),
            *extra,
        ]
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = MODULE.main(arguments)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_font_src_without_composition_dir_is_refused(self):
        code, _, stderr = self.run_cli("--language", "en", "--font-src", "fonts/x.woff2")
        self.assertEqual(code, 2)
        self.assertIn("--composition-dir", stderr)
        self.assertFalse(self.out.exists())

    def test_round_trip_writes_named_sidecars_with_matching_hashes(self):
        code, stdout, _ = self.run_cli(
            "--language", "en", "EN", "ar", "zh", "--format", "both", "--offset-s", "2"
        )
        self.assertEqual(code, 0)
        report = json.loads(stdout)
        self.assertEqual(len(report["files"]), 6)
        names = sorted(path.name for path in self.out.iterdir())
        self.assertEqual(
            names,
            [
                f"brand_hero_9x16_v01.{language}.{extension}"
                for language in ("ar", "en", "zh")
                for extension in ("srt", "vtt")
            ],
        )
        english = (self.out / "brand_hero_9x16_v01.en.srt").read_text(encoding="utf-8")
        self.assertEqual(
            english,
            "1\n00:00:02,500 --> 00:00:05,000\nYou knew.\n\n"
            "2\n00:00:05,500 --> 00:00:07,000\nNot here.\n",
        )
        for entry in report["files"]:
            digest = hashlib.sha256(Path(entry["path"]).read_bytes()).hexdigest()
            self.assertEqual(entry["sha256"], digest)
        arabic = (self.out / "brand_hero_9x16_v01.ar.srt").read_text(encoding="utf-8")
        self.assertIn(RLM + "كنتَ تعرف.", arabic)

    def test_existing_sidecar_is_not_overwritten_without_the_flag(self):
        self.assertEqual(self.run_cli("--language", "en")[0], 0)
        code, _, stderr = self.run_cli("--language", "en")
        self.assertEqual(code, 2)
        self.assertIn("exists", stderr)
        self.assertEqual(self.run_cli("--language", "en", "--overwrite")[0], 0)

    def test_invalid_reading_limits_are_reported_without_writing_files(self):
        for args in (
            ("--max-cps", "nan"), ("--max-cps-for", "en=inf"),
            ("--max-chars-for", "en=0"), ("--max-cps", "0"),
            ("--min-gap-s", "-0.1"),
        ):
            with self.subTest(args=args):
                code, _, _ = self.run_cli("--language", "en", *args)
                self.assertEqual(code, 2)
                self.assertFalse(self.out.exists())

    def test_sidecar_symlink_is_refused_before_any_language_is_written(self):
        self.out.mkdir()
        destination = self.directory / "other.srt"
        (self.out / "brand_hero_9x16_v01.ar.srt").symlink_to(destination)
        for flags in ([], ["--overwrite"]):
            with self.subTest(flags=flags):
                code, _, stderr = self.run_cli("--language", "en", "ar", *flags)
                self.assertEqual(code, 2)
                self.assertIn("symlink", stderr)
                self.assertFalse(destination.exists())
                self.assertFalse((self.out / "brand_hero_9x16_v01.en.srt").exists())

    def test_symlinked_output_directory_cannot_redirect_sidecars(self):
        destination = self.directory / "elsewhere"
        destination.mkdir()
        self.out.symlink_to(destination, target_is_directory=True)
        for folder in (self.out, self.out / "nested"):
            with self.subTest(folder=folder):
                code, _, stderr = self.run_cli("--language", "en", "--out-dir", str(folder))
                self.assertEqual(code, 2)
                self.assertIn("symlink", stderr)
                self.assertEqual(list(destination.iterdir()), [])

    def test_overwrite_checks_later_targets_before_replacing_a_sidecar(self):
        self.out.mkdir()
        first = self.out / "brand_hero_9x16_v01.en.srt"
        first.write_text("previous captions", encoding="utf-8")
        (self.out / "brand_hero_9x16_v01.ar.srt").mkdir()
        code, _, _ = self.run_cli("--language", "en", "ar", "--overwrite")
        self.assertEqual(code, 2)
        self.assertEqual(first.read_text(encoding="utf-8"), "previous captions")

    def test_missing_language_fails_with_a_clear_message_and_writes_nothing(self):
        code, stdout, stderr = self.run_cli("--language", "fr")
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("no fr text", stderr)
        self.assertEqual(list(self.out.glob("*")), [])

    def test_master_stem_with_a_path_separator_is_rejected(self):
        arguments = [
            "--input",
            str(self.source),
            "--master-stem",
            "../escape",
            "--language",
            "en",
            "--out-dir",
            str(self.out),
        ]
        stderr = io.StringIO()
        with (
            contextlib.redirect_stderr(stderr),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            code = MODULE.main(arguments)
        self.assertEqual(code, 2)
        self.assertIn("invalid master stem", stderr.getvalue())

    def test_per_language_limit_override_is_applied(self):
        code, _, _ = self.run_cli("--language", "en", "--max-chars-for", "en=5")
        self.assertEqual(code, 0)
        english = (self.out / "brand_hero_9x16_v01.en.srt").read_text(encoding="utf-8")
        for line in english.splitlines():
            if line and not line[0].isdigit():
                self.assertLessEqual(len(line), 9)


PLATFORMS = {
    "schema_version": 1,
    "verified_on": "2026-10-17",
    "reverify_before_use": True,
    "placements": [
        {
            "id": "vertical-published",
            "aspect_ratio": "9:16",
            "safe_zone": {
                "top": 0.1,
                "bottom": 0.2,
                "left": 0.05,
                "right": 0.05,
                "source": "synthetic",
            },
        },
        {
            "id": "vertical-template-only",
            "aspect_ratio": "9:16",
            "safe_zone": {
                "top": None,
                "bottom": None,
                "left": None,
                "right": None,
                "source": "template files only",
            },
        },
    ],
}


class BurnInTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.platforms = self.directory / "platforms.json"
        self.platforms.write_text(json.dumps(PLATFORMS), encoding="utf-8")
        self.source = self.directory / "script.json"
        self.source.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "lines": [
                        {
                            "id": "vo-01",
                            "start_s": 0.5,
                            "end_s": 2.5,
                            "text": {
                                "en": "Fresh & cold all day.",
                                "ar": "بارد طوال اليوم.",
                            },
                        },
                        {
                            "id": "vo-02",
                            "start_s": 3.0,
                            "end_s": 4.5,
                            "text": {"en": "Shop now.", "ar": "تسوّق الآن."},
                        },
                    ],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        self.out = self.directory / "out"
        self.compositions = self.directory / "studio" / "compositions"
        self.compositions.mkdir(parents=True)

    def run_cli(self, *extra, languages=("en",)):
        arguments = [
            "--input",
            str(self.source),
            "--master-stem",
            "brand_hero_9x16_v01",
            "--out-dir",
            str(self.out),
            "--language",
            *languages,
            "--composition-dir",
            str(self.compositions),
            "--platforms",
            str(self.platforms),
            *extra,
        ]
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = MODULE.main(arguments)
        return code, stdout.getvalue(), stderr.getvalue()

    def written_files(self):
        return sorted(path for path in self.directory.rglob("*") if path.is_file())

    def test_invalid_or_ambiguous_placement_is_rejected_before_rendering(self):
        for value in (-0.1, 0.5, float("nan"), "duplicate"):
            document = json.loads(json.dumps(PLATFORMS))
            entry = document["placements"][0]
            if value == "duplicate":
                document["placements"].append(entry)
            else:
                entry["safe_zone"]["left"] = value
            self.platforms.write_text(json.dumps(document), encoding="utf-8")
            with self.subTest(value=value):
                code, _, _ = self.run_cli("--size", "1080x1920", "--placement", entry["id"])
                self.assertEqual(code, 2)
                self.assertFalse(self.out.exists())
                self.assertFalse(list(self.compositions.iterdir()))

    def test_published_placement_positions_cues_inside_the_safe_rect(self):
        code, stdout, _ = self.run_cli(
            "--size", "1080x1920", "--placement", "vertical-published"
        )
        self.assertEqual(code, 0)
        report = json.loads(stdout)
        self.assertEqual(
            report["safe_rect"], {"x": 54, "y": 192, "width": 972, "height": 1344}
        )
        layer = (self.compositions / "captions-en.html").read_text(encoding="utf-8")
        self.assertIn("left: 54px; width: 972px; bottom: 384px;", layer)
        self.assertIn('data-composition-id="captions-en"', layer)
        self.assertIn('data-start="0.5" data-duration="2"', layer)
        self.assertIn("Fresh &amp; cold all day.", layer)
        self.assertIn("<template>", layer)
        self.assertIn(
            'data-composition-src="compositions/captions-en.html"',
            report["host_snippets"][0],
        )
        self.assertIn('data-duration="4.5"', report["host_snippets"][0])
        kinds = sorted(entry["format"] for entry in report["files"])
        self.assertEqual(kinds, ["hyperframes", "srt"])
        for entry in report["files"]:
            digest = hashlib.sha256(Path(entry["path"]).read_bytes()).hexdigest()
            self.assertEqual(entry["sha256"], digest)

    def test_srt_markup_error_leaves_no_partial_outputs_and_webvtt_preserves_copy(self):
        document = json.loads(self.source.read_text())
        document["lines"][0]["text"]["en"] = "Fresh & <cold> all day."
        self.source.write_text(json.dumps(document))
        flags = ("--size", "1080x1920", "--placement", "vertical-published")
        code, _, error = self.run_cli(*flags, "--format", "both")
        self.assertEqual(code, 2)
        self.assertIn("WebVTT", error)
        self.assertEqual(self.written_files(), [self.platforms, self.source])
        self.assertEqual(self.run_cli(*flags, "--format", "vtt")[0], 0)
        self.assertIn("&lt;cold&gt;", (self.compositions / "captions-en.html").read_text())

    def test_top_anchor_and_master_duration_drive_layer_geometry(self):
        code, stdout, _ = self.run_cli(
            "--size",
            "1080x1920",
            "--placement",
            "vertical-published",
            "--anchor",
            "top",
            "--master-duration-s",
            "6",
        )
        self.assertEqual(code, 0)
        layer = (self.compositions / "captions-en.html").read_text(encoding="utf-8")
        self.assertIn("top: 192px;", layer)
        self.assertIn('data-duration="6"', json.loads(stdout)["host_snippets"][0])

    def test_right_to_left_layer_sets_direction_and_language(self):
        code, _, _ = self.run_cli(
            "--size",
            "1080x1920",
            "--placement",
            "vertical-published",
            languages=("ar",),
        )
        self.assertEqual(code, 0)
        layer = (self.compositions / "captions-ar.html").read_text(encoding="utf-8")
        self.assertIn('lang="ar" dir="rtl"', layer)
        self.assertIn(RLM + "بارد طوال اليوم.", layer)

    def test_unpublished_safe_zone_is_refused_and_nothing_is_written(self):
        code, stdout, stderr = self.run_cli(
            "--size", "1080x1920", "--placement", "vertical-template-only"
        )
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("unpublished", stderr)
        self.assertIn("--safe-rect", stderr)
        self.assertEqual(self.written_files(), [self.platforms, self.source])

    def test_measured_safe_rect_unlocks_an_unpublished_placement(self):
        code, stdout, _ = self.run_cli(
            "--size",
            "1080x1920",
            "--placement",
            "vertical-template-only",
            "--safe-rect",
            "60,250,960,1100",
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            json.loads(stdout)["safe_rect"],
            {"x": 60, "y": 250, "width": 960, "height": 1100},
        )

    def test_size_with_the_wrong_ratio_is_rejected(self):
        code, _, stderr = self.run_cli(
            "--size", "1080x1350", "--placement", "vertical-published"
        )
        self.assertEqual(code, 2)
        self.assertIn("does not match", stderr)

    def test_unknown_placement_and_missing_layout_inputs_are_rejected(self):
        code, _, stderr = self.run_cli("--size", "1080x1920", "--placement", "nope")
        self.assertEqual(code, 2)
        self.assertIn("unknown placement", stderr)
        code, _, stderr = self.run_cli("--size", "1080x1920")
        self.assertEqual(code, 2)
        self.assertIn("--placement or --safe-rect", stderr)
        code, _, stderr = self.run_cli("--placement", "vertical-published")
        self.assertEqual(code, 2)
        self.assertIn("--size", stderr)

    def test_safe_rect_outside_the_frame_is_rejected(self):
        code, _, stderr = self.run_cli(
            "--size", "1080x1920", "--safe-rect", "100,100,1000,500"
        )
        self.assertEqual(code, 2)
        self.assertIn("inside the frame", stderr)

    def test_font_source_traversal_and_bad_colors_are_rejected(self):
        for flag, value, message in (
            ("--font-src", "../fonts/x.woff2", "font source"),
            ("--font-src", "/abs/x.woff2", "font source"),
            ("--font-src", "assets/fonts/x.exe", "font source"),
            ("--text-color", "red", "color"),
            ("--box-color", "#12345", "color"),
            ("--font-family", 'Brand"; }', "font family"),
        ):
            code, _, stderr = self.run_cli(
                "--size", "1080x1920", "--placement", "vertical-published", flag, value
            )
            self.assertEqual(code, 2, value)
            self.assertIn(message, stderr)
        self.assertEqual(list(self.compositions.iterdir()), [])

    def test_brand_font_is_loaded_from_a_project_local_file(self):
        font = self.directory / "studio/assets/fonts/brand-sans.woff2"
        font.parent.mkdir(parents=True)
        font.write_bytes(b"wOF2")
        code, _, _ = self.run_cli(
            "--size",
            "1080x1920",
            "--placement",
            "vertical-published",
            "--font-family",
            "Brand Sans",
            "--font-src",
            "assets/fonts/brand-sans.woff2",
            "--text-color",
            "#FFEE00",
        )
        self.assertEqual(code, 0)
        layer = (self.compositions / "captions-en.html").read_text(encoding="utf-8")
        self.assertIn(
            '@font-face { font-family: "Brand Sans"; src: url("assets/fonts/brand-sans.woff2"); }',
            layer,
        )
        self.assertIn("color: #FFEE00;", layer)

    def test_missing_font_file_is_refused_and_nothing_is_written(self):
        code, stdout, stderr = self.run_cli(
            "--size",
            "1080x1920",
            "--placement",
            "vertical-published",
            "--font-src",
            "assets/fonts/absent.woff2",
        )
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("font file not found", stderr)
        self.assertIn("assets/fonts/absent.woff2", stderr)
        self.assertFalse(self.out.exists())
        self.assertEqual(list(self.compositions.iterdir()), [])

    def test_unicode_font_family_and_local_path_are_preserved_safely(self):
        font_source = "assets/字体/خط (1)' #%.woff2"
        font = self.compositions.parent / font_source
        font.parent.mkdir(parents=True)
        font.write_bytes(b"wOF2")
        for family in ("思源黑体", "خَط عربي", "Cafe\u0301 Display", "字_体-1"):
            with self.subTest(family=family):
                code, _, stderr = self.run_cli(
                    "--size", "1080x1920", "--safe-rect", "0,0,1080,1920",
                    "--font-family", family, "--font-src", font_source, "--overwrite",
                    languages=("ar",),
                )
                self.assertEqual(code, 0, stderr)
                layer = (self.compositions / "captions-ar.html").read_text(encoding="utf-8")
                self.assertIn(f'font-family: "{family}"', layer)
                self.assertIn("%E5%AD%97", layer)
                self.assertIn("%27", layer)
                self.assertIn("%23%25", layer)
                self.assertNotIn(font_source, layer)
                self.assertIn('lang="ar" dir="rtl"', layer)

    def test_font_css_payloads_and_invalid_paths_write_nothing(self):
        for flag, value in (
            ("--font-family", '字"; } </style><script>alert(1)</script>'),
            ("--font-family", "字\\22"),
            ("--font-family", "字\n体"),
            ("--font-family", "字" * 241),
            ("--font-family", " "),
            ("--font-src", "assets/../字体.ttf"),
            ("--font-src", "https://invalid.example/字体.ttf"),
            ("--font-src", "assets\\字体.ttf"),
            ("--font-src", "assets/字体.ttf\n"),
        ):
            with self.subTest(value=value):
                code, _, _ = self.run_cli(
                    "--size", "1080x1920", "--safe-rect", "0,0,1080,1920", flag, value
                )
                self.assertEqual(code, 2)
                self.assertFalse(self.out.exists())
                self.assertEqual(list(self.compositions.iterdir()), [])

    def test_unicode_font_parent_symlink_escape_is_refused(self):
        outside = self.directory / "字体"
        outside.mkdir()
        (outside / "خط.ttf").write_bytes(b"font")
        (self.compositions.parent / "fonts").symlink_to(outside, target_is_directory=True)
        code, _, stderr = self.run_cli(
            "--size", "1080x1920", "--safe-rect", "0,0,1080,1920",
            "--font-src", "fonts/خط.ttf",
        )
        self.assertEqual(code, 2)
        self.assertIn("escapes the Studio project", stderr)
        self.assertFalse(self.out.exists())

    def test_composition_escapes_css_strings_even_without_cli_validation(self):
        family = '字"; } </style><script>bad()</script>'
        typography = MODULE.Typography(family, 'fonts/字");color:red.ttf', 40, "#FFFFFF", "#000000", "bottom")
        layer = MODULE.render_composition(
            [MODULE.Cue(0, 1000, ("Text",))], "en", "captions-en",
            MODULE.Layout(640, 360, 0, 0, 640, 360), typography,
        )
        self.assertNotIn(family, layer)
        self.assertNotIn("<script>bad()", layer)
        self.assertIn("\\22 ", layer)
        self.assertIn("%22%29%3Bcolor%3Ared.ttf", layer)

    @unittest.skipUnless(os.environ.get("PORTABILITY_FONT"), "set PORTABILITY_FONT for local render")
    def test_unicode_caption_font_browser_smoke(self):
        font_source = "assets/字体 (1)' #%.ttf"
        font = self.compositions.parent / font_source
        font.parent.mkdir(parents=True)
        font.write_bytes(Path(os.environ["PORTABILITY_FONT"]).read_bytes())
        document = json.loads(self.source.read_text())
        document["lines"] = [document["lines"][0]]
        self.source.write_text(json.dumps(document), encoding="utf-8")
        result = subprocess.run(
            [
                sys.executable, str(SCRIPT), "--input", str(self.source),
                "--master-stem", "synthetic", "--out-dir", str(self.out),
                "--language", "ar", "--composition-dir", str(self.compositions),
                "--size", "640x360", "--safe-rect", "0,0,640,360",
                "--font-family", "خط عربي", "--font-src", font_source,
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        layer_text = (self.compositions / "captions-ar.html").read_text(encoding="utf-8")
        layer = ET.fromstring(layer_text.removeprefix("<!doctype html>"))
        template = layer.find(".//template")
        snapshot = ET.Element("html")
        head = ET.SubElement(snapshot, "head")
        ET.SubElement(head, "meta", charset="utf-8")
        head.append(template.find("style"))
        body = ET.SubElement(snapshot, "body")
        body.append(template.find("div"))
        span = body.find(".//span")
        span.set("data-copy-key", "caption")
        source = self.compositions.parent / "snapshot.html"
        source.write_text(ET.tostring(snapshot, encoding="unicode", method="html"), encoding="utf-8")
        renderer = ROOT / ".agents/skills/html-graphic-render/scripts/render_html.py"
        rendered = subprocess.run(
            [
                sys.executable, str(renderer), str(source), str(source.with_suffix(".png")),
                "--asset-root", str(source.parent), "--width", "640", "--height", "360",
                "--require-local-font", "خط عربي", "--copy", f"caption={span.text}",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(rendered.returncode, 0, rendered.stderr)
        record = json.loads((source.parent / "render_snapshot.json").read_text())
        self.assertEqual(record["renderer"]["font_policy"], "project_local_required")
        self.assertGreater(source.with_suffix(".png").stat().st_size, 1000)

    def test_symlinked_or_directory_font_source_is_refused(self):
        outside = self.directory / "outside.woff2"
        outside.write_bytes(b"wOF2")
        fonts = self.directory / "studio/assets/fonts"
        fonts.mkdir(parents=True)
        (fonts / "linked.woff2").symlink_to(outside)
        (fonts / "folder.woff2").mkdir()
        for source in ("assets/fonts/linked.woff2", "assets/fonts/folder.woff2"):
            code, _, stderr = self.run_cli(
                "--size",
                "1080x1920",
                "--placement",
                "vertical-published",
                "--font-src",
                source,
            )
            self.assertEqual(code, 2, source)
            self.assertIn("regular file", stderr)
        self.assertEqual(list(self.compositions.iterdir()), [])

    def test_missing_composition_dir_is_refused_and_nothing_is_written(self):
        self.compositions.rmdir()
        code, stdout, stderr = self.run_cli(
            "--size", "1080x1920", "--placement", "vertical-published"
        )
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("composition dir", stderr)
        self.assertFalse(self.compositions.exists())
        self.assertFalse(self.out.exists())

    def test_composition_dir_that_is_a_file_is_refused(self):
        self.compositions.rmdir()
        self.compositions.write_text("not a folder", encoding="utf-8")
        code, _, stderr = self.run_cli(
            "--size", "1080x1920", "--placement", "vertical-published"
        )
        self.assertEqual(code, 2)
        self.assertIn("composition dir", stderr)

    def test_padded_caption_height_agrees_with_chromium_for_one_and_two_lines(self):
        browser = shutil.which("chromium") or shutil.which("google-chrome")
        mac = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        if browser is None and mac.is_file():
            browser = str(mac)
        if browser is None:
            self.skipTest("Chromium required to measure the caption box")
        typ = MODULE.Typography("Arial", None, 50, "#FFFFFF", "#000000", "bottom")
        for lines, width, height in [(("SHOP NOW",), 880, 65), (("SHOP NOW",), 880, 100),
                                     (("SHOP", "NOW"), 880, 130), (("SHOP NOW",), 285, 85)]:
            with self.subTest(lines=lines, width=width, height=height):
                cue = MODULE.Cue(0, 2000, lines, "cta")
                layout = MODULE.Layout(1080, 1920, 100, 1200, width, height)
                doc = MODULE.render_composition([cue], "en", "captions-en", layout, typ)
                style = doc.split("<style>")[1].split("</style>")[0]
                content = doc.split('</style>')[1].split('<script>')[0]
                page = self.directory / "measure.html"
                page.write_text(f"<style>{style} #root {{ height:1920px;width:1080px; }}</style>{content}"
                                "<script>document.title=document.querySelector('.cue span').getBoundingClientRect().top</script>")
                result = subprocess.run([browser, "--headless", "--disable-gpu", "--no-sandbox",
                                         f"--user-data-dir={self.directory / 'browser'}", "--dump-dom", page.as_uri()],
                                        capture_output=True, text=True, check=True, timeout=30)
                top = float(result.stdout.split("<title>")[1].split("</title>")[0])
                warnings = MODULE.layout_warnings([cue], layout, typ, doc, self.compositions.parent)
                self.assertEqual(any("safe height" in message for message in warnings), top < layout.y)
                self.assertEqual(top < layout.y, height in (65, 85, 130))

    def test_burn_in_cli_reports_browser_soft_wrap_beyond_safe_height(self):
        if MODULE.chromium_executable() is None:
            self.skipTest("Chromium required for measured bounds")
        self.source.write_text(json.dumps({"schema_version": 1, "lines": [
            {"id": "cta", "start_s": 0, "end_s": 3, "text": {"en": "SHOP NOW"}}
        ]}))
        code, report, _ = self.run_cli("--size", "1080x1920", "--safe-rect", "100,1200,285,85",
                                       "--font-family", "Arial", "--font-size", "50")
        self.assertEqual(code, 0, report)
        self.assertTrue(any("137 px exceeds the safe height 85 px" in warning
                            for warning in json.loads(report)["warnings"]))

    def test_missing_browser_reports_unverified_geometry_and_preserves_the_layer(self):
        with patch.object(MODULE, "chromium_executable", return_value=None):
            code, report, _ = self.run_cli("--size", "1080x1920", "--placement", "vertical-published")
        self.assertEqual(code, 0)
        self.assertTrue(any("unverified" in warning for warning in json.loads(report)["warnings"]))
        self.assertTrue((self.compositions / "captions-en.html").is_file())

    def test_line_wider_than_the_safe_width_is_warned(self):
        code, stdout, _ = self.run_cli(
            "--size",
            "1080x1920",
            "--safe-rect",
            "400,300,280,1000",
            "--font-size",
            "60",
        )
        self.assertEqual(code, 0)
        warnings = json.loads(stdout)["warnings"]
        self.assertTrue(any("safe width" in warning for warning in warnings))

    def test_failure_in_a_later_language_writes_no_files(self):
        code, _, stderr = self.run_cli(
            "--size",
            "1080x1920",
            "--placement",
            "vertical-published",
            languages=("en", "fr"),
        )
        self.assertEqual(code, 2)
        self.assertIn("no fr text", stderr)
        self.assertFalse(self.out.exists())
        self.assertEqual(list(self.compositions.iterdir()), [])

    def test_existing_layer_is_not_overwritten_without_the_flag(self):
        arguments = ("--size", "1080x1920", "--placement", "vertical-published")
        self.assertEqual(self.run_cli(*arguments)[0], 0)
        code, _, stderr = self.run_cli(*arguments)
        self.assertEqual(code, 2)
        self.assertIn("exists", stderr)
        self.assertEqual(self.run_cli(*arguments, "--overwrite")[0], 0)

    def test_symlinked_composition_directory_prevents_sidecar_writes(self):
        redirect = self.directory / "redirect"
        redirect.symlink_to(self.compositions, target_is_directory=True)
        code, _, stderr = self.run_cli(
            "--size", "1080x1920", "--placement", "vertical-published",
            "--composition-dir", str(redirect), "--overwrite",
        )
        self.assertEqual(code, 2)
        self.assertIn("symlink", stderr)
        self.assertFalse(self.out.exists())
        self.assertEqual(list(self.compositions.iterdir()), [])

    def test_repository_platform_data_resolves_a_published_placement(self):
        layout = MODULE.resolve_layout(
            "1080x1920", "meta-instagram-reels", None, MODULE.DEFAULT_PLATFORMS
        )
        self.assertEqual(
            (layout.x, layout.y, layout.safe_width, layout.safe_height),
            (65, 269, 950, 979),
        )


if __name__ == "__main__":
    unittest.main()
