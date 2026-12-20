from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import re
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import Any

from prepare_request import default_operation_id, ordinary_final_binding, parse_params
from ruamel.yaml.error import YAMLError
from validate_request import (
    Finding,
    capability_findings,
    decision_findings,
    is_seedance_25,
    ordinary_final_findings,
    preview_params,
    profile_findings,
    project_review_mode,
    requires_video_profile,
    schema_findings,
)

AXES = (
    "hook",
    "talent",
    "product",
    "outfit",
    "location",
    "language",
    "market",
    "ratio",
)
SWAP_AXES = ("talent", "product", "outfit", "location")
RECAST_TRIGGER = {"talent", "location"}
RECAST_COST_KEY = "motion-recast"
DELIVERY_ONLY_AXES = {"market", "ratio"}
DELIVERY_ROUTES = {"market-adapt", "ratio-reframe"}
DEFAULT_UNIT_COSTS = {"ratio": 0.0}
LOCALIZE_SKILL = "ad-localize"
COST_KEYS = (*AXES, RECAST_COST_KEY)
AD_GROUP_CREATIVES = 5
HOOK_MIN_DURATION_S = 4
DRAFT_RESOLUTION = "480p"
PLACEHOLDER = re.compile(r"\{([a-z]+)\}")
TAKE = re.compile(r"^t\d{2}$")
STEP_SKILLS = {
    "object-swap": ["seed-genjutsu"],
    "motion-recast": ["seed-genjutsu"],
    "hook-opening": ["seedance-ugc-ads", "seedance-prompt"],
    "language-dub": ["audio-dubbing", "seedance-prompt-25-dialogue", "ad-captions"],
    "market-adapt": [LOCALIZE_SKILL],
    "ratio-reframe": ["ad-delivery-formats"],
}
STEP_OUTPUT_SUFFIX = {"language-dub": ".wav"}
STEP_NOTES = {
    "hook-opening": (
        "Resolve duration from the selected operation profile; preserve the hero's "
        "recorded opening span and request approval for any necessary trim"
    ),
    "language-dub": (
        "Mux the dubbed audio onto the hero picture in post and place the muxed "
        "take in the variant shot"
    ),
    "ratio-reframe": (
        "Reframe per placement with ad-delivery-formats; no provider operation "
        "or registry entry"
    ),
}
LOCALIZE_REMINDER = (
    "No command here: ad-localize plans, reviews and registers its own "
    "operations for the per-element levels recorded in the market inventory"
)
MARKET_ESTIMATE_NOTE = (
    "Market rows use the supplied market unit cost as an estimate; the real cost "
    "depends on the per-element adaptation levels chosen in ad-localize, which "
    "estimates and registers its own operations"
)
RATIO_COST_NOTE = (
    "Ratio rows default to 0 USD because a Studio reframe is not a provider "
    "operation; set a ratio unit cost only to estimate native per-ratio regeneration"
)
REGISTER_PROCEDURE = [
    "Write the variant shot manifest at studio.manifest with studio.frontmatter",
    "Write and freeze the row prompt at the --prompt path",
    "Run hash_command; bind required compliance evidence (and strict prompt-review) to request_sha256",
    "Resolve failing or incomplete required evidence, then run register_command",
    "Submit only a registered operation, in 'after' order, under the project approval mode",
    (
        "A row with base_variant starts from that variant's selected take; an "
        "operation with 'after' uses the selected take of the named variant as "
        "its source, and a step owned by another row is never registered again"
    ),
    (
        "Inspect and select the evidenced preview with a hash-bound decision in both "
        "review modes; exact legacy native bindings retain 480p boolean Draft. "
        "Promote only selected native tasks individually; ordinary finals use "
        "--stage final with per-row selected-preview lineage. Optional none-preview "
        "operations need no invented preview; audio and delivery get no video controls. "
        "Every final needs fresh inspection; a retake uses a new --take"
    ),
]
PROVIDER_ROUTES = {"object-swap", "motion-recast", "hook-opening", "language-dub"}
AUDIO_ROUTES = {"language-dub"}
SOURCE_PRESERVING_ROUTES = {"object-swap", "motion-recast"}
COMPLIANCE_RULES = (
    "ad.claims_supported",
    "ad.no_fabricated_testimonial",
    "brand.copy_rules",
    "library.pin_current",
)
COMMON_RULES = (
    *COMPLIANCE_RULES,
    "ad.variant_one_axis",
    "ad.variant_count_gate",
)
VIDEO_RULES = ("video.text_free",)
SHOT_RULES = ("shot.plan_bound", "shot.variety", "shot.axis_carry")
STATIC_BY_DESIGN = (
    "ugc",
    "ugc-how-to",
    "ugc-unboxing",
    "product-review",
    "ugc-virtual-try-on",
    "ugc-preset",
    "talking-head",
    "avatar",
    "news",
    "frame-break",
    "user-lock",
)


def slug(value: str) -> str:
    text = value.lower().replace(":", "x")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def active_axes(matrix: dict[str, Any]) -> list[str]:
    return [axis for axis in AXES if axis in matrix["axes"]]


def named_axes(matrix: dict[str, Any]) -> list[str]:
    fixed = matrix["hero"]["values"]
    return [axis for axis in AXES if axis in fixed or axis in matrix["axes"]]


def default_naming(axes: list[str]) -> str:
    return "_".join(
        ["{campaign}", "{concept}", *(f"{{{axis}}}" for axis in axes), "v{nn}"]
    )


def semantic_findings(matrix: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []
    for key, value in matrix.get("unit_cost_usd", {}).items():
        if value is None:
            continue
        try:
            finite = math.isfinite(value)
        except OverflowError:
            finite = False
        if not finite:
            findings.append(
                Finding(
                    "cost.unit_invalid",
                    "Unit cost must be finite or null for unknown",
                    f"unit_cost_usd.{key}",
                )
            )
    axes = active_axes(matrix)
    hero_values = matrix["hero"]["values"]
    for axis in axes:
        if axis not in hero_values:
            findings.append(
                Finding(
                    "matrix.hero_values",
                    f"hero.values has no value for axis {axis}",
                    "hero.values",
                )
            )
    named = named_axes(matrix)
    allowed = {"campaign", "concept", "nn", *named}
    naming = matrix.get("naming", default_naming(named))
    unknown = sorted(set(PLACEHOLDER.findall(naming)) - allowed)
    if unknown:
        findings.append(
            Finding(
                "matrix.naming",
                f"Unknown naming placeholders: {', '.join(unknown)}",
                "naming",
            )
        )
    if matrix["strategy"] == "full_factorial" and not matrix.get("notes", "").strip():
        findings.append(
            Finding(
                "matrix.factorial_request",
                "full_factorial needs notes recording the user's explicit request "
                "for every combination (ad.variant_one_axis)",
                "notes",
            )
        )
    return findings


def load_matrix(path: Path) -> tuple[dict[str, Any], list[Finding]]:
    document = json.loads(path.read_text(encoding="utf-8"))
    findings = schema_findings(document, "variant-matrix.schema.json")
    if findings:
        return document, findings
    return document, semantic_findings(document)


def levels(matrix: dict[str, Any], axis: str) -> list[str]:
    hero = matrix["hero"]["values"][axis]
    return [hero, *(value for value in matrix["axes"][axis] if value != hero)]


def variant_count(matrix: dict[str, Any]) -> int:
    counts = [len(levels(matrix, axis)) for axis in active_axes(matrix)]
    if matrix["strategy"] == "full_factorial":
        return math.prod(counts) - 1
    return sum(count - 1 for count in counts)


def combinations(matrix: dict[str, Any]) -> list[dict[str, str]]:
    axes = active_axes(matrix)
    hero = {axis: matrix["hero"]["values"][axis] for axis in named_axes(matrix)}
    if matrix["strategy"] == "full_factorial":
        grid = itertools.product(*(levels(matrix, axis) for axis in axes))
        return [{**hero, **dict(zip(axes, values, strict=True))} for values in grid]
    rows = [hero]
    for axis in axes:
        rows.extend({**hero, axis: value} for value in levels(matrix, axis)[1:])
    return rows


def step_cost_key(route: str, axes: list[str]) -> str:
    return RECAST_COST_KEY if route == "motion-recast" else axes[0]


def plan_steps(values: dict[str, str], changed: list[str]) -> list[dict[str, Any]]:
    swaps = [axis for axis in SWAP_AXES if axis in changed]
    routed: list[tuple[str, list[str]]] = []
    if RECAST_TRIGGER <= set(swaps):
        routed.append(("motion-recast", swaps))
    else:
        routed.extend(("object-swap", [axis]) for axis in swaps)
    if "hook" in changed:
        routed.append(("hook-opening", ["hook"]))
    if "language" in changed:
        routed.append(("language-dub", ["language"]))
    if "market" in changed:
        routed.append(("market-adapt", ["market"]))
    if "ratio" in changed:
        routed.append(("ratio-reframe", ["ratio"]))
    steps: list[dict[str, Any]] = []
    lineage: list[str] = []
    for route, axes in routed:
        lineage.append(
            f"{route}:" + "+".join(f"{axis}={values[axis]}" for axis in axes)
        )
        step: dict[str, Any] = {
            "route": route,
            "axes": axes,
            "skills": STEP_SKILLS[route],
            "provider_operation": route in PROVIDER_ROUTES,
            "cost_key": step_cost_key(route, axes),
            "operation_key": ">".join(lineage),
        }
        if route == "hook-opening":
            step["generate_duration_s"] = None
        if route in STEP_NOTES:
            step["studio_note"] = STEP_NOTES[route]
        steps.append(step)
    return steps


def studio_target(name: str) -> dict[str, Any]:
    shot_id = f"variant-{slug(name)}"
    directory = f"scenes/{shot_id}"
    frontmatter = {"shot_id": shot_id, "title": name, "variant": name}
    return {
        "shot_id": shot_id,
        "directory": directory,
        "manifest": f"{directory}/shot.md",
        "frontmatter": frontmatter,
    }


def market_folder(campaign: str, market_id: str) -> str:
    return f"projects/{slug(campaign)}/markets/{market_id}"


def project_path(campaign: str, values: dict[str, str], changed: list[str]) -> str:
    parts = [campaign]
    if DELIVERY_ONLY_AXES & set(changed):
        parts.extend(values[axis] for axis in changed if axis not in DELIVERY_ONLY_AXES)
    return "projects/" + "-".join(slug(part) for part in parts)


def localize_target(
    campaign: str, values: dict[str, str], changed: list[str]
) -> dict[str, Any] | None:
    if "market" not in changed:
        return None
    market_id = values["market"]
    folder = market_folder(campaign, market_id)
    generated = [axis for axis in changed if axis not in DELIVERY_ONLY_AXES]
    variant_key = "-".join(slug(values[axis]) for axis in generated) or None
    work = f"{folder}/{variant_key}" if variant_key else folder
    return {
        "skill": LOCALIZE_SKILL,
        "market_id": market_id,
        "variant_key": variant_key,
        "card": f"{folder}/market.json",
        "inventory": f"{work}/inventory.md",
        "project": f"{project_path(campaign, values, changed)}-{market_id}",
    }


def delivery_target(
    campaign: str,
    values: dict[str, str],
    changed: list[str],
    localize: dict[str, Any] | None,
) -> dict[str, Any] | None:
    if "ratio" not in changed:
        return None
    base = localize["project"] if localize else project_path(campaign, values, changed)
    return {
        "skill": "ad-delivery-formats",
        "aspect": values["ratio"],
        "project": f"{base}-{slug(values['ratio'])}",
    }


def owned_projects(row: dict[str, Any]) -> list[tuple[str, str]]:
    if not DELIVERY_ONLY_AXES & set(row["changed_axes"]):
        return []
    values = row["values"]
    source = json.dumps(
        {axis: value for axis, value in values.items() if axis != "ratio"}
    )
    owned = (
        [(row["delivery"]["project"], json.dumps(values))] if row["delivery"] else []
    )
    if row["localize"]:
        owned.append((row["localize"]["project"], source))
    return owned


def project_collisions(rows: list[dict[str, Any]]) -> list[str]:
    owners: dict[str, set[str]] = {}
    for row in rows:
        for path, source in owned_projects(row):
            owners.setdefault(path, set()).add(source)
    return sorted(path for path, sources in owners.items() if len(sources) > 1)


def owned_steps(row: dict[str, Any]) -> list[dict[str, Any]]:
    return [step for step in row["steps"] if step["owner"] == row["name"]]


def owns_route(row: dict[str, Any], route: str) -> bool:
    return any(step["route"] == route for step in owned_steps(row))


def base_variant(name: str, steps: list[dict[str, Any]], hero: str) -> str:
    reused = [step["owner"] for step in steps if step["owner"] != name]
    return reused[-1] if reused else hero


def annotate_market_step(
    name: str, steps: list[dict[str, Any]], localize: dict[str, Any] | None
) -> list[dict[str, Any]]:
    if localize is None:
        return steps
    for step in steps:
        if step["route"] == "market-adapt" and step["owner"] == name:
            step["note"] = (
                f"Run {LOCALIZE_SKILL} with the market card {localize['card']} "
                "(market facts and level_default) and the per-element levels in "
                f"{localize['inventory']}; it plans, reviews and registers its own "
                f"paid operations and delivers into {localize['project']}"
            )
    return steps


def variant_name(matrix: dict[str, Any], values: dict[str, str]) -> str:
    fields = {
        "campaign": matrix["campaign"],
        "concept": matrix["concept"],
        "nn": f"{matrix.get('version', 1):02d}",
        **{axis: slug(value) for axis, value in values.items()},
    }
    naming = matrix.get("naming", default_naming(named_axes(matrix)))
    return PLACEHOLDER.sub(lambda match: fields[match.group(1)], naming)


def expand(matrix: dict[str, Any]) -> list[dict[str, Any]]:
    hero = {axis: matrix["hero"]["values"][axis] for axis in named_axes(matrix)}
    hero_name = variant_name(matrix, hero)
    owners: dict[str, str] = {}
    rows: list[dict[str, Any]] = []
    for index, values in enumerate(combinations(matrix)):
        changed = [axis for axis in values if values[axis] != hero[axis]]
        name = variant_name(matrix, values)
        steps = plan_steps(values, changed)
        for step in steps:
            step["owner"] = owners.setdefault(step["operation_key"], name)
        generated = any(
            step["owner"] == name and step["route"] not in DELIVERY_ROUTES
            for step in steps
        )
        localize = localize_target(matrix["campaign"], values, changed)
        rows.append(
            {
                "index": index,
                "name": name,
                "role": "variant" if changed else "hero",
                "values": values,
                "changed_axes": changed,
                "base_variant": base_variant(name, steps, hero_name)
                if changed
                else None,
                "steps": annotate_market_step(name, steps, localize),
                "studio": studio_target(name) if generated else None,
                "localize": localize,
                "delivery": delivery_target(
                    matrix["campaign"], values, changed, localize
                ),
            }
        )
    return rows


def gate_findings(matrix: dict[str, Any], rows: list[dict[str, Any]]) -> list[Finding]:
    findings: list[Finding] = []
    names = [row["name"] for row in rows]
    duplicates = sorted(name for name, count in Counter(names).items() if count > 1)
    if duplicates:
        findings.append(
            Finding(
                "matrix.unique_names",
                f"Variant names collide: {', '.join(duplicates)}",
                "naming",
            )
        )
    shot_ids = [row["studio"]["shot_id"] for row in rows if row["studio"]]
    shared = sorted(shot for shot, count in Counter(shot_ids).items() if count > 1)
    if shared and not duplicates:
        findings.append(
            Finding(
                "matrix.unique_shot_ids",
                f"Variant names map to the same Studio shot folder: {', '.join(shared)}",
                "naming",
            )
        )
    clashing = project_collisions(rows)
    if clashing:
        findings.append(
            Finding(
                "matrix.unique_projects",
                "Variant rows would build or render into the same localized or "
                f"delivery project: {', '.join(clashing)}",
                "axes",
            )
        )
    redundant = [
        row["name"]
        for row in rows
        if {"market", "language"} <= set(row["changed_axes"])
    ]
    if redundant:
        findings.append(
            Finding(
                "matrix.market_language",
                "Rows change market and language together: "
                f"{', '.join(redundant)}. Language belongs inside the market "
                f"adaptation; let {LOCALIZE_SKILL} set the market card's language, "
                "or test language and market one axis at a time",
                "axes",
            )
        )
    count = sum(row["role"] == "variant" for row in rows)
    if count == 0:
        findings.append(
            Finding("matrix.empty", "No axis value differs from the hero", "axes")
        )
    if count > AD_GROUP_CREATIVES:
        findings.append(
            Finding(
                "matrix.ad_group_size",
                f"{count} variants; plan them across ad groups of 3-5 creatives",
                "axes",
                "warning",
            )
        )
    return findings


def parse_unit_costs(items: list[str]) -> dict[str, float]:
    costs: dict[str, float] = {}
    for item in items:
        axis, separator, value = item.partition("=")
        if not separator or axis not in COST_KEYS:
            raise ValueError(
                "Expected --unit-cost <axis|motion-recast>=<usd> with a known "
                f"axis: {item}"
            )
        amount = float(value)
        if not math.isfinite(amount) or amount < 0:
            raise ValueError(f"Unit cost must be a finite non-negative number: {item}")
        costs[axis] = amount
    return costs


def unique_operations(
    rows: list[dict[str, Any]], units: dict[str, float | None]
) -> list[dict[str, Any]]:
    operations: dict[str, dict[str, Any]] = {}
    for row in rows:
        for step in row["steps"]:
            operation = operations.setdefault(
                step["operation_key"],
                {
                    "operation_key": step["operation_key"],
                    "owner": step["owner"],
                    "route": step["route"],
                    "axes": step["axes"],
                    "cost_key": step["cost_key"],
                    "unit_cost_usd": units.get(step["cost_key"]),
                    "used_by": [],
                },
            )
            operation["used_by"].append(row["name"])
    return list(operations.values())


def estimated_total(amounts: list[float | None]) -> float | None:
    if any(amount is None for amount in amounts):
        return None
    try:
        total = sum(amount for amount in amounts if amount is not None)
        return round(total, 2) if math.isfinite(total) else None
    except OverflowError:
        return None


def apply_costs(
    matrix: dict[str, Any], rows: list[dict[str, Any]], overrides: dict[str, float]
) -> tuple[dict[str, Any], list[Finding]]:
    units = {**DEFAULT_UNIT_COSTS, **matrix.get("unit_cost_usd", {}), **overrides}
    findings: list[Finding] = []
    missing = sorted(
        {
            step["cost_key"]
            for row in rows
            for step in row["steps"]
            if units.get(step["cost_key"]) is None
        },
        key=COST_KEYS.index,
    )
    if missing:
        findings.append(
            Finding(
                "cost.unit_missing",
                f"Unknown unit cost for: {', '.join(missing)}; forecast is informational",
                "unit_cost_usd",
                "warning",
            )
        )
    operations = unique_operations(rows, units)
    for row in rows:
        row["estimated_cost_usd"] = estimated_total(
            [units.get(step["cost_key"]) for step in owned_steps(row)]
        )
    total = estimated_total([operation["unit_cost_usd"] for operation in operations])
    if total is None and not missing:
        findings.append(
            Finding(
                "cost.total_unknown",
                "Forecast exceeds numeric reporting range; total is unknown",
                "unit_cost_usd",
                "warning",
            )
        )
    routes = {operation["route"] for operation in operations}
    summary: dict[str, Any] = {
        "unit_cost_usd": {key: units[key] for key in COST_KEYS if key in units},
        "total_estimated_usd": total,
        "unknown_cost_keys": missing,
        "currency": "USD",
        "estimate_note": (
            "Estimate from supplied unit costs, one unit per unique operation (a "
            "combined talent and location Motion Transfer costs one motion-recast "
            "unit) covering its draft and final. A row that reuses another row's "
            "operation adds nothing for it: each row's estimated_cost_usd counts "
            "only the operations it owns, and operations_estimate lists every "
            "unique operation with the rows that use it. Confirmed cost is recorded "
            "per operation after completion. Null means unknown, not free; "
            "forecasts never gate generation"
        ),
        "operations_estimate": operations,
    }
    if "market-adapt" in routes:
        summary["market_estimate_note"] = MARKET_ESTIMATE_NOTE
    if "ratio-reframe" in routes:
        summary["ratio_cost_note"] = RATIO_COST_NOTE
    return summary, findings


def shot_rule_exemption(route: str, static_by_design: str | None, camera_reason: str) -> str | None:
    if route in AUDIO_ROUTES:
        return "no video shot: audio re-voice of the hero soundtrack"
    if route in SOURCE_PRESERVING_ROUTES:
        return "source-preserving edit: keeps the hero's camera, cuts and timing"
    if static_by_design and camera_reason.strip():
        return f"static-by-design format: {static_by_design}: {camera_reason.strip()}"
    return None


def step_params(route: str, options: argparse.Namespace) -> list[str]:
    if route in AUDIO_ROUTES | DELIVERY_ROUTES:
        return []
    binding = getattr(options, "execution_profile", None)
    if binding is not None:
        evidence = binding["evidence"]
        values = (
            preview_params({"model": options.video_model, "extensions": {"execution_profile": binding}})
            if options.stage == "draft" else {"resolution": options.final_resolution}
        )
        if route == "hook-opening":
            duration = evidence["duration"]
            if duration["support"] != "verified" or not duration.get("minimum_s"):
                raise ValueError("Hook minimum duration is unknown in the selected profile")
            values["duration"] = duration["minimum_s"]
        return [f"{key}={json.dumps(value, ensure_ascii=False)}"
                for key, value in values.items()]
    resolution = (
        DRAFT_RESOLUTION if options.stage == "draft" else options.final_resolution
    )
    params = [f"resolution={resolution}"]
    if options.stage == "draft" and is_seedance_25(options.video_model):
        params.append("draft=true")
    if route == "hook-opening":
        params.append(f"duration={HOOK_MIN_DURATION_S}")
    return params


def step_rules(
    route: str, exemption: str | None, review_mode: str,
    hook_performance: str = "character",
) -> list[str]:
    if review_mode == "default":
        rules = list(COMPLIANCE_RULES)
    else:
        rules = list(COMMON_RULES)
        if route not in AUDIO_ROUTES:
            rules.extend(VIDEO_RULES)
        if exemption is None:
            rules.extend(SHOT_RULES)
    if route == "hook-opening" and hook_performance == "character":
        rules.append("acting.plan_bound")
    return rules


def flag_pairs(flag: str, values: list[str]) -> list[str]:
    return [item for value in values for item in (flag, value)]


def staged(step: dict[str, Any], stage: str) -> bool:
    return step["provider_operation"] and (
        stage != "final" or step["route"] not in AUDIO_ROUTES
    )


def staged_steps(row: dict[str, Any], stage: str) -> list[dict[str, Any]]:
    return [step for step in owned_steps(row) if staged(step, stage)]


def video_execution_stage(options: argparse.Namespace, selected: bool) -> str | None:
    if not requires_video_profile(options.video_model):
        return None
    if options.stage == "draft":
        kind = options.execution_profile["evidence"]["preview"]["kind"]
        if kind == "none":
            raise ValueError("No verified preview is available. Select an authorized final stage explicitly.")
        return "native_draft" if kind == "native_draft" else "ordinary_preview"
    return "ordinary_final" if selected else "direct_final"


def operation_commands(
    project: str, row: dict[str, Any], options: argparse.Namespace
) -> list[dict[str, Any]]:
    if row["studio"] is None:
        return []
    folder = row["studio"]["directory"]
    operations: list[dict[str, Any]] = []
    previous: str | None = None
    for step in row["steps"]:
        if not staged(step, options.stage):
            continue
        if step["owner"] != row["name"]:
            previous = step["owner"]
            continue
        route = step["route"]
        audio = route in AUDIO_ROUTES
        asset = f"{row['name']}_{options.take}_{'audio' if audio else options.stage}"
        params = step_params(route, options)
        selected = getattr(options, "ordinary_final_sources", {}).get(row["name"])
        if selected is not None and not audio:
            params = final_params(selected["source"], options)
        exemption = shot_rule_exemption(route, options.static_by_design, options.static_camera_reason)
        performance = route == "hook-opening" and options.hook_performance == "character"
        skills = list(step["skills"])
        if route == "hook-opening":
            if not exemption and not options.coverage_plan:
                exemption = "ordinary shot: carry the event and confirmed axes directly into the prompt"
            skills = [
                skills[0], *(["acting-direction"] if performance else []),
                *([] if exemption else ["seedance-shot-design"]),
                *(["seedance-acting-console"] if performance else []), *skills[1:],
            ]
        rules = step_rules(route, exemption, options.review_mode, options.hook_performance)
        base = [
            "uv",
            "run",
            "python",
            ".agents/scripts/prepare_request.py",
            "--project",
            project,
            "--asset",
            asset,
            "--prompt",
            f"{folder}/prompt_{asset}.md",
            "--model",
            options.audio_model if audio else options.video_model,
            "--operation",
            options.audio_operation if audio else options.video_operation,
            *operation_binding_flags(options, audio, selected is not None),
            *(
                ["--ordinary-final-source", selected["intent"]["source_operation_id"],
                 "--ordinary-final-decision", selected["intent"]["decision_path"],
                 *source_reference_flags(selected["source"])]
                if selected is not None and not audio else []
            ),
            *flag_pairs("--param", params),
            "--expected-output",
            f"{folder}/{asset}{STEP_OUTPUT_SUFFIX.get(route, '.mp4')}",
            *flag_pairs("--required-rule", rules),
        ]
        operations.append(
            {
                "asset": asset,
                "route": route,
                "stage": options.stage,
                "take": options.take,
                "skills": skills,
                "after": previous,
                "params": params,
                "required_rules": rules,
                "shot_rule_exemption": exemption,
                "performance_scope": (
                    "New character performance: bind the plan in shot.md; preserve copy, CTA, claims and hero body"
                    if performance else
                    "Non-performance hook: record applicability evidence"
                    if route == "hook-opening" else
                    "Inherited source performance; preserve actions and edit scope"
                ),
                "hash_command": base,
                "register_command": [
                    *base,
                    "--review",
                    f"{folder}/review_{asset}.json",
                    "--write",
                    "--register",
                ],
                "references_note": "Add --ref path:role:manifest for every approved reference the reviewed prompt binds",
            }
        )
        previous = row["name"]
    return operations


def project_file(project: Path, relative: str | None) -> Path | None:
    if not relative or Path(relative).is_absolute():
        return None
    root = project.resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        return None
    return path


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hero_findings(hero: dict[str, Any], project: Path) -> list[Finding]:
    findings: list[Finding] = []
    decision_file = project_file(project, hero.get("decision_ref"))
    if decision_file is None:
        findings.append(
            Finding(
                "matrix.hero_decision",
                "hero.decision_ref must name the approval decision record as a "
                "regular file inside --project",
                "hero.decision_ref",
            )
        )
    else:
        try:
            decision = json.loads(decision_file.read_bytes())
            validation = decision_findings(project, decision, require_current_project=True)
            if validation:
                findings.extend(validation)
            elif (
                decision["decision_type"] != "variant_selection"
                or hero["decision_ref"] != f"decisions/{decision['decision_id']}.json"
                or decision["asset_id"] != hero["shot_id"]
                or decision["subject_path"] != hero.get("take_file")
                or decision["selected_variant"] != Path(decision["subject_path"]).name
                or decision["selected_sha256"] != hero["sha256"]
            ):
                findings.append(Finding(
                    "matrix.hero_decision", "Decision must approve this shot, take file and digest",
                    "hero.decision_ref",
                ))
        except (OSError, ValueError, UnicodeError) as error:
            findings.append(Finding("matrix.hero_decision", str(error), "hero.decision_ref"))
    take = project_file(project, hero.get("take_file"))
    if take is None:
        findings.append(
            Finding(
                "matrix.hero_take",
                "hero.take_file must name the approved hero take as a regular file "
                "inside --project",
                "hero.take_file",
            )
        )
    elif hero["sha256"] and file_sha256(take) != hero["sha256"]:
        findings.append(
            Finding(
                "matrix.hero_hash_mismatch",
                "The hero take no longer matches hero.sha256; re-approve the hero "
                "before planning variants",
                "hero.sha256",
            )
        )
    return findings


def register_findings(matrix: dict[str, Any], project: Path) -> list[Finding]:
    findings: list[Finding] = []
    if matrix["status"] != "approved":
        findings.append(
            Finding(
                "matrix.status",
                "Only an approved matrix may be prepared for registration",
                "status",
            )
        )
    if not matrix["hero"]["sha256"]:
        findings.append(
            Finding(
                "matrix.hero_hash",
                "hero.sha256 must bind the approved hero take",
                "hero.sha256",
            )
        )
    findings.extend(hero_findings(matrix["hero"], project))
    return findings


def unresolved(value: str | None) -> bool:
    return not value or not value.strip() or "<" in value or ">" in value


def operation_binding_flags(options: argparse.Namespace, audio: bool, selected: bool = False) -> list[str]:
    capabilities = options.audio_capabilities or options.capabilities if audio else options.capabilities
    provider = options.audio_expected_provider or options.expected_provider if audio else options.expected_provider
    revision = options.audio_expected_tool_schema_revision or options.expected_tool_schema_revision if audio else options.expected_tool_schema_revision
    flags = ["--transport", options.transport, "--capabilities", capabilities]
    binding = getattr(options, "audio_execution_profile" if audio else "execution_profile", None)
    if binding is not None:
        flags += ["--expected-provider", provider, "--expected-tool-schema-revision", revision]
    if not audio and (stage := video_execution_stage(options, selected)):
        flags += ["--execution-stage", stage]
    return flags


def final_params(source: dict[str, Any], options: argparse.Namespace) -> list[str]:
    values = {**source["params"], "resolution": options.final_resolution}
    return [f"{key}={json.dumps(value, ensure_ascii=False)}" for key, value in values.items()]


def source_reference_flags(source: dict[str, Any]) -> list[str]:
    flags = []
    for reference in source["references"]:
        approval = reference["approval_evidence"]
        fields = [reference["path"], reference["role"], approval["manifest"], approval["field"]]
        if approval["field"] == "selected_variants":
            fields.append(approval["key"])
        flags += ["--ref", ":".join(fields)]
        if approval.get("evidence_type") == "legacy":
            flags += ["--ref-legacy", f"{reference['path']}={approval['legacy_asset_id']}"]
    return flags


def option_findings(
    rows: list[dict[str, Any]], options: argparse.Namespace
) -> list[Finding]:
    findings: list[Finding] = []
    routes = {
        step["route"]
        for row in rows
        if row["role"] == "variant"
        for step in staged_steps(row, options.stage)
    }
    if (
        routes - AUDIO_ROUTES - DELIVERY_ROUTES
        and options.stage != "draft"
        and (
            is_seedance_25(options.video_model or "")
            or (getattr(options, "execution_profile", None) is not None
                and options.execution_profile["evidence"]["preview"]["kind"] == "native_draft")
        )
    ):
        findings.append(
            Finding(
                "seedance.draft_promotion",
                "Native previews start with --stage draft in both review modes. "
                "For finals, prepare each selected native draft_task_id with only "
                "supported output settings; this matrix has no per-row draft task "
                "selection and cannot emit native promotions. A delivery target "
                "alone does not authorize a fresh non-draft request.",
                "--stage",
            )
        )
    if (
        routes - AUDIO_ROUTES - DELIVERY_ROUTES
        and options.stage != "draft"
        and unresolved(options.final_resolution)
    ):
        findings.append(
            Finding(
                "register.final_resolution",
                "Production/final video needs a verified --final-resolution at the delivery target",
                "--final-resolution",
            )
        )
    needed: list[str] = []
    if routes - AUDIO_ROUTES - DELIVERY_ROUTES:
        needed += ["video_model", "video_operation"]
    if routes & AUDIO_ROUTES:
        needed += ["audio_model", "audio_operation"]
    if routes - AUDIO_ROUTES - DELIVERY_ROUTES:
        needed.append("capabilities")
    if routes & AUDIO_ROUTES and unresolved(options.audio_capabilities or options.capabilities):
        needed.append("audio_capabilities")
    missing = [name for name in needed if unresolved(getattr(options, name))]
    if missing:
        flags = ", ".join(f"--{name.replace('_', '-')}" for name in missing)
        findings.append(
            Finding(
                "register.placeholder",
                f"Pass resolved values for {flags} before register commands are printed",
                "register",
            )
        )
    return findings


def matrix_profile_findings(rows: list[dict[str, Any]], options: argparse.Namespace) -> list[Finding]:
    routes = {step["route"] for row in rows for step in staged_steps(row, options.stage)}
    findings = audio_profile_findings(routes, options)
    if not routes - AUDIO_ROUTES - DELIVERY_ROUTES:
        return findings
    path = project_file(options.project, options.capabilities)
    if path is None:
        if is_seedance_25(options.video_model or "") and not (
            options.expected_provider or options.expected_tool_schema_revision
        ):
            return findings
        return [Finding("model.supported_mode", "Video capability profile is missing or unknown")]
    evidence = json.loads(path.read_text())
    if not isinstance(evidence, dict) or evidence.get("schema_version", 1) != 2:
        if is_seedance_25(options.video_model or ""):
            return findings
        return [Finding("model.supported_mode", "Non-legacy video needs a verified version 2 operation profile")]
    binding = {
        "destination": {
            "model": options.video_model,
            "provider": options.expected_provider,
            "operation": options.video_operation,
            "transport": options.transport,
            "tool_schema_revision": options.expected_tool_schema_revision,
        },
        "evidence": evidence,
    }
    request = {
        "model": options.video_model, "operation": options.video_operation,
        "transport": options.transport, "extensions": {"execution_profile": binding},
    }
    video_findings = profile_findings(request, evidence)
    if video_findings:
        return [*findings, *video_findings]
    options.execution_profile = binding
    options.ordinary_final_sources = {}
    try:
        selections = {}
        for item in options.ordinary_final_selection:
            row_name, separator, value = item.partition("=")
            source_id, colon, decision = value.partition(":")
            if not separator or not colon or not row_name or not source_id or not decision or row_name in selections:
                raise ValueError("Expected unique --ordinary-final-selection <row>=<source-operation>:<decision-path>")
            selections[row_name] = (source_id, decision)
        if selections and (options.stage == "draft" or evidence["preview"]["kind"] != "ordinary"):
            raise ValueError("Ordinary-final selections require an ordinary final stage")
        executable_rows = {
            row["name"] for row in rows if any(
                step["route"] not in AUDIO_ROUTES | DELIVERY_ROUTES for step in staged_steps(row, options.stage)
            )
        }
        if set(selections) - executable_rows:
            raise ValueError("Ordinary-final selection names no executable row")
        for row in rows:
            for step in staged_steps(row, options.stage):
                route = step["route"]
                if route in AUDIO_ROUTES | DELIVERY_ROUTES:
                    continue
                extensions: dict[str, Any] = {"execution_profile": binding}
                stage = video_execution_stage(options, row["name"] in selections)
                if stage:
                    extensions["execution_stage"] = stage
                candidate = {
                    **request, "params": parse_params(step_params(route, options)),
                    "references": [], "extensions": extensions,
                }
                if options.stage != "draft" and evidence["preview"]["kind"] == "ordinary":
                    if row["name"] in selections:
                        intent, source = ordinary_final_binding(options.project, *selections[row["name"]])
                        options.ordinary_final_sources[row["name"]] = {"intent": intent, "source": source}
                        extensions["execution_profile"] = {**binding, "ordinary_final": intent}
                        if stage:
                            asset = f"{row['name']}_{options.take}_{options.stage}"
                            candidate["operation_id"] = default_operation_id(options.video_model, asset)
                            candidate["asset_id"] = asset
                            extensions["expected_output"] = f"{row['studio']['directory']}/{asset}{STEP_OUTPUT_SUFFIX.get(route, '.mp4')}"
                        candidate = {
                            **source, **candidate, "references": source["references"],
                            "params": parse_params(final_params(source, options)),
                        }
                        findings.extend(ordinary_final_findings(options.project, candidate))
                    elif evidence["workspace_policy"]["preview_required"]:
                        raise ValueError("Required ordinary preview needs per-row --ordinary-final-selection")
                findings.extend(capability_findings(candidate, evidence))
    except ValueError as error:
        findings.append(Finding("model.supported_mode", str(error)))
    return findings


def audio_profile_findings(routes: set[str], options: argparse.Namespace) -> list[Finding]:
    if not routes & AUDIO_ROUTES:
        return []
    path = project_file(options.project, options.audio_capabilities or options.capabilities)
    if path is None:
        return [Finding("model.supported_mode", "Audio capability evidence is missing")]
    evidence = json.loads(path.read_text())
    request = {
        "model": options.audio_model, "operation": options.audio_operation,
        "transport": options.transport, "params": {}, "references": [],
    }
    if isinstance(evidence, dict) and evidence.get("schema_version") == 2:
        binding = {
            "destination": {
                "model": options.audio_model, "operation": options.audio_operation,
                "transport": options.transport,
                "provider": options.audio_expected_provider or options.expected_provider,
                "tool_schema_revision": options.audio_expected_tool_schema_revision or options.expected_tool_schema_revision,
            },
            "evidence": evidence,
        }
        request["extensions"] = {"execution_profile": binding}
        options.audio_execution_profile = binding
    return capability_findings(request, evidence)


def run(args: argparse.Namespace) -> tuple[dict[str, Any], list[Finding]]:
    matrix, findings = load_matrix(args.matrix)
    if findings:
        return {}, findings
    count = variant_count(matrix)
    result: dict[str, Any] = {
        "campaign": matrix["campaign"],
        "concept": matrix["concept"],
        "strategy": matrix["strategy"],
        "variant_count": count,
        "max_variants": matrix["max_variants"],
    }
    if count > matrix["max_variants"]:
        return {**result, "rows": []}, [
            Finding(
                "matrix.max_variants",
                f"{count} variants exceed max_variants {matrix['max_variants']}",
                "max_variants",
            )
        ]
    rows = expand(matrix)
    findings = gate_findings(matrix, rows)
    if args.command != "plan":
        summary, cost_findings = apply_costs(
            matrix, rows, parse_unit_costs(args.unit_cost)
        )
        result.update(summary)
        findings.extend(cost_findings)
    result["rows"] = rows
    if args.command == "register":
        args.review_mode = project_review_mode(args.project)
        args.stage = args.stage or "draft"
        result["review_mode"] = args.review_mode
        if not TAKE.fullmatch(args.take):
            raise ValueError(f"--take must look like t01: {args.take}")
        findings.extend(register_findings(matrix, args.project))
        findings.extend(matrix_profile_findings(rows, args))
        findings.extend(option_findings(rows, args))
        if not blocking(findings):
            result["dry_run"] = True
            result["stage"] = args.stage
            result["take"] = args.take
            result["procedure"] = REGISTER_PROCEDURE
            result["operations"] = {
                row["name"]: operation_commands(str(args.project), row, args)
                for row in rows
                if row["role"] == "variant"
            }
            localize = [
                {
                    "variant": row["name"],
                    **row["localize"],
                    "reminder": LOCALIZE_REMINDER,
                }
                for row in rows
                if row["localize"] and owns_route(row, "market-adapt")
            ]
            if localize:
                result["localize"] = localize
    return result, findings


def blocking(findings: list[Finding]) -> bool:
    return any(finding.severity == "error" for finding in findings)


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(
        description="Expand, cost and plan registration of an ad variant matrix; never calls a provider"
    )
    commands = cli.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan")
    plan.add_argument("matrix", type=Path)
    cost = commands.add_parser("cost")
    cost.add_argument("matrix", type=Path)
    cost.add_argument("--unit-cost", action="append", default=[])
    register = commands.add_parser("register")
    register.add_argument("matrix", type=Path)
    register.add_argument("--project", type=Path, required=True)
    register.add_argument("--unit-cost", action="append", default=[])
    register.add_argument("--video-model")
    register.add_argument("--video-operation")
    register.add_argument("--audio-model")
    register.add_argument("--audio-operation")
    register.add_argument("--capabilities")
    register.add_argument("--audio-capabilities")
    register.add_argument("--audio-expected-provider")
    register.add_argument("--audio-expected-tool-schema-revision")
    register.add_argument("--ordinary-final-selection", action="append", default=[])
    register.add_argument("--expected-provider")
    register.add_argument("--expected-tool-schema-revision")
    register.add_argument("--transport", choices=("ark-mcp", "arkcli", "curl", "seed-mcp"), default="ark-mcp")
    register.add_argument("--stage", choices=("production", "draft", "final"))
    register.add_argument("--final-resolution")
    register.add_argument("--take", default="t01")
    register.add_argument("--coverage-plan", action="store_true", help="Use specialist coverage for requested or difficult hook shots")
    register.add_argument("--static-by-design", choices=STATIC_BY_DESIGN)
    register.add_argument("--static-camera-reason", default="", help="Brief, source or selected preset camera lock")
    register.add_argument(
        "--hook-performance", choices=("character", "non-performance"), default="character",
        help="Character hooks require acting evidence in both modes; non-performance hooks record why it does not apply",
    )
    return cli


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        result, findings = run(args)
    except (OSError, ValueError, TypeError, UnicodeError, YAMLError) as error:
        result, findings = {}, [Finding("input.readable", str(error))]
    print(
        json.dumps(
            {
                "ok": not blocking(findings),
                **result,
                "findings": [asdict(f) for f in findings],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return int(blocking(findings))


if __name__ == "__main__":
    sys.exit(main())
