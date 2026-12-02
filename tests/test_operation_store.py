import json
import subprocess
import sys
import unittest
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from threading import Event, Thread
from unittest.mock import patch

import test_request_validation as fixtures

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/scripts"))
import operation_store


class OperationStoreTests(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.RequestValidationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.root, self.request, self.caps = fixture.root, fixture.request, fixture.caps
        self.review = {
            "schema_version": 1,
            "request_sha256": self.request["request_sha256"],
            "reviewer_status": "complete",
            "checks": [
                {
                    "rule_id": "asset.visible_consistency",
                    "status": "pass",
                    "evidence": "Fixture inspected",
                }
            ],
        }

    def prepare(self):
        return operation_store.prepare_operation(
            self.root,
            self.request,
            self.caps,
            self.review,
            ["asset.visible_consistency"],
        )

    def initialize_canvas(self):
        generator = (
            Path(__file__).resolve().parents[1]
            / ".agents/skills/showcase-html/scripts/generate_showcase.py"
        )
        result = subprocess.run(
            [sys.executable, str(generator), str(self.root), "--init"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def prepare_v2(self):
        fixture = fixtures.RequestValidationTests()
        fixture.root, fixture.request = self.root, self.request
        fixture.prepare_v2()
        self.review["request_sha256"] = self.request["request_sha256"]
        self.initialize_canvas()

    def test_prepared_operation_is_durable_and_unique(self):
        self.prepare()
        self.assertEqual(
            json.loads((self.root / "task_ids.json").read_text())["tasks"][0],
            self.request,
        )
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertEqual(
            len(json.loads((self.root / "task_ids.json").read_text())["tasks"]), 1
        )

    def test_ready_shot_submits_while_an_unrelated_preflight_is_waiting(self):
        ready_submitted = Event()
        calls = []

        def preflight(name, waits=False):
            if waits:
                self.assertTrue(ready_submitted.wait(timeout=5))
            request = dict(self.request, asset_id=name, operation_id=name)
            operation_store.prepare_operation(self.root, request, self.caps, self.review, [])

        def provider(name):
            calls.append(name)
            if name == "ready":
                ready_submitted.set()
            return f"task-{name}", "accepted"

        with ThreadPoolExecutor(max_workers=2) as workers:
            preflights = {workers.submit(preflight, "slow", True): "slow",
                          workers.submit(preflight, "ready"): "ready"}
            results = list(operation_store.dispatch_ready(self.root, preflights, 2, provider))
        self.assertEqual(results, [("ready", "acknowledged"), ("slow", "acknowledged")])
        self.assertEqual(calls, ["ready", "slow"])
        with self.assertRaisesRegex(ValueError, "stale"):
            operation_store.transition_operation(self.root, "ready", "prepared", "submitting", max_in_flight=2)

    def test_failed_preflight_does_not_consume_capacity_or_block_a_ready_peer(self):
        failed, ready = Future(), Future()
        failed.set_exception(ValueError("required shared reference missing"))
        self.prepare()
        ready.set_result(None)
        calls = []
        def provider(name):
            calls.append(name)
            return "task-one", "accepted"
        results = dict(operation_store.dispatch_ready(self.root, {failed: "missing-input", ready: "fixture-operation"},
                                                      1, provider))
        self.assertEqual(results, {"missing-input": "preflight_failed", "fixture-operation": "acknowledged"})
        self.assertEqual(calls, ["fixture-operation"])

    def test_previously_cancelled_preflight_finishes_alongside_ready_peer(self):
        self.check_queued_cancellation(already_cancelled=True)

    def test_preflight_cancelled_while_dispatching_finishes_alongside_ready_peer(self):
        self.check_queued_cancellation(already_cancelled=False)

    def check_queued_cancellation(self, already_cancelled):
        release_worker, worker_started = Event(), Event()

        def hold_worker():
            worker_started.set()
            release_worker.wait(timeout=5)

        with ThreadPoolExecutor(max_workers=1) as executor:
            executor.submit(hold_worker)
            self.assertTrue(worker_started.wait(timeout=3))
            queued = executor.submit(lambda: None)
            if already_cancelled:
                executor.shutdown(wait=False, cancel_futures=True)
            ready = Future()
            ready.set_result(None)
            operation = "ready-peer"
            operation_store.prepare_operation(
                self.root, dict(self.request, asset_id=operation, operation_id=operation),
                self.caps, self.review, [],
            )
            calls = []

            def provider(name):
                calls.append(name)
                if not already_cancelled:
                    executor.shutdown(wait=False, cancel_futures=True)
                return f"task-{name}", "accepted"

            result = Future()

            def collect():
                try:
                    result.set_result(dict(operation_store.dispatch_ready(
                        self.root, {queued: "queued", ready: operation}, 2, provider
                    )))
                except (OSError, ValueError) as error:
                    result.set_exception(error)

            Thread(target=collect, daemon=True).start()
            try:
                self.assertEqual(result.result(timeout=3),
                                 {"queued": "preflight_failed", operation: "acknowledged"})
                self.assertEqual(calls, [operation])
            finally:
                release_worker.set()

    def test_lost_acknowledgment_holds_for_reconciliation_and_cannot_submit_twice(self):
        ready = Future()
        ready.set_result(None)
        self.prepare()
        calls = []
        def provider(name):
            calls.append(name)
            raise TimeoutError("reply lost")
        work = {ready: "fixture-operation"}
        with self.assertRaises(TimeoutError):
            list(operation_store.dispatch_ready(self.root, work, 1, provider))
        record = json.loads((self.root / "task_ids.json").read_text())["tasks"][0]
        self.assertEqual(record["submission_status"], "submission_unknown")
        with self.assertRaisesRegex(ValueError, "stale"):
            list(operation_store.dispatch_ready(self.root, work, 1, provider))
        self.assertEqual(calls, ["fixture-operation"])

    def test_competing_claims_share_one_slot_and_uncertain_work_keeps_its_slot(self):
        for name in ("alpha", "bravo"):
            operation_store.prepare_operation(self.root, dict(self.request, asset_id=name, operation_id=name),
                                              self.caps, self.review, [])
        def claim(name):
            try:
                operation_store.transition_operation(self.root, name, "prepared", "submitting", max_in_flight=1)
            except operation_store.CapacityUnavailable:
                return False
            return True
        with ThreadPoolExecutor(max_workers=2) as workers:
            wins = list(workers.map(claim, ("alpha", "bravo")))
        self.assertEqual(sum(wins), 1)
        first, other = ("alpha", "bravo") if wins[0] else ("bravo", "alpha")
        operation_store.transition_operation(self.root, first, "submitting", "submission_unknown")
        self.assertFalse(claim(other))
        operation_store.transition_operation(self.root, first, "submission_unknown", "terminal",
                                             provider_task_id="known", provider_status="succeeded")
        (self.root / "image.png").write_bytes(b"changed selection")
        with self.assertRaisesRegex(ValueError, "hash|changed"):
            claim(other)

    def test_invalid_preflight_never_creates_registry(self):
        self.request["references"][0]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def test_versioned_canvas_rejects_new_or_pending_version_one_operation(self):
        canvas = {"canvas": {"approvalContractVersion": 1}}
        (self.root / "showcase.json").write_text(json.dumps(canvas))
        with self.assertRaisesRegex(ValueError, "version-2 generation request"):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())
        (self.root / "showcase.json").unlink()
        self.prepare()
        (self.root / "showcase.json").write_text(json.dumps(canvas))
        with self.assertRaisesRegex(ValueError, "version-2 generation request"):
            operation_store.transition_operation(
                self.root, "fixture-operation", "prepared", "submitting"
            )

    def test_explicit_approval_mode_rejects_version_one_without_canvas(self):
        (self.root / "project.md").write_text(
            "---\napproval_mode: approve_for_me\n---\n"
        )
        with self.assertRaisesRegex(ValueError, "version-2 generation request"):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def test_v2_missing_canvas_blocks_preparation(self):
        self.prepare_v2()
        (self.root / "showcase.json").unlink()
        with self.assertRaisesRegex(ValueError, "showcase.json"):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def remove_canvas_and_add_studio(self):
        (self.root / "showcase.json").unlink()
        (self.root / "index.html").unlink()
        (self.root / "studio").mkdir()

    def test_v2_studio_project_prepares_and_submits_without_canvas(self):
        self.prepare_v2()
        self.remove_canvas_and_add_studio()
        self.prepare()
        record = json.loads((self.root / "task_ids.json").read_text())["tasks"][0]
        self.assertEqual(record["submission_status"], "prepared")
        operation_store.transition_operation(
            self.root, "fixture-operation", "prepared", "submitting"
        )
        record = json.loads((self.root / "task_ids.json").read_text())["tasks"][0]
        self.assertEqual(record["submission_status"], "submitting")

    def test_v2_studio_directory_does_not_waive_a_stale_canvas(self):
        self.prepare_v2()
        (self.root / "studio").mkdir()
        (self.root / "index.html").unlink()
        with self.assertRaisesRegex(ValueError, "Missing generated production canvas"):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def test_v2_studio_symlink_does_not_waive_the_canvas(self):
        self.prepare_v2()
        (self.root / "showcase.json").unlink()
        (self.root / "index.html").unlink()
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        (self.root / "studio").symlink_to(elsewhere, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "showcase.json"):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def test_v2_studio_file_does_not_waive_the_canvas(self):
        self.prepare_v2()
        (self.root / "showcase.json").unlink()
        (self.root / "index.html").unlink()
        (self.root / "studio").write_text("not a directory")
        with self.assertRaisesRegex(ValueError, "showcase.json"):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def test_v2_invalid_canvas_blocks_preparation(self):
        self.prepare_v2()
        (self.root / "showcase.json").write_text("{")
        with self.assertRaisesRegex(ValueError, "Invalid production canvas"):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def test_v2_missing_html_blocks_preparation(self):
        self.prepare_v2()
        (self.root / "index.html").unlink()
        with self.assertRaisesRegex(ValueError, "Missing generated production canvas"):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def test_v2_stale_html_blocks_preparation(self):
        self.prepare_v2()
        canvas_path = self.root / "showcase.json"
        canvas = json.loads(canvas_path.read_text())
        canvas["lede"] = "Updated after HTML generation"
        canvas_path.write_text(json.dumps(canvas))
        with self.assertRaisesRegex(ValueError, "stale"):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def test_v2_stale_html_blocks_submission_without_changing_registry(self):
        self.prepare_v2()
        self.prepare()
        before = (self.root / "task_ids.json").read_bytes()
        (self.root / "index.html").write_text("invalid generated HTML")
        with self.assertRaisesRegex(ValueError, "embedded showcase data"):
            operation_store.transition_operation(
                self.root, "fixture-operation", "prepared", "submitting"
            )
        self.assertEqual((self.root / "task_ids.json").read_bytes(), before)

    def test_v2_missing_canvas_blocks_submission_without_changing_registry(self):
        self.prepare_v2()
        self.prepare()
        before = (self.root / "task_ids.json").read_bytes()
        (self.root / "showcase.json").unlink()
        with self.assertRaisesRegex(ValueError, "showcase.json"):
            operation_store.transition_operation(
                self.root, "fixture-operation", "prepared", "submitting"
            )
        self.assertEqual((self.root / "task_ids.json").read_bytes(), before)

    def test_unknown_outcome_cannot_return_to_prepared(self):
        self.prepare()
        operation_store.transition_operation(
            self.root, "fixture-operation", "prepared", "submitting"
        )
        operation_store.transition_operation(
            self.root, "fixture-operation", "submitting", "submission_unknown"
        )
        with self.assertRaises(ValueError):
            operation_store.transition_operation(
                self.root, "fixture-operation", "submission_unknown", "prepared"
            )
        operation_store.transition_operation(
            self.root,
            "fixture-operation",
            "submission_unknown",
            "acknowledged",
            provider_task_id="provider-1",
        )
        data = json.loads((self.root / "task_ids.json").read_text())["tasks"][0]
        self.assertEqual(data["provider_task_id"], "provider-1")
        self.assertEqual(data["review_status"], "not_started")

    def test_concurrent_duplicate_prepare_has_one_winner(self):
        def attempt():
            try:
                self.prepare()
                return True
            except ValueError:
                return False

        with ThreadPoolExecutor(max_workers=2) as workers:
            outcomes = list(workers.map(lambda _: attempt(), range(2)))
        self.assertEqual(sorted(outcomes), [False, True])
        self.assertEqual(
            len(json.loads((self.root / "task_ids.json").read_text())["tasks"]), 1
        )

    def test_failed_atomic_write_preserves_existing_registry(self):
        self.prepare()
        before = (self.root / "task_ids.json").read_bytes()
        with (
            patch.object(
                operation_store.os,
                "replace",
                side_effect=OSError("injected write failure"),
            ),
            self.assertRaises(OSError),
        ):
            operation_store.transition_operation(
                self.root, "fixture-operation", "prepared", "submitting"
            )
        self.assertEqual((self.root / "task_ids.json").read_bytes(), before)
        self.assertEqual(list(self.root.glob(".task_ids-*.tmp")), [])

    def test_stale_transition_and_legacy_registry_are_preserved(self):
        self.prepare()
        before = (self.root / "task_ids.json").read_bytes()
        with self.assertRaises(ValueError):
            operation_store.transition_operation(
                self.root, "fixture-operation", "submitting", "submission_unknown"
            )
        self.assertEqual((self.root / "task_ids.json").read_bytes(), before)
        legacy = {"tasks": [{"task_id": "keep-existing"}]}
        (self.root / "task_ids.json").write_text(json.dumps(legacy))
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertEqual(json.loads((self.root / "task_ids.json").read_text()), legacy)

    def test_v2_operation_preparation_and_submission_recheck_project_mode(self):
        self.prepare_v2()
        self.prepare()
        record = json.loads((self.root / "task_ids.json").read_text())["tasks"][0]
        self.assertEqual(record["schema_version"], 2)
        (self.root / "project.md").write_text(
            "---\napproval_mode: ask_for_approval\n---\n"
        )
        with self.assertRaisesRegex(ValueError, "approval mode or project.md changed"):
            operation_store.transition_operation(
                self.root, "fixture-operation", "prepared", "submitting"
            )
        self.assertEqual(
            json.loads((self.root / "task_ids.json").read_text())["tasks"][0][
                "submission_status"
            ],
            "prepared",
        )

    def test_v2_stale_project_blocks_preparation_without_writing_registry(self):
        self.prepare_v2()
        (self.root / "project.md").write_text(
            "---\napproval_mode: ask_for_approval\n---\n"
        )
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertFalse((self.root / "task_ids.json").exists())

    def test_v2_changed_selection_after_prepare_blocks_submission(self):
        self.prepare_v2()
        self.prepare()
        (self.root / "image.png").write_bytes(b"changed after preparation")
        with self.assertRaisesRegex(ValueError, "Reference content changed"):
            operation_store.transition_operation(
                self.root, "fixture-operation", "prepared", "submitting"
            )
        self.assertEqual(
            json.loads((self.root / "task_ids.json").read_text())["tasks"][0][
                "submission_status"
            ],
            "prepared",
        )


if __name__ == "__main__":
    unittest.main()
