import copy
import json
import sys
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

import test_native_draft
from test_seedance_capability_profiles import profile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/scripts"))
import operation_store
import prepare_request
import validate_request

REGULAR = "dreamina-seedance-2-6-261215"
FLASH = "dreamina-seedance-2-6-flash-261215"
FUTURE = "fixture-seedance-future"


class ExecutionStageTests(unittest.TestCase):
    setUp = test_native_draft.NativeDraftTests.setUp
    argv = test_native_draft.NativeDraftTests.argv
    write_selection = test_native_draft.NativeDraftTests.write_selection

    def evidence(self, model=REGULAR):
        return {
            **profile(), "provider": "modelark", "model": model,
            "parameters": self.caps["parameters"], "transport": "seed-mcp",
        }

    def prepare(self, evidence, stage, params=None, *, register=False, extra=()):
        (self.root / "caps.json").write_text(json.dumps(evidence))
        argv = self.argv(params or {"resolution": "720p"}, evidence["model"])
        argv[argv.index("generate")] = evidence["operations"][0]
        argv += ["--capabilities", "caps.json", "--transport", "seed-mcp", "--write"]
        if evidence.get("schema_version") == 2:
            argv += ["--expected-provider", "modelark", "--expected-tool-schema-revision", "fixture-r1"]
        if stage:
            argv += ["--execution-stage", stage]
        if register:
            argv += ["--register"]
        return prepare_request.run(prepare_request.parser().parse_args([*argv, *extra]))

    def assert_blocked(self, *args, **kwargs):
        files = [self.root / "requests/request_cup_t01.json", self.root / "task_ids.json"]
        before = [p.read_bytes() if p.exists() else None for p in files]
        _, findings = self.prepare(*args, **kwargs)
        self.assertTrue(findings)
        self.assertEqual(before, [p.read_bytes() if p.exists() else None for p in files])

    def test_nonlegacy_requires_bound_evidence_before_writing(self):
        for model in (REGULAR, FLASH, FUTURE, "seedance-2-50"):
            for operation in ("generate", "seedance_create_task"):
                with self.subTest(model=model, operation=operation):
                    self.assert_blocked({**self.caps, "model": model, "operations": [operation]}, None)

    def test_unknown_stage_support_and_false_native_profiles_fail_before_writes(self):
        for model in (REGULAR, FLASH, FUTURE):
            evidence = self.evidence(model)
            self.assert_blocked(evidence, None)
            self.assert_blocked(evidence, "direct_final")
            self.assert_blocked(evidence, "ordinary_final")
            for support in ("unsupported", "unknown"):
                self.assert_blocked({**evidence, "support": support}, "ordinary_preview")
            self.assert_blocked({**evidence, "operation": "seedance_create_task",
                                 "operations": ["seedance_create_task"]}, "ordinary_preview")
        for model in (REGULAR, FLASH, "dreamina-seedance-2-5-flash-261115"):
            evidence = self.evidence(model)
            evidence["access"] = {"status": "verified", "project_scoped": True, "source": "fixture"}
            for resolution in ("480p", "720p"):
                controls = {"resolution": resolution, "draft": True}
                evidence["preview"] = {"kind": "native_draft", "support": "verified", "params": controls}
                self.assert_blocked(evidence, "native_draft", controls, register=True)
            if model != "dreamina-seedance-2-5-flash-261115":
                evidence["preview"] = {"kind": "ordinary", "support": "verified", "params": {"resolution": "480p"}}
                self.assert_blocked(evidence, "ordinary_preview", {"resolution": "480p"})

    def test_explicit_access_denial_blocks_even_when_the_operation_is_verified(self):
        evidence = self.evidence()
        evidence["access"] = {"status": "unsupported", "project_scoped": True, "source": "fixture"}
        self.assert_blocked(evidence, "ordinary_preview", register=True)

    def test_explicit_duration_requires_support_and_an_allowed_value(self):
        evidence = self.evidence()
        evidence["parameters"]["duration"] = {"type": "number", "minimum": 2.5, "maximum": 12}
        params = {"resolution": "720p", "duration": 3.25}
        self.assert_blocked({**evidence, "duration": {"support": "unknown"}}, "ordinary_preview", params)
        self.assert_blocked(evidence, "ordinary_preview", {**params, "duration": 15})
        result, findings = self.prepare(evidence, "ordinary_preview", params)
        self.assertEqual(findings, [])
        self.assertEqual(json.loads((self.root / result["path"]).read_text())["params"], params)

    def test_adopted_legacy_operation_is_never_dispatchable(self):
        historical = {**self.caps, "model": REGULAR, "operations": ["seedance_create_task"]}
        result, findings = self.prepare(
            historical, None, register=True, extra=["--adopt-provider-task-id", "already-accepted"],
        )
        self.assertEqual(findings, [])
        registry = self.root / "task_ids.json"
        record = json.loads(registry.read_text())["tasks"][0]
        self.assertEqual(record["submission_status"], "acknowledged")
        self.assertEqual(record["provider_task_id"], "already-accepted")
        self.assertEqual(record["operation"], "seedance_create_task")
        self.assertEqual(record["request_sha256"], validate_request.compute_request_hash(
            (self.root / "prompt.md").read_bytes(), [], REGULAR, "seedance_create_task", {"resolution": "720p"},
        ))
        with self.assertRaises(ValueError):
            operation_store.transition_operation(self.root, result["registered"], "prepared", "submitting")

    def test_expired_profile_only_allows_existing_task_recovery(self):
        evidence = self.evidence()
        evidence.update(verified_at="2025-01-01T00:00:00Z", valid_until="2025-01-02T00:00:00Z")
        self.assert_blocked(evidence, "ordinary_preview", register=True)
        _, findings = self.prepare(
            evidence, None, register=True, extra=["--adopt-provider-task-id", "old-task"],
        )
        self.assertEqual(findings, [])
        record = json.loads((self.root / "task_ids.json").read_text())["tasks"][0]
        self.assertEqual(record["submission_status"], "acknowledged")
        self.assertNotIn("execution_stage", record["extensions"])

    def test_direct_final_and_preview_remain_distinct_and_hash_bound(self):
        evidence = self.evidence()
        evidence["workspace_policy"]["preview_required"] = False
        for extra in ({"draft": False}, {"draft_task_id": "ordinary-source"}):
            self.assert_blocked(evidence, "direct_final", {"resolution": "720p", **extra})
        self.assert_blocked(evidence, "ordinary_preview", {"resolution": "1080p"})
        result, findings = self.prepare(evidence, "direct_final", register=True)
        self.assertEqual(findings, [])
        registry = self.root / "task_ids.json"
        record = json.loads(registry.read_text())["tasks"][0]
        self.assertEqual(record["extensions"]["execution_stage"], "direct_final")
        self.assertEqual(record["params"], {"resolution": "720p"})
        record["extensions"]["execution_stage"] = "ordinary_preview"
        registry.write_text(json.dumps({"schema_version": 1, "tasks": [record]}))
        before = registry.read_bytes()
        with self.assertRaises(ValueError):
            operation_store.transition_operation(self.root, result["registered"], "prepared", "submitting")
        self.assertEqual(registry.read_bytes(), before)

    def test_flash_needs_verified_project_access_and_matching_transport(self):
        evidence = self.evidence(FLASH)
        self.assert_blocked(evidence, "ordinary_preview")
        evidence["access"] = {"status": "verified", "project_scoped": False, "source": "fixture"}
        self.assert_blocked(evidence, "ordinary_preview")
        evidence["access"]["project_scoped"] = True
        self.assert_blocked({**evidence, "transport": "ark-mcp"}, "ordinary_preview")
        result, findings = self.prepare(evidence, "ordinary_preview", register=True)
        self.assertEqual(findings, [])
        operation_store.transition_operation(self.root, result["registered"], "prepared", "submitting")

    def test_future_native_promotion_uses_exact_controls_and_expiry(self):
        evidence = self.evidence(FUTURE)
        params = {"resolution": "720p", "draft": True}
        self.assert_blocked(evidence, "native_draft", params)
        evidence["preview"] = {"support": "verified", "kind": "native_draft", "params": params}
        _, findings = self.prepare(
            evidence, "native_draft", params, extra=["--asset", "cup_native_only"],
        )
        self.assertEqual(findings, [])
        self.assert_blocked(evidence, "promotion", {"resolution": "1080p", "draft_task_id": "selected-task"})
        evidence["promotion"] = {"support": "verified", "max_age_seconds": 360, "resolutions": ["1080p"]}
        result, findings = self.prepare(evidence, "native_draft", params, register=True)
        self.assertEqual(findings, [])
        operation_store.transition_operation(self.root, result["registered"], "prepared", "submitting")
        now = datetime.now(UTC)
        operation_store.transition_operation(
            self.root, result["registered"], "submitting", "terminal",
            provider_task_id="selected-task", provider_status="succeeded", provider_completed_at=now.isoformat(),
        )
        registry = self.root / "task_ids.json"
        source = json.loads(registry.read_text())["tasks"][0]
        self.write_selection(source)
        output = {"resolution": "1080p", "draft_task_id": "selected-task"}
        extra = ["--asset", "cup_final", "--expected-output", "cup_final.mp4"]
        promoted, findings = self.prepare(evidence, "promotion", output, extra=extra, register=True)
        self.assertEqual(findings, [])
        document = json.loads(registry.read_text())
        stale = copy.deepcopy(document)
        stale["tasks"][0]["extensions"]["provider_completed_at"] = (now - timedelta(seconds=361)).isoformat()
        registry.write_text(json.dumps(stale))
        before = registry.read_bytes()
        with self.assertRaises(ValueError):
            operation_store.transition_operation(self.root, promoted["registered"], "prepared", "submitting")
        self.assertEqual(registry.read_bytes(), before)
        registry.write_text(json.dumps(document))
        operation_store.transition_operation(self.root, promoted["registered"], "prepared", "submitting")
