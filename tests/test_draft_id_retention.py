import copy
import json
import sys
import unittest
from concurrent.futures import Future, ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import test_native_draft

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/scripts"))
import operation_store
import validate_request


class DraftIdRetentionTests(unittest.TestCase):
    setUp = test_native_draft.NativeDraftTests.setUp
    argv = test_native_draft.NativeDraftTests.argv
    request = test_native_draft.NativeDraftTests.request
    write_selection = test_native_draft.NativeDraftTests.write_selection

    def prepare(self, name="draft-one", version=1):
        if version == 2:
            (self.root / "project.md").write_text("---\nreview_mode: default\n---\n")
            (self.root / "studio").mkdir(exist_ok=True)
        request = self.request({"resolution": "480p", "draft": True})
        request.update(operation_id=name, asset_id=name)
        operation_store.prepare_operation(self.root, request, self.caps, None, [])
        return request

    def record(self, name="draft-one"):
        return next(
            record for record in operation_store.read_registry(self.root / "task_ids.json")["tasks"]
            if record["operation_id"] == name
        )

    def acknowledge(self, name="draft-one", task_id="provider-draft-one"):
        operation_store.transition_operation(self.root, name, "prepared", "submitting")
        operation_store.transition_operation(
            self.root, name, "submitting", "acknowledged", task_id, "running"
        )

    def dispatch(self, provider):
        ready = Future()
        ready.set_result(None)
        return operation_store.dispatch_ready(self.root, {ready: "draft-one"}, 1, provider)

    def test_terminal_updates_cannot_erase_or_replace_an_acknowledged_id(self):
        for version in (1, 2):
            with self.subTest(version=version):
                self.setUp()
                self.prepare(version=version)
                self.acknowledge()
                before = (self.root / "task_ids.json").read_bytes()
                for task_id in ("", " ", "\t\n", "replacement", False, 0, [], {}):
                    with self.subTest(task_id=task_id), self.assertRaises(ValueError):
                        operation_store.transition_operation(
                            self.root, "draft-one", "acknowledged", "terminal",
                            task_id, "failed",
                        )
                    self.assertEqual((self.root / "task_ids.json").read_bytes(), before)

    def test_first_acknowledgment_requires_a_nonblank_string(self):
        self.prepare()
        operation_store.transition_operation(self.root, "draft-one", "prepared", "submitting")
        before = (self.root / "task_ids.json").read_bytes()
        for task_id in (None, "", " ", "\n", False, 0, [], {}):
            with self.subTest(task_id=task_id), self.assertRaises(ValueError):
                operation_store.transition_operation(
                    self.root, "draft-one", "submitting", "acknowledged", task_id
                )
            self.assertEqual((self.root / "task_ids.json").read_bytes(), before)

    def test_poll_timeout_failure_expiry_and_rejection_keep_original_identity(self):
        for status in ("failed", "moderation_rejected", "cancelled", "expired", "succeeded"):
            with self.subTest(status=status):
                self.setUp()
                original = self.prepare()
                self.acknowledge()
                operation_store.transition_operation(
                    self.root, "draft-one", "acknowledged", "acknowledged",
                    provider_task_id=None,
                )
                operation_store.transition_operation(
                    self.root, "draft-one", "acknowledged", "terminal",
                    provider_status=status,
                )
                record = self.record()
                self.assertEqual(record["provider_task_id"], "provider-draft-one")
                self.assertEqual(record["provider_status"], status)
                for key in ("params", "request_sha256", "prompt_sha256", "references", "review_status"):
                    self.assertEqual(record[key], original[key])
                before = (self.root / "task_ids.json").read_bytes()
                with self.assertRaises(ValueError):
                    operation_store.transition_operation(
                        self.root, "draft-one", "terminal", "submitting"
                    )
                with self.assertRaises(ValueError):
                    self.prepare()
                self.assertEqual((self.root / "task_ids.json").read_bytes(), before)
                self.prepare("draft-retry")
                self.acknowledge("draft-retry", "provider-draft-retry")
                self.assertEqual(self.record(), record)
                self.assertEqual(self.record("draft-retry")["provider_task_id"], "provider-draft-retry")

    def test_dispatch_persists_before_poll_or_review_and_survives_caller_failure(self):
        self.prepare()

        def provider(name):
            self.assertEqual(self.record(name)["submission_status"], "submitting")
            return "provider-draft-one", "running"

        pending = self.dispatch(provider)
        self.assertEqual(next(pending), ("draft-one", "acknowledged"))
        before = copy.deepcopy(self.record())
        with self.assertRaises(TimeoutError):
            self.assertEqual(before["provider_task_id"], "provider-draft-one")
            raise TimeoutError("fixture poll timeout before review")
        pending.close()
        self.assertEqual(self.record(), before)

    def test_invalid_provider_status_does_not_discard_the_returned_id(self):
        self.prepare()
        with self.assertRaises(ValueError):
            list(self.dispatch(lambda _: ("provider-draft-one", {"unexpected": "status"})))
        record = self.record()
        self.assertEqual(record["provider_task_id"], "provider-draft-one")
        self.assertEqual(record["submission_status"], "acknowledged")
        self.assertIsNone(record["provider_status"])
        operation_store.transition_operation(
            self.root, "draft-one", "acknowledged", "terminal", provider_status="failed"
        )
        self.assertEqual(self.record()["provider_task_id"], "provider-draft-one")

    def test_missing_status_and_opaque_long_id_are_retained_exactly(self):
        self.prepare()
        task_id = "opaque-provider-id:" + "x" * 8192
        self.assertEqual(
            list(self.dispatch(lambda _: (task_id, None))),
            [("draft-one", "acknowledged")],
        )
        self.assertEqual(self.record()["provider_task_id"], task_id)
        self.assertIsNone(self.record()["provider_status"])

    def test_acknowledgment_write_failure_stops_dispatch_and_exposes_recovery_id(self):
        self.prepare()
        calls = []
        original_replace = operation_store.replace_registry

        def fail_acknowledgment(path, registry):
            if registry["tasks"][0]["provider_task_id"] is not None:
                raise OSError("fixture disk failure")
            original_replace(path, registry)

        def provider(name):
            calls.append(name)
            return "provider-draft-one", "running"

        with (
            patch.object(operation_store, "replace_registry", side_effect=fail_acknowledgment),
            self.assertRaisesRegex(ValueError, "provider-draft-one.*without resubmitting"),
        ):
            list(self.dispatch(provider))
        self.assertEqual(self.record()["submission_status"], "submitting")
        with self.assertRaisesRegex(ValueError, "stale"):
            list(self.dispatch(provider))
        self.assertEqual(calls, ["draft-one"])
        operation_store.transition_operation(
            self.root, "draft-one", "submitting", "acknowledged", "provider-draft-one"
        )
        self.assertEqual(self.record()["provider_task_id"], "provider-draft-one")

    def test_write_error_after_replace_retains_id_and_requires_reconciliation(self):
        self.prepare()
        original_replace = operation_store.replace_registry

        def fail_after_acknowledgment(path, registry):
            original_replace(path, registry)
            if registry["tasks"][0]["provider_task_id"] is not None:
                raise OSError("fixture directory sync failure after replace")

        with (
            patch.object(operation_store, "replace_registry", side_effect=fail_after_acknowledgment),
            self.assertRaisesRegex(ValueError, "provider-draft-one.*without resubmitting"),
        ):
            list(self.dispatch(lambda _: ("provider-draft-one", "running")))
        self.assertEqual(self.record()["provider_task_id"], "provider-draft-one")
        self.assertEqual(self.record()["submission_status"], "acknowledged")
        with self.assertRaisesRegex(ValueError, "stale"):
            list(self.dispatch(lambda _: self.fail("must not resubmit")))
        operation_store.transition_operation(
            self.root, "draft-one", "acknowledged", "acknowledged", provider_status="running"
        )
        self.assertEqual(self.record()["provider_task_id"], "provider-draft-one")

    def test_recovered_id_is_saved_even_when_submission_inputs_have_changed(self):
        self.prepare(version=2)
        operation_store.transition_operation(self.root, "draft-one", "prepared", "submitting")
        operation_store.transition_operation(self.root, "draft-one", "submitting", "submission_unknown")
        (self.root / "prompt.md").write_text("Edited after submission, not reusable.\n")
        (self.root / "project.md").write_text("---\nreview_mode: invalid\n---\n")
        operation_store.transition_operation(
            self.root, "draft-one", "submission_unknown", "acknowledged", "provider-recovered"
        )
        self.assertEqual(self.record()["provider_task_id"], "provider-recovered")

    def test_competing_operations_cannot_claim_the_same_provider_id(self):
        for name in ("draft-one", "draft-two"):
            self.prepare(name)
            operation_store.transition_operation(self.root, name, "prepared", "submitting")

        def acknowledge(name):
            try:
                operation_store.transition_operation(
                    self.root, name, "submitting", "acknowledged", "shared-provider-id"
                )
            except ValueError:
                return None
            return name

        with ThreadPoolExecutor(max_workers=2) as workers:
            winners = [name for name in workers.map(acknowledge, ("draft-one", "draft-two")) if name]
        self.assertEqual(len(winners), 1)
        loser = "draft-two" if winners[0] == "draft-one" else "draft-one"
        self.assertIsNone(self.record(loser)["provider_task_id"])
        operation_store.transition_operation(
            self.root, winners[0], "acknowledged", "acknowledged", "shared-provider-id"
        )
        self.assertEqual(self.record(winners[0])["provider_task_id"], "shared-provider-id")

    def test_editorial_rejection_and_superseding_selection_do_not_remove_attempts(self):
        self.prepare()
        self.acknowledge()
        operation_store.transition_operation(
            self.root, "draft-one", "acknowledged", "terminal", provider_status="succeeded"
        )
        path = self.root / "task_ids.json"
        registry = json.loads(path.read_text())
        registry["tasks"][0]["review_status"] = "rejected"
        path.write_text(json.dumps(registry))
        rejected = self.record()
        self.prepare("draft-replacement")
        self.acknowledge("draft-replacement", "provider-replacement")
        operation_store.transition_operation(
            self.root, "draft-replacement", "acknowledged", "terminal", provider_status="succeeded"
        )
        self.write_selection(self.record("draft-replacement"))
        before = path.read_bytes()
        invalid_final = self.request({"draft_task_id": "provider-draft-one", "resolution": "1080p"})
        self.assertTrue(validate_request.draft_promotion_findings(self.root, invalid_final))
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(self.record(), rejected)
        self.assertEqual(self.record("draft-replacement")["provider_task_id"], "provider-replacement")

    def test_promotion_expiry_rejects_reuse_without_removing_the_draft_id(self):
        fixture = test_native_draft.NativeDraftTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        source = fixture.profiled_source()
        completed = datetime.now(UTC) - timedelta(hours=2)
        source["extensions"]["provider_completed_at"] = completed.isoformat()
        fixture.write_registry(source)
        final = fixture.request({"draft_task_id": source["provider_task_id"], "resolution": "1080p"})
        final["extensions"]["execution_profile"] = copy.deepcopy(source["extensions"]["execution_profile"])
        fixture.rehash(final)
        before = (fixture.root / "task_ids.json").read_bytes()
        findings = validate_request.draft_promotion_findings(fixture.root, final)
        self.assertIn("expired", str(findings))
        self.assertEqual((fixture.root / "task_ids.json").read_bytes(), before)
        self.assertEqual(
            operation_store.read_registry(fixture.root / "task_ids.json")["tasks"][0]["provider_task_id"],
            source["provider_task_id"],
        )

    def test_final_uses_original_selected_draft_without_replacing_prior_attempts(self):
        self.prepare()
        self.acknowledge()
        operation_store.transition_operation(
            self.root, "draft-one", "acknowledged", "terminal", provider_status="succeeded"
        )
        original = self.record()
        self.write_selection(original)
        self.prepare("draft-alternative")
        self.acknowledge("draft-alternative", "provider-alternative")
        operation_store.transition_operation(
            self.root, "draft-alternative", "acknowledged", "terminal", provider_status="failed"
        )
        final = self.request({"draft_task_id": original["provider_task_id"], "resolution": "1080p"})
        final.update(operation_id="final-one", asset_id="final-one")
        operation_store.prepare_operation(self.root, final, self.caps, None, [])
        self.acknowledge("final-one", "provider-final-one")
        operation_store.transition_operation(
            self.root, "final-one", "acknowledged", "terminal", provider_status="succeeded"
        )
        self.assertEqual(self.record(), original)
        self.assertEqual(self.record("final-one")["params"]["draft_task_id"], "provider-draft-one")
        self.assertEqual(self.record("final-one")["provider_task_id"], "provider-final-one")
        self.assertEqual(self.record("draft-alternative")["provider_task_id"], "provider-alternative")
        self.assertEqual(validate_request.draft_promotion_findings(self.root, final), [])
        registry = json.loads((self.root / "task_ids.json").read_text())
        self.assertEqual(len(registry["tasks"]), 3)


if __name__ == "__main__":
    unittest.main()
