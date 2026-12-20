from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError
from seedance_constraints import constraint_error

SCHEMA_ROOT = Path(__file__).resolve().parents[1] / "contracts/schemas"
LEGACY_NATIVE_DRAFT_MODELS = frozenset({
    "dreamina-seedance-2-5-260628",
    "seedance-2.5",
    "seedance-2-5",
    "byteplus-seedance-2-5-premium-261001",
    "dreamina-seedance-2-5-premium-261001",
})
LEGACY_ORDINARY_MODELS = frozenset({
    "dreamina-seedance-2-0-260128",
    "dreamina-seedance-2-0-fast-260128",
    "dreamina-seedance-2-0-mini-260615",
    "seedance-2-0-fast",
})
EXECUTION_STAGES = ("ordinary_preview", "ordinary_final", "direct_final", "native_draft", "promotion")
DESTINATION_FIELDS = ("model", "provider", "operation", "transport", "tool_schema_revision")
INSPECTION_MODEL_ROLES = {
    "dola-seed-evolving": frozenset({"reference_image", "reference_video"}),
    "dola-seed-2-1-turbo-260628": frozenset({"reference_image", "reference_video"}),
    "seed-2-0-lite-260428": frozenset({"reference_audio"}),
}


@dataclass(frozen=True)
class Finding:
    rule_id: str
    message: str
    path: str = ""
    severity: str = "error"
    line: int = 0


@dataclass(frozen=True)
class RecoveryDecision:
    action: str
    task_id: str | None = None
    reason: str = ""


def contained_path(root: Path, value: str) -> Path:
    if (
        not isinstance(value, str)
        or not value
        or Path(value).is_absolute()
        or ".." in Path(value).parts
    ):
        raise ValueError("Expected a project-relative path without traversal")
    path = (root / value).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError("Path must resolve to an existing file within the project")
    return path


def schema_findings(value: Any, name: str) -> list[Finding]:
    schema = json.loads((SCHEMA_ROOT / name).read_text())
    if name == "generation-request.schema.json" and isinstance(value, dict):
        version = value.get("schema_version")
        if version in (1, 2):
            schema = schema["$defs"][f"requestV{version}"]
    return [
        Finding("schema.valid", error.message, ".".join(map(str, error.path)))
        for error in Draft202012Validator(
            schema, format_checker=FormatChecker()
        ).iter_errors(value)
    ]


def compute_request_hash(
    prompt_bytes: bytes,
    references: list[dict[str, Any]],
    model: str,
    operation: str,
    params: dict[str, Any],
    *,
    approval_mode: str | None = None,
    project_sha256: str | None = None,
    execution_profile: dict[str, Any] | None = None,
    execution_stage: str | None = None,
) -> str:
    body: dict[str, Any] = {
        "prompt_sha256": hashlib.sha256(prompt_bytes).hexdigest(),
        "model": model,
        "operation": operation,
        "params": params,
        "references": [
            {key: ref.get(key) for key in ("sha256", "role", "binding")}
            for ref in references
        ],
    }
    if approval_mode is not None or project_sha256 is not None:
        body["approval_mode"] = approval_mode
        body["project_sha256"] = project_sha256
        body["references"] = [
            {
                key: ref.get(key)
                for key in ("sha256", "role", "binding", "approval_evidence")
            }
            for ref in references
        ]
        for bound, reference in zip(body["references"], references, strict=True):
            if "inspection_evidence" in reference:
                bound.pop("approval_evidence")
                bound["path"] = reference["path"]
                bound["inspection_evidence"] = reference["inspection_evidence"]
    if execution_profile is not None:
        body["execution_profile"] = execution_profile
    if execution_stage is not None:
        body["execution_stage"] = execution_stage
    return hashlib.sha256(
        json.dumps(
            body,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode()
    ).hexdigest()


def parse_frontmatter(text: str) -> dict[str, Any]:
    match = re.match(r"\A---\s*\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
    if not match:
        raise ValueError("Expected YAML frontmatter")
    metadata = YAML(typ="safe").load(match.group(1))
    if not isinstance(metadata, dict):
        raise TypeError("Expected frontmatter mapping")
    return metadata


def frontmatter(root: Path, relative: str) -> dict[str, Any]:
    return parse_frontmatter(contained_path(root, relative).read_text())


def project_policy_snapshot(root: Path) -> tuple[str, str, str]:
    path = contained_path(root, "project.md")
    content = path.read_bytes()
    text = content.decode("utf-8")
    metadata = parse_frontmatter(text) if text.startswith("---") else {}
    mode = metadata.get("approval_mode", "approve_for_me")
    if mode not in ("approve_for_me", "ask_for_approval"):
        raise ValueError("Invalid project approval mode")
    review_mode = metadata.get("review_mode", "default")
    if review_mode not in ("default", "strict"):
        raise ValueError("Invalid project review mode; expected default or strict")
    return mode, review_mode, hashlib.sha256(content).hexdigest()


def project_mode_snapshot(root: Path) -> tuple[str, str]:
    mode, _, digest = project_policy_snapshot(root)
    return mode, digest


def project_review_mode(root: Path) -> str:
    return project_policy_snapshot(root)[1]


def project_mode_findings(root: Path, request: dict[str, Any]) -> list[Finding]:
    try:
        mode, digest = project_mode_snapshot(root)
    except (ValueError, TypeError, OSError, UnicodeError, YAMLError) as error:
        return [Finding("approval.current_mode", str(error), "project.md")]
    if request["schema_version"] != 2:
        return []
    if request["approval_mode"] != mode or request["project_sha256"] != digest:
        return [
            Finding(
                "approval.current_mode",
                "Project approval mode or project.md changed after request preparation",
                "project.md",
            )
        ]
    return []


def selected_manifest_value(
    metadata: dict[str, Any], evidence: dict[str, Any]
) -> str | None:
    field = evidence.get("field")
    if field not in ("selected_variant", "selected_variants"):
        return None
    selected = metadata.get(field)
    if field == "selected_variants":
        selected = (
            selected.get(evidence.get("key")) if isinstance(selected, dict) else None
        )
    return selected if isinstance(selected, str) and selected != "auto" else None


def approval_matches(root: Path, ref: dict[str, Any], target: Path) -> bool:
    evidence = ref.get("approval_evidence", {})
    try:
        manifest = contained_path(root, evidence.get("manifest", ""))
        metadata = frontmatter(root, evidence.get("manifest", ""))
        selected = selected_manifest_value(metadata, evidence)
        if (
            not isinstance(selected, str)
            or selected == "auto"
            or Path(selected).is_absolute()
            or ".." in Path(selected).parts
        ):
            return False
        return any(
            candidate.resolve() == target
            for candidate in (root / selected, manifest.parent / selected)
        )
    except (OSError, ValueError, TypeError, AttributeError, YAMLError):
        return False


def candidate_review_findings(
    root: Path, review: Any, subject_path: str, subject_sha256: str
) -> list[Finding]:
    findings = schema_findings(review, "candidate-review.schema.json")
    if findings:
        return findings
    if (
        review["artifact_path"] != subject_path
        or review["artifact_sha256"] != subject_sha256
        or review["status"] != "pass"
    ):
        findings.append(
            Finding(
                "approval.passing_review", "Review is stale, incomplete, or failing"
            )
        )
    if not any(check["status"] == "pass" for check in review["checks"]):
        findings.append(
            Finding("approval.passing_review", "Review has no passing check")
        )
    if any(check["status"] in ("fail", "incomplete") for check in review["checks"]):
        findings.append(
            Finding(
                "approval.passing_review",
                "Review contains a failed or incomplete check",
            )
        )
    method = review["inspection_method"].lower()
    suffix = Path(subject_path).suffix.lower()
    if suffix in (".mp4", ".mov", ".mkv", ".webm") and not any(
        word in method for word in ("playback", "temporal")
    ):
        findings.append(
            Finding("approval.inspection_method", "Video requires temporal inspection")
        )
    if suffix in (".wav", ".mp3", ".m4a", ".aac", ".flac") and "listen" not in method:
        findings.append(
            Finding("approval.inspection_method", "Audio requires listening evidence")
        )
    try:
        subject = contained_path(root, subject_path)
        if hashlib.sha256(subject.read_bytes()).hexdigest() != subject_sha256:
            findings.append(
                Finding(
                    "approval.selected_hash", "Selected artifact changed", subject_path
                )
            )
    except (ValueError, OSError) as error:
        findings.append(Finding("approval.selected_hash", str(error), subject_path))
    return findings


def studio_project(root: Path) -> bool:
    studio = root / "studio"
    canvas = root / "showcase.json"
    return (
        studio.is_dir()
        and not studio.is_symlink()
        and not canvas.exists()
        and not canvas.is_symlink()
    )


def decision_findings(
    root: Path, decision: Any, *, require_current_project: bool = False
) -> list[Finding]:
    findings = schema_findings(decision, "production-decision.schema.json")
    if findings:
        return findings
    authorization = decision.get("authorization") or {}
    if authorization.get("source") == "chat" and not studio_project(root):
        findings.append(
            Finding(
                "approval.authorization",
                "Chat authorization is valid only in a Studio project",
            )
        )
    if decision["result"] != "approved":
        findings.append(Finding("approval.decision_result", "Decision is not approved"))
    subject_sha256 = decision.get("selected_sha256", decision.get("subject_sha256"))
    try:
        subject = contained_path(root, decision["subject_path"])
        if hashlib.sha256(subject.read_bytes()).hexdigest() != subject_sha256:
            findings.append(
                Finding(
                    "approval.selected_hash",
                    "Selected artifact changed",
                    decision["subject_path"],
                )
            )
    except (ValueError, OSError) as error:
        findings.append(
            Finding("approval.selected_hash", str(error), decision["subject_path"])
        )
    try:
        review_path = contained_path(root, decision["review_path"])
        review_bytes = review_path.read_bytes()
        if hashlib.sha256(review_bytes).hexdigest() != decision["review_sha256"]:
            findings.append(
                Finding(
                    "approval.review_hash",
                    "Review file changed",
                    decision["review_path"],
                )
            )
        else:
            review = json.loads(review_bytes)
            findings.extend(
                candidate_review_findings(
                    root, review, decision["subject_path"], subject_sha256
                )
            )
    except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as error:
        findings.append(
            Finding("approval.passing_review", str(error), decision["review_path"])
        )
    for path, digest in decision["upstream_sha256"].items():
        try:
            upstream = contained_path(root, path)
            if hashlib.sha256(upstream.read_bytes()).hexdigest() != digest:
                findings.append(
                    Finding("approval.upstream_hash", "Upstream artifact changed", path)
                )
        except (ValueError, OSError) as error:
            findings.append(Finding("approval.upstream_hash", str(error), path))
    if require_current_project:
        findings.extend(
            project_mode_findings(
                root,
                {
                    "schema_version": 2,
                    "approval_mode": decision["approval_mode"],
                    "project_sha256": decision["project_sha256"],
                },
            )
        )
    return findings


def approval_decision_findings(
    root: Path, ref: dict[str, Any], target: Path
) -> list[Finding]:
    evidence = ref["approval_evidence"]
    path = ref["path"]
    findings: list[Finding] = []
    if not approval_matches(root, ref, target):
        findings.append(
            Finding(
                "approval.selected_variant",
                "Reference does not match the manifest selection",
                path,
            )
        )
        return findings
    if evidence.get("evidence_type") == "legacy":
        return legacy_approval_findings(root, ref)
    try:
        metadata = frontmatter(root, evidence["manifest"])
        if (
            evidence["field"] == "selected_variant"
            and metadata.get("status") != "approved"
        ):
            findings.append(
                Finding(
                    "approval.manifest_status",
                    "Manifest selection is not approved",
                    evidence["manifest"],
                )
            )
        manifest_evidence = metadata.get("selection_evidence")
        if evidence["field"] == "selected_variants":
            manifest_evidence = (
                manifest_evidence.get(evidence["key"])
                if isinstance(manifest_evidence, dict)
                else None
            )
        expected = {
            key: evidence[key]
            for key in (
                "decision_id",
                "decision_path",
                "decision_sha256",
                "review_path",
                "review_sha256",
                "selected_sha256",
            )
        }
        if not isinstance(manifest_evidence, dict) or any(
            manifest_evidence.get(key) != value for key, value in expected.items()
        ):
            findings.append(
                Finding(
                    "approval.manifest_evidence",
                    "Manifest decision evidence differs from request",
                    evidence["manifest"],
                )
            )
        if evidence["decision_path"] != f"decisions/{evidence['decision_id']}.json":
            findings.append(
                Finding(
                    "approval.decision_path",
                    "Decision path does not match decision ID",
                    evidence["decision_path"],
                )
            )
            return findings
        decision_file = contained_path(root, evidence["decision_path"])
        content = decision_file.read_bytes()
        if hashlib.sha256(content).hexdigest() != evidence["decision_sha256"]:
            findings.append(
                Finding(
                    "approval.decision_hash",
                    "Decision file changed",
                    evidence["decision_path"],
                )
            )
            return findings
        decision = json.loads(content)
        findings.extend(decision_findings(root, decision))
        if schema_findings(decision, "production-decision.schema.json"):
            return findings
        if (
            decision["decision_id"] != evidence["decision_id"]
            or decision["decision_type"] != "variant_selection"
            or decision["subject_path"] != path
            or decision["selected_sha256"] != ref["sha256"]
            or decision["selected_sha256"] != evidence["selected_sha256"]
            or decision["selected_variant"]
            != selected_manifest_value(metadata, evidence)
            or decision["review_path"] != evidence["review_path"]
            or decision["review_sha256"] != evidence["review_sha256"]
            or (
                isinstance(manifest_evidence, dict)
                and (
                    manifest_evidence.get("actor") != decision["actor"]
                    or manifest_evidence.get("approval_mode")
                    != decision["approval_mode"]
                )
            )
        ):
            findings.append(
                Finding(
                    "approval.decision_binding",
                    "Decision does not match the selected reference",
                    path,
                )
            )
    except (
        ValueError,
        TypeError,
        OSError,
        UnicodeError,
        json.JSONDecodeError,
        YAMLError,
    ) as error:
        findings.append(Finding("approval.decision_binding", str(error), path))
    return findings


def legacy_approval_findings(root: Path, ref: dict[str, Any]) -> list[Finding]:
    evidence = ref["approval_evidence"]
    findings: list[Finding] = []
    if evidence["selected_sha256"] != ref["sha256"]:
        findings.append(
            Finding(
                "approval.selected_hash",
                "Legacy selection hash differs from reference",
                ref["path"],
            )
        )
    try:
        metadata = frontmatter(root, evidence["manifest"])
        if (
            evidence["field"] == "selected_variant"
            and metadata.get("status") != "approved"
        ):
            findings.append(
                Finding(
                    "approval.legacy_status",
                    "Legacy selection is not approved",
                    evidence["manifest"],
                )
            )
        selected = selected_manifest_value(metadata, evidence)
        audit_path = contained_path(root, evidence["audit_path"])
        audit_bytes = audit_path.read_bytes()
        if hashlib.sha256(audit_bytes).hexdigest() != evidence["audit_sha256"]:
            findings.append(
                Finding(
                    "approval.legacy_audit",
                    "Legacy audit log changed",
                    evidence["audit_path"],
                )
            )
        else:
            latest = None
            for line in audit_bytes.decode("utf-8").splitlines():
                event = json.loads(line)
                selections = event.get("selections", {})
                if (
                    isinstance(selections, dict)
                    and evidence["legacy_asset_id"] in selections
                ):
                    latest = selections[evidence["legacy_asset_id"]]
            if latest != selected:
                findings.append(
                    Finding(
                        "approval.legacy_audit",
                        "Legacy audit does not confirm the current selection",
                        evidence["audit_path"],
                    )
                )
    except (
        ValueError,
        TypeError,
        OSError,
        UnicodeError,
        json.JSONDecodeError,
        YAMLError,
    ) as error:
        findings.append(
            Finding("approval.legacy_audit", str(error), evidence["audit_path"])
        )
    return findings


def inspection_reference_findings(
    root: Path, ref: dict[str, Any], target: Path
) -> list[Finding]:
    evidence = ref["inspection_evidence"]
    try:
        manifest = contained_path(root, evidence["manifest"])
        content = manifest.read_bytes()
        if hashlib.sha256(content).hexdigest() != evidence["manifest_sha256"]:
            return [
                Finding(
                    "inspection.manifest_hash", "Candidate manifest changed",
                    evidence["manifest"],
                )
            ]
        variants = parse_frontmatter(content.decode("utf-8")).get("variants")
        if not isinstance(variants, list) or not variants:
            raise ValueError("Inspection requires an explicit manifest variants list")
        for variant in variants:
            if not isinstance(variant, str) or not variant:
                raise ValueError("Candidate variants must be nonempty relative paths")
            for relative in (
                variant,
                (manifest.parent.relative_to(root) / variant).as_posix(),
            ):
                try:
                    candidate = contained_path(root, relative)
                except ValueError:
                    continue
                if candidate == target:
                    return []
        raise ValueError("Inspection input is not a member of the manifest variants")
    except (OSError, ValueError, TypeError, UnicodeError, YAMLError) as error:
        return [Finding("inspection.candidate_binding", str(error), ref["path"])]


def reference_findings(
    root: Path, references: list[dict[str, Any]], prompt: str, schema_version: int = 1,
    *, operation: str | None = None, model: str | None = None,
    transport: str | None = None,
) -> list[Finding]:
    findings: list[Finding] = []
    counters = {"Image": 0, "Video": 0, "Audio": 0}
    expected_bindings: list[str] = []
    for ref in references:
        path = ref["path"]
        if ref.get("control_only"):
            findings.append(
                Finding(
                    "references.control_only",
                    "Control-only assets are not eligible generation inputs",
                    path,
                )
            )
        try:
            target = contained_path(root, path)
        except ValueError as error:
            findings.append(Finding("path.containment", str(error), path))
            continue
        if hashlib.sha256(target.read_bytes()).hexdigest() != ref["sha256"]:
            findings.append(
                Finding("references.current_hashes", "Reference content changed", path)
            )
        if "inspection_evidence" in ref:
            if (
                schema_version != 2
                or operation != "understand"
                or transport != "ark-mcp"
                or ref["role"] not in INSPECTION_MODEL_ROLES.get(model or "", frozenset())
            ):
                findings.append(
                    Finding(
                        "inspection.only_understanding",
                        "Candidate inputs are limited to verified Ark understanding model/role pairs",
                        path,
                    )
                )
            findings.extend(inspection_reference_findings(root, ref, target))
        elif schema_version == 2:
            findings.extend(approval_decision_findings(root, ref, target))
        elif not approval_matches(root, ref, target):
            findings.append(
                Finding(
                    "approval.explicit_choice",
                    "Reference must match an explicit manifest selection",
                    path,
                )
            )
        media = (
            "Audio"
            if "audio" in ref["role"]
            else "Video"
            if "video" in ref["role"]
            else "Image"
        )
        counters[media] += 1
        expected = f"@{media} {counters[media]}"
        expected_bindings.append(ref["binding"])
        if ref["binding"] != expected or expected not in prompt:
            findings.append(
                Finding(
                    "references.ordered_bindings",
                    f"Expected bound input {expected}",
                    path,
                )
            )
    actual = set(re.findall(r"@(?:Image|Video|Audio) \d+\b", prompt))
    if actual != set(expected_bindings):
        findings.append(
            Finding(
                "references.ordered_bindings",
                "Prompt bindings and ordered inputs differ",
            )
        )
    return findings


def external_schema_references(value: Any) -> bool:
    if isinstance(value, dict):
        return any(
            (key in ("$ref", "$dynamicRef") and not str(child).startswith("#"))
            or external_schema_references(child)
            for key, child in value.items()
        )
    if isinstance(value, list):
        return any(external_schema_references(child) for child in value)
    return False


def is_seedance_25(model: str) -> bool:
    return model in LEGACY_NATIVE_DRAFT_MODELS


def requires_video_profile(model: str | None) -> bool:
    return (
        isinstance(model, str) and "seedance" in model.lower() and not is_seedance_25(model)
        and model not in LEGACY_ORDINARY_MODELS
    )


def execution_stage(request: dict[str, Any]) -> str | None:
    stage: str | None = request.get("extensions", {}).get("execution_stage")
    return stage


def execution_profile(request: dict[str, Any]) -> Any:
    return request.get("extensions", {}).get("execution_profile")


def profile_findings(
    request: dict[str, Any], evidence: Any, *, existing_submission: bool = False
) -> list[Finding]:
    malformed = schema_findings(evidence, "capability-evidence.schema.json")
    if malformed:
        return [Finding("model.supported_mode", f.message) for f in malformed]
    if evidence.get("schema_version", 1) != 2:
        if execution_profile(request) is not None or (
            not existing_submission and requires_video_profile(request["model"])
        ):
            return [Finding("model.supported_mode", "A bound profile requires version 2 evidence")]
        return []
    binding = execution_profile(request)
    destination = binding.get("destination") if isinstance(binding, dict) else None
    if not isinstance(destination, dict) or set(destination) != set(DESTINATION_FIELDS):
        return [Finding("model.supported_mode", "Missing independently request-bound destination identity")]
    findings = []
    for field in DESTINATION_FIELDS:
        expected = destination[field]
        if not isinstance(expected, str) or not expected.strip() or evidence[field] != expected:
            findings.append(Finding("model.supported_mode", f"Profile destination mismatch: {field}"))
        if field in ("model", "operation", "transport") and request.get(field) != expected:
            findings.append(Finding("model.supported_mode", f"Request destination mismatch: {field}"))
    if binding.get("evidence") != evidence:
        findings.append(Finding("model.supported_mode", "Capability evidence differs from the frozen profile"))
    if evidence["operations"] != [evidence["operation"]]:
        findings.append(Finding("model.supported_mode", "Version 2 profiles cover exactly one operation"))
    if existing_submission:
        return findings
    try:
        start = datetime.fromisoformat(evidence["verified_at"])
        end = datetime.fromisoformat(evidence["valid_until"])
        if start.tzinfo is None or end.tzinfo is None or not start <= datetime.now(UTC) < end:
            raise ValueError("Profile is expired, future-dated or has an invalid validity interval")
    except (ValueError, TypeError) as error:
        findings.append(Finding("model.supported_mode", str(error)))
    if evidence["support"] != "verified":
        findings.append(Finding("model.supported_mode", "Operation support is unsupported or unknown"))
    preview = evidence["preview"]
    absent_preview = (
        not evidence["workspace_policy"]["preview_required"]
        and preview["kind"] == "none"
        and preview["support"] == "unsupported"
        and preview["params"] == {}
    )
    if not absent_preview and (
        preview["support"] != "verified" or preview["kind"] not in ("ordinary", "native_draft")
    ):
        findings.append(Finding("model.supported_mode", "Preview mechanics are unsupported or unknown"))
    if is_seedance_25(request["model"]) and (
        preview["kind"] != "native_draft"
        or preview["params"] != {"resolution": "480p", "draft": True}
    ):
        findings.append(Finding("model.supported_mode", "Legacy native Draft policy conflicts with this profile; do not drop draft"))
    if external_schema_references(evidence):
        findings.append(Finding("model.supported_mode", "Capability schemas must be self-contained"))
    return findings


def preview_params(request: dict[str, Any], evidence: Any = None) -> dict[str, Any]:
    binding = execution_profile(request)
    if evidence is None and isinstance(binding, dict):
        evidence = binding.get("evidence")
    if is_seedance_25(request["model"]):
        return {"resolution": "480p", "draft": True}
    if isinstance(evidence, dict) and evidence.get("schema_version") == 2:
        preview = evidence["preview"]
        if (
            not evidence["workspace_policy"]["preview_required"]
            and preview == {"support": "unsupported", "kind": "none", "params": {}}
        ):
            return {}
        if preview["support"] != "verified" or preview["kind"] not in ("ordinary", "native_draft"):
            raise ValueError("Preview mechanics are unsupported or unknown")
        params: dict[str, Any] = preview["params"]
        if not params or (preview["kind"] == "ordinary" and ("draft" in params or "draft_task_id" in params)):
            raise ValueError("Ordinary previews must be explicit and non-promotable")
        if preview["kind"] == "native_draft" and (
            params.get("draft") is not True
            or not isinstance(params.get("resolution"), str)
            or not params["resolution"].strip()
            or "draft_task_id" in params
        ):
            raise ValueError("Native Draft mechanics need evidenced resolution and explicit boolean draft")
        return dict(params)
    return {}


def video_stage_findings(request: dict[str, Any], evidence: dict[str, Any]) -> list[Finding]:
    stage = execution_stage(request)
    params = request["params"]
    preview = evidence["preview"]
    native = preview["kind"] == "native_draft"
    promotable = evidence["promotion"]["support"] == "verified"
    for controls in (params, preview["params"]):
        conflict = constraint_error(
            request["model"], request["operation"], controls, evidence,
            native=native, promotion=promotable,
        )
        if conflict:
            return [Finding("model.supported_mode", conflict)]
    if "duration" in params and evidence["duration"]["support"] != "verified":
        return [Finding("model.supported_mode", "Requested duration lacks verified operation support")]
    if stage not in EXECUTION_STAGES:
        return [Finding("model.supported_mode", "Select an explicit Seedance execution stage")]
    binding = execution_profile(request)
    if not isinstance(binding, dict) or ("ordinary_final" in binding) != (stage == "ordinary_final"):
        return [Finding("model.supported_mode", "Only an ordinary final needs its selected preview decision")]
    if promotable and not native:
        return [Finding("model.supported_mode", "Only verified native previews can support promotion")]
    if (stage == "promotion") != ("draft_task_id" in params):
        return [Finding("seedance.draft_promotion", "Only promotion takes a native draft_task_id")]
    if stage == "direct_final":
        if evidence["workspace_policy"]["preview_required"] or native:
            return [Finding("model.supported_mode", "Direct final needs an optional ordinary preview policy")]
        try:
            preview_params(request, evidence)
        except ValueError as error:
            return [Finding("model.supported_mode", str(error))]
    elif stage in ("ordinary_preview", "ordinary_final"):
        if preview["kind"] != "ordinary":
            return [Finding("model.supported_mode", "This stage needs a verified ordinary preview")]
    elif not native:
        return [Finding("model.supported_mode", "This stage needs a verified native preview")]
    return []


def native_draft_findings(request: dict[str, Any], evidence: Any = None) -> list[Finding]:
    binding = execution_profile(request)
    if evidence is None and isinstance(binding, dict):
        evidence = binding.get("evidence")
    legacy = is_seedance_25(request["model"])
    staged = requires_video_profile(request["model"])
    stage = execution_stage(request)
    if not staged and stage is not None:
        expected_stage = "promotion" if "draft_task_id" in request["params"] else "native_draft"
        if not legacy or stage != expected_stage:
            return [Finding("model.supported_mode", "Unexpected execution stage for this operation")]
    if not legacy and not (isinstance(evidence, dict) and evidence.get("schema_version") == 2):
        if staged:
            return [Finding("model.supported_mode", "Fresh Seedance requests require a bound version 2 profile")]
        return []
    if isinstance(evidence, dict) and evidence.get("schema_version") == 2:
        malformed = schema_findings(evidence, "capability-evidence.schema.json")
        if malformed:
            return [Finding("model.supported_mode", f.message) for f in malformed]
        if staged:
            issues = video_stage_findings(request, evidence)
            if issues:
                return issues
        if not legacy and evidence["preview"]["kind"] in ("ordinary", "none"):
            if "draft" in request["params"] or "draft_task_id" in request["params"]:
                return [Finding("seedance.draft_promotion", "Ordinary or absent previews cannot carry Draft controls")]
            intent = binding.get("ordinary_final") if isinstance(binding, dict) else None
            if intent is not None:
                if (
                    evidence["preview"]["kind"] != "ordinary"
                    or not isinstance(intent, dict)
                    or set(intent) != {"kind", "source_operation_id", "source_request_sha256", "decision_path", "decision_sha256"}
                    or intent.get("kind") != "ordinary_final"
                    or any(not isinstance(value, str) or not value.strip() for value in intent.values())
                ):
                    return [Finding("seedance.draft_promotion", "Invalid ordinary-final intent")]
                return []
        if not legacy and not evidence["workspace_policy"]["preview_required"] and (
            stage == "direct_final" or (not staged and "draft_task_id" not in request["params"])
        ):
            return []
    try:
        expected = preview_params(request, evidence)
    except ValueError as error:
        return [Finding("model.supported_mode", str(error))]
    params = request["params"]
    task_id = params.get("draft_task_id")
    if isinstance(task_id, str) and task_id.strip():
        if isinstance(evidence, dict) and evidence.get("schema_version") == 2:
            promotion = evidence["promotion"]
            if (
                evidence["preview"]["kind"] != "native_draft"
                or promotion["support"] != "verified"
                or not promotion.get("max_age_seconds")
                or params.get("resolution") not in promotion.get("resolutions", [])
            ):
                return [Finding("seedance.draft_promotion", "Native promotion support, expiry or resolution is unverified")]
        if set(params) <= {
            "draft_task_id",
            "resolution",
            "watermark",
            "return_last_frame",
            "priority",
            "execution_expires_after",
            "safety_identifier",
            "variations",
            "output_format",
        } and type(params.get("variations", 1)) is int and params.get("variations", 1) == 1:
            return []
    elif (
        "draft_task_id" not in params
        and all(type(params.get(key)) is type(value) and params.get(key) == value for key, value in expected.items())
    ):
        return []
    return [
        Finding(
            "seedance.draft_promotion",
            f"New requests require verified preview controls {expected} in both review modes. A delivery target does not skip "
            "native draft. Resolve capability or transport conflicts, never "
            "fall back to plain 480p. A selected native draft promotion carries "
            "only draft_task_id and supported output settings.",
            "params",
        )
    ]


def draft_promotion_findings(root: Path, request: dict[str, Any]) -> list[Finding]:
    try:
        registry = json.loads(contained_path(root, "task_ids.json").read_text())
        if schema_findings(registry, "task-registry.schema.json"):
            raise ValueError("Draft source registry is invalid")
        sources = [
            task
            for task in registry["tasks"]
            if task["provider_task_id"] == request["params"]["draft_task_id"]
        ]
        if len(sources) != 1:
            raise ValueError("draft_task_id must identify one registered native Draft")
        source = sources[0]
        binding = execution_profile(request)
        source_binding = execution_profile(source)
        if binding is not None or source_binding is not None:
            if binding is None or source_binding is None or source_binding != binding or source["transport"] != request["transport"] or source["operation"] != request["operation"]:
                raise ValueError("Promotion must retain the exact model, transport, operation and profile")
            if profile_findings(request, binding["evidence"]):
                raise ValueError("Promotion profile is invalid or expired")
            completed_at = source.get("extensions", {}).get("provider_completed_at")
            if not isinstance(completed_at, str):
                raise ValueError("Promotion needs recorded provider completion time")
            completed = datetime.fromisoformat(completed_at)
            age = (datetime.now(UTC) - completed).total_seconds()
            if completed.tzinfo is None or not 0 <= age < binding["evidence"]["promotion"]["max_age_seconds"]:
                raise ValueError("Native Draft source is expired")
        if requires_video_profile(request["model"]) and (
            execution_stage(source) != "native_draft"
            or capability_findings(source, source_binding["evidence"])
        ):
            raise ValueError("Promotion needs a verified native source with current controls")
        native_controls = preview_params(source) if source_binding is not None else {"resolution": "480p", "draft": True}
        if (
            source["model"] != request["model"]
            or source["transport"] != request["transport"]
            or source["params"].get("draft") is not True
            or not all(type(source["params"].get(key)) is type(value) and source["params"].get(key) == value for key, value in native_controls.items())
            or (source_binding is not None and source_binding["evidence"]["preview"]["kind"] != "native_draft")
            or source["submission_status"] != "terminal"
            or source["provider_status"] not in ("succeeded", "completed")
            or source["review_status"] == "rejected"
        ):
            raise ValueError(
                "Promotion needs a successful native Draft with evidenced controls of the same model"
            )
        prompt = contained_path(root, source["prompt_file"]).read_bytes()
        if (
            hashlib.sha256(prompt).hexdigest() != source["prompt_sha256"]
            or source["prompt_sha256"] != request["prompt_sha256"]
            or source["request_sha256"]
            != compute_request_hash(
                prompt,
                source["references"],
                source["model"],
                source["operation"],
                source["params"],
                approval_mode=source.get("approval_mode"),
                project_sha256=source.get("project_sha256"),
                execution_profile=execution_profile(source),
                execution_stage=execution_stage(source),
            )
        ):
            raise ValueError(
                "Draft source or prompt changed; prepare a new native Draft"
            )
        if request["references"] != source["references"]:
            raise ValueError(
                "Promotion provenance must retain the exact draft references, never new inputs"
            )
        output = source.get("extensions", {}).get("expected_output")
        if not isinstance(output, str) or not output:
            raise ValueError(
                "Draft source has no recorded output for selection verification"
            )
        for path in sorted((root / "decisions").glob("*.json")):
            decision = json.loads(
                contained_path(root, f"decisions/{path.name}").read_text()
            )
            if (
                isinstance(decision, dict)
                and decision.get("decision_type") == "variant_selection"
                and decision.get("asset_id") == source["asset_id"]
                and decision.get("subject_path") == output
                and not decision_findings(root, decision)
            ):
                return []
        raise ValueError(
            "Draft needs a passing hash-bound selection decision; review_status alone is insufficient"
        )
    except (ValueError, TypeError, OSError, UnicodeError, YAMLError) as error:
        return [Finding("seedance.draft_promotion", str(error), "task_ids.json")]


def ordinary_final_findings(root: Path, request: dict[str, Any]) -> list[Finding]:
    binding = execution_profile(request)
    intent = binding.get("ordinary_final") if isinstance(binding, dict) else None
    if intent is None:
        return []
    try:
        if (
            is_seedance_25(request["model"])
            or native_draft_findings(request)
            or profile_findings(request, binding["evidence"])
            or binding["evidence"]["preview"]["kind"] != "ordinary"
        ):
            raise ValueError("Ordinary-final intent or profile is invalid")
        registry = json.loads(contained_path(root, "task_ids.json").read_text())
        if schema_findings(registry, "task-registry.schema.json"):
            raise ValueError("Ordinary-preview registry is invalid")
        sources = [source for source in registry["tasks"] if source["operation_id"] == intent["source_operation_id"]]
        if len(sources) != 1:
            raise ValueError("Ordinary final requires one registered selected preview")
        source = sources[0]
        source_binding = execution_profile(source)
        if (
            not isinstance(source_binding, dict)
            or set(source_binding) != {"destination", "evidence"}
            or source_binding != {key: binding[key] for key in ("destination", "evidence")}
            or source["model"] != request["model"]
            or source["operation"] != request["operation"]
            or source["transport"] != request["transport"]
            or source["submission_status"] != "terminal"
            or source["provider_status"] not in ("succeeded", "completed")
            or not source["provider_task_id"]
            or source["review_status"] == "rejected"
            or source["request_sha256"] != intent["source_request_sha256"]
            or source["prompt_sha256"] != request["prompt_sha256"]
            or source["references"] != request["references"]
        ):
            raise ValueError("Ordinary final must retain the successful preview identity, profile and creative inputs")
        if requires_video_profile(request["model"]):
            if execution_stage(source) != "ordinary_preview":
                raise ValueError("Selected source must be an ordinary preview")
            output = request["extensions"].get("expected_output")
            original = source["extensions"].get("expected_output")
            if not isinstance(output, str) or not output.strip():
                raise ValueError("Ordinary final needs a project-relative output")
            target = (root / output).resolve()
            if (
                Path(output).is_absolute() or ".." in Path(output).parts
                or not target.is_relative_to(root.resolve())
                or (target.exists() and target.samefile(contained_path(root, original)))
                or source["asset_id"] == request["asset_id"]
                or source["operation_id"] == request["operation_id"]
            ):
                raise ValueError("Ordinary final needs distinct operation, asset and output identities")
        if capability_findings(source, source_binding["evidence"]):
            raise ValueError("Ordinary-preview source controls or profile are invalid")
        controls = preview_params(source)
        if not all(type(source["params"].get(key)) is type(value) and source["params"].get(key) == value for key, value in controls.items()):
            raise ValueError("Ordinary source was not the evidenced preview")
        output_controls = {"resolution", "watermark", "return_last_frame", "priority", "execution_expires_after", "safety_identifier"}
        creative_hashes = {
            compute_request_hash(
                b"", [], candidate["model"], candidate["operation"],
                {key: value for key, value in candidate["params"].items() if key not in output_controls},
            )
            for candidate in (source, request)
        }
        if len(creative_hashes) != 1:
            raise ValueError("Ordinary final changed creative parameters; select a new preview")
        prompt = contained_path(root, source["prompt_file"]).read_bytes()
        if (
            hashlib.sha256(prompt).hexdigest() != source["prompt_sha256"]
            or compute_request_hash(
                prompt, source["references"], source["model"], source["operation"], source["params"],
                approval_mode=source.get("approval_mode"), project_sha256=source.get("project_sha256"),
                execution_profile=source_binding,
                execution_stage=execution_stage(source),
            ) != source["request_sha256"]
        ):
            raise ValueError("Ordinary-preview source hash changed")
        if not re.fullmatch(r"decisions/[A-Za-z0-9][A-Za-z0-9_-]*\.json", intent["decision_path"]):
            raise ValueError("Ordinary-preview selection requires a decision path")
        decision_bytes = contained_path(root, intent["decision_path"]).read_bytes()
        if hashlib.sha256(decision_bytes).hexdigest() != intent["decision_sha256"]:
            raise ValueError("Ordinary-preview selection changed")
        decision = json.loads(decision_bytes)
        if (
            schema_findings(decision, "production-decision.schema.json")
            or decision["decision_type"] != "variant_selection"
            or decision["asset_id"] != source["asset_id"]
            or decision["subject_path"] != source.get("extensions", {}).get("expected_output")
            or decision["selected_variant"] != decision["subject_path"]
            or decision_findings(root, decision, require_current_project=True)
        ):
            raise ValueError("Ordinary preview needs a passing hash-bound selection decision")
        return []
    except (ValueError, TypeError, KeyError, OSError, UnicodeError, YAMLError) as error:
        return [Finding("seedance.draft_promotion", str(error), "task_ids.json")]


def capability_findings(
    request: dict[str, Any], evidence: Any, *, existing_submission: bool = False
) -> list[Finding]:
    malformed = schema_findings(evidence, "capability-evidence.schema.json")
    if malformed:
        return [
            Finding("model.supported_mode", finding.message) for finding in malformed
        ]
    if external_schema_references(evidence):
        return [
            Finding(
                "model.supported_mode",
                "Capability schemas must be self-contained; remote references are not loaded",
            )
        ]
    findings = profile_findings(request, evidence, existing_submission=existing_submission)
    if not existing_submission and evidence.get("schema_version") == 2:
        findings.extend(native_draft_findings(request, evidence))
    if evidence.get("model") != request["model"] or request[
        "operation"
    ] not in evidence.get("operations", []):
        findings.append(
            Finding(
                "model.supported_mode",
                "Model or operation is absent from capability evidence",
            )
        )
    properties = evidence.get("parameters", {})
    if not isinstance(properties, dict):
        return [
            Finding(
                "model.supported_mode", "Parameter evidence must be a schema mapping"
            )
        ]
    required_parameters = evidence.get("required_parameters", [])
    if (
        "draft_task_id" in request["params"]
        and evidence.get("schema_version") == 2
        and evidence["preview"]["kind"] == "native_draft"
        and evidence["promotion"]["support"] == "verified"
    ):
        properties = {
            **properties,
            "draft_task_id": properties.get(
                "draft_task_id", {"type": "string", "minLength": 1}
            ),
        }
        inherited_parameters = {
            "draft", "duration", "ratio", "generate_audio", "omni_reference_task_type",
        }
        required_parameters = [
            parameter for parameter in required_parameters
            if parameter not in inherited_parameters
        ]
    schema = {
        "type": "object",
        "properties": properties,
        "additionalProperties": False,
        "required": required_parameters,
    }
    if evidence.get("parameter_constraints"):
        schema["allOf"] = evidence["parameter_constraints"]
    try:
        Draft202012Validator.check_schema(schema)
        for error in Draft202012Validator(schema).iter_errors(request["params"]):
            message = error.message
            if is_seedance_25(request["model"]):
                message += (
                    ". Resolve Seedance 2.5 capability evidence or transport "
                    "without dropping native draft or falling back to plain 480p"
                )
            findings.append(Finding("model.supported_mode", message))
    except (SchemaError, TypeError, ValueError) as error:
        findings.append(
            Finding("model.supported_mode", f"Invalid capability schema: {error}")
        )
    roles = [ref["role"] for ref in request["references"]]
    if any(role not in evidence.get("reference_roles", []) for role in roles):
        findings.append(
            Finding("model.supported_mode", "Reference role is unsupported")
        )
    maximum = evidence.get("max_references", 0)
    if not isinstance(maximum, int) or len(roles) > maximum:
        findings.append(
            Finding(
                "model.supported_mode", "Reference count exceeds verified allowance"
            )
        )
    if evidence.get("schema_version") == 2:
        for modality in ("Image", "Video", "Audio"):
            count = sum(ref.get("binding", "").startswith(f"@{modality} ") for ref in request["references"])
            limit = evidence["modality_limits"].get(modality)
            if count and (limit is None or count > limit):
                findings.append(Finding("model.supported_mode", f"{modality} reference allowance is unknown or exceeded"))
    if (
        "reference_image" in roles
        and any(role in roles for role in ("first_frame", "last_frame"))
        and not evidence.get("supports_first_frame_with_reference_images", False)
    ):
        findings.append(
            Finding(
                "model.supported_mode",
                "Mixed frame and reference-image roles are not verified",
            )
        )
    return findings


def prepared_evidence_findings(
    project_root: Path, request: Any, *, existing_submission: bool = False
) -> list[Finding]:
    findings = schema_findings(request, "generation-request.schema.json")
    if findings:
        return findings
    for field in ("estimated", "confirmed"):
        amount = request["cost"][field]
        if amount is None:
            continue
        try:
            finite = math.isfinite(amount)
        except OverflowError:
            finite = False
        if not finite:
            findings.append(
                Finding(
                    "cost.amount_invalid",
                    "Cost must be finite or null for unknown",
                    f"cost.{field}",
                )
            )
    if not existing_submission:
        binding = execution_profile(request)
        if binding is not None:
            if not isinstance(binding, dict) or not isinstance(binding.get("evidence"), dict):
                findings.append(Finding("model.supported_mode", "Invalid persisted execution profile"))
            else:
                findings.extend(capability_findings(request, binding["evidence"]))
        else:
            findings.extend(native_draft_findings(request))
    root = Path(project_root).resolve()
    if not existing_submission and not findings:
        findings.extend(ordinary_final_findings(root, request))
    if (
        not existing_submission
        and "draft_task_id" in request["params"]
        and not findings
    ):
        findings.extend(draft_promotion_findings(root, request))
    try:
        prompt_path = contained_path(root, request["prompt_file"])
        prompt_bytes = prompt_path.read_bytes()
        prompt_text = prompt_bytes.decode("utf-8")
    except (ValueError, OSError, UnicodeError) as error:
        return [Finding("path.containment", str(error), request["prompt_file"])]
    if hashlib.sha256(prompt_bytes).hexdigest() != request["prompt_sha256"]:
        findings.append(
            Finding(
                "prompt.current_hash",
                "Prompt snapshot content changed",
                request["prompt_file"],
            )
        )
    try:
        digest = compute_request_hash(
            prompt_bytes,
            request["references"],
            request["model"],
            request["operation"],
            request["params"],
            approval_mode=request.get("approval_mode"),
            project_sha256=request.get("project_sha256"),
            execution_profile=execution_profile(request),
            execution_stage=execution_stage(request),
        )
        if digest != request["request_sha256"]:
            findings.append(
                Finding(
                    "request.current_hash",
                    "Request content differs from the reviewed request",
                )
            )
    except (ValueError, TypeError) as error:
        findings.append(Finding("request.current_hash", str(error)))
    findings.extend(
        reference_findings(
            root, request["references"], prompt_text, request["schema_version"],
            operation=request["operation"], model=request["model"],
            transport=request["transport"],
        )
    )
    findings.extend(project_mode_findings(root, request))
    if (
        request["submission_status"] != "prepared"
        or request["provider_task_id"] is not None
    ):
        findings.append(
            Finding(
                "submission.reconcile_unknown",
                "Existing or uncertain operations must reconcile rather than submit",
            )
        )
    return findings


def validate_request(
    project_root: Path,
    request: Any,
    capability_evidence: Any,
    *,
    existing_submission: bool = False,
) -> list[Finding]:
    findings = prepared_evidence_findings(
        project_root, request, existing_submission=existing_submission
    )
    if schema_findings(request, "generation-request.schema.json"):
        return findings
    findings.extend(capability_findings(request, capability_evidence, existing_submission=existing_submission))
    return findings


def validate_review(
    review: Any, request_hash: str, required_rule_ids: list[str]
) -> list[Finding]:
    findings = schema_findings(review, "review-result.schema.json")
    if findings:
        return findings
    if (
        review["request_sha256"] != request_hash
        or review["reviewer_status"] != "complete"
    ):
        findings.append(
            Finding(
                "review.complete_evidence",
                "Review is incomplete or belongs to another request",
            )
        )
    seen: set[str] = set()
    for check in review["checks"]:
        if check["rule_id"] in seen:
            findings.append(
                Finding("review.complete_evidence", "Duplicate rule result")
            )
        seen.add(check["rule_id"])
        if check["status"] == "fail" or not check["evidence"].strip():
            findings.append(
                Finding(check["rule_id"], "Failed check or missing evidence")
            )
        if (
            check["status"] == "not_applicable"
            and check["rule_id"] in required_rule_ids
        ):
            findings.append(
                Finding(
                    check["rule_id"], "Required applicable checks cannot be skipped"
                )
            )
    for missing in set(required_rule_ids) - seen:
        findings.append(
            Finding("review.complete_evidence", f"Missing required rule: {missing}")
        )
    return findings


def request_review_findings(
    root: Path,
    request: dict[str, Any],
    review: Any,
    required_rule_ids: list[str],
    *,
    review_provided: bool = False,
) -> list[Finding]:
    try:
        mode = project_review_mode(root)
    except (ValueError, TypeError, OSError, UnicodeError, YAMLError) as error:
        return [Finding("review.current_mode", str(error), "project.md")]
    if review is not None or review_provided:
        return validate_review(
            review, request.get("request_sha256", ""), required_rule_ids
        )
    if mode == "strict" or required_rule_ids:
        return [
            Finding(
                "review.complete_evidence",
                "A completed review is required in strict mode or for explicit required rules",
            )
        ]
    return []


def reconcile_operation(
    operation: dict[str, Any], provider_observation: dict[str, Any]
) -> RecoveryDecision:
    task_id = operation.get("provider_task_id") or provider_observation.get(
        "provider_task_id"
    )
    status = provider_observation.get("provider_status")
    if status == "succeeded":
        return RecoveryDecision(
            "download", task_id, "Recover the existing output; do not regenerate"
        )
    if status in ("failed", "cancelled", "expired", "moderation_rejected"):
        return RecoveryDecision(
            "review_failure",
            task_id,
            "Review failure evidence before authorizing a new operation",
        )
    if task_id:
        return RecoveryDecision("poll", task_id, "Resume the existing provider task")
    return RecoveryDecision(
        "hold",
        None,
        "Acceptance is unknown; reconcile or obtain an explicit retry decision",
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only generation preflight; never calls a provider"
    )
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--capabilities", type=Path, required=True)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--required-rule", action="append", default=[])
    args = parser.parse_args()
    try:
        request = json.loads(args.request.read_text())
        findings = validate_request(
            args.project, request, json.loads(args.capabilities.read_text())
        )
        findings.extend(
            request_review_findings(
                args.project,
                request,
                json.loads(args.review.read_text()) if args.review else None,
                args.required_rule,
                review_provided=args.review is not None,
            )
        )
    except (OSError, ValueError, TypeError, YAMLError) as error:
        findings = [Finding("input.readable", str(error))]
    print(
        json.dumps(
            {"ok": not findings, "findings": [asdict(f) for f in findings]}, indent=2
        )
    )
    return int(bool(findings))


if __name__ == "__main__":
    raise SystemExit(main())
