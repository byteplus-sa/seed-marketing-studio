# Seedance Execution Profiles

**Keep the requested model and route.** Use the same creative prompt skill
across versions. Resolve execution separately through the active provider.
Confirm the public model ID, current tool, operation, transport, region, billing
route and project access before dispatch. Keep private endpoints, credentials
and signed URLs out of profiles. Discovery alone cannot establish access.
A conflict leaves the creative prompt available without authorizing a switch.

If supplied, `access` must identify a verified project-scoped source for
the selected route. An explicit denial or unresolved access blocks execution
even when the operation is generally available.

## Versioned Evidence

**New Seedance bindings require version 2 evidence**, even for standalone
request preparation. Historical records remain readable. Evidence version
is independent of request version. Each `schema_version: 2` profile covers
one exact operation and requires `profile_id`, `provider`, `model`, `operation`,
`transport`, `tool_schema_revision`, `source`, `verified_at`, `valid_until`,
explicit `support`, self-contained `parameters`, `required_parameters` when
needed, roles/counts, `modality_limits` and `parameter_constraints`.
Support is `verified`, `unsupported` or `unknown`, never an inferred boolean.
Constraints are self-contained JSON Schema clauses; remote references are rejected.
The verified interval must include the current execution time.

Resolve expected provider and schema revision from the intended destination
independently of the evidence being checked. Preparation requires
`--capabilities <project-relative-json> --expected-provider <provider>
--expected-tool-schema-revision <revision>`; existing `--model`, `--operation`
and `--transport` complete the identity. Those expectations are not read from
the capability record. Freeze both destination and evidence in
`extensions.execution_profile`. New profile-bearing hashes include that object;
hash algorithms and historical fixture fields without a profile stay unchanged.

Preparation/registration reject findings before request or registry writes.
The existing submitting transition rechecks the persisted profile's destination,
schema, validity, parameters and preview controls through
`prepared_evidence_findings`. Tampering invalidates the hash. Already-submitted
tasks with known IDs use `adopt_submitted_operation`. This records the
acknowledged or terminal task atomically and preserves the historical hash.
Reconcile ambiguous acceptance through the original connection and task ID.

## Execution stage

For a new binding pass `--execution-stage` to `prepare_request.py`. The
reviewed request stores the stage in `extensions.execution_stage` alongside
the frozen profile. The stage enters the request digest only when present.
Keep it out of provider parameters. Use a short operation such as `generate`,
`edit` or `extend`. Preserve historical tool names only on existing records.

| Stage | Required behavior |
| --- | --- |
| `ordinary_preview` | Authorize one ordinary output at the verified preview settings. Save its task ID for recovery only. |
| `ordinary_final` | Use the selected ordinary preview and decision below. These two options also identify the stage unambiguously. Use a fresh operation ID, asset ID, output path and review. |
| `direct_final` | Authorize one final at the verified target. The profile must permit skipping the preview with `workspace_policy.preview_required: false`. |
| `native_draft` | Use only verified native controls. Record each returned task ID immediately. |
| `promotion` | Use a selected native task with matching source, verified promotion, target and expiry. |

**The [reviewed restrictions](seedance-constraints.json) can only limit the
operation profile.** The December 2026 [ModelArk release table](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/seedance-2-5-and-2-6)
and [creation API](https://ai.byteplus.com/ark/region:ap-southeast-1/docs/create-video-generation-task-api)
exclude native Draft and promotion for both current 2.6 IDs. Omit `draft`
even when false, and omit `draft_task_id`. Regular 2.6 may use `720p`,
`1080p` or `4k` only where verified. A 720p preview is a paid output.
A final generated later can differ. Never add an unrequested paid preview.

For provisional 2.6 Flash, record `access.status` as `verified`,
`access.project_scoped` as true and a nonempty, non-secret `access.source`
for that exact operation and route. Recheck current access on the intended
project. Never copy a sibling profile or infer entitlement from pricing.
The 2.5 Flash 480p option remains an ordinary output. Review restrictions
against current official evidence before enabling new native capabilities.
Keep historical attempts unchanged.

## Preview Mechanics

`workspace_policy.preview_required` is separate from `preview.support`, `kind`
and exact `params`. Kind is `native_draft`, `ordinary`, `none` or `unknown`.
Exact retained bindings are `dreamina-seedance-2-5-260628`, `seedance-2.5`,
`seedance-2-5`, `byteplus-seedance-2-5-premium-261001` and
`dreamina-seedance-2-5-premium-261001`. They retain mandatory boolean native
`draft: true` and explicit `resolution: "480p"` in both review modes.
They are exact compatibility identities, not regex patterns or promises that
an alias is exposed by today's server.

The retained 2.0 Standard, Fast and Mini IDs and the historical
`seedance-2-0-fast` alias keep ordinary legacy preparation. The matrix
requires a verified operation profile outside the exact native legacy set.
Ordinary previews use only evidenced controls and are non-promotable.
An evidenced `preview: {support: unsupported, kind: none, params: {}}` is valid
only when `workspace_policy.preview_required` is false and the operation itself
is verified. Unknown preview support is not evidenced absence. Required preview
and exact legacy native policy remain enforced.
Flash's exact imported declaration does not authorize invented duration,
Draft or preview values. Unknown profile requirements block execution, not
creative prompt-only writing. No silently dropped Draft flag.

Native promotion needs the exact registered successful full-source native task,
unchanged prompt/references, matching transport/operation/profile, actual
hash-bound selection and unexpired evidence/source. Version 2 requires
`promotion.support: verified`, `max_age_seconds`, supported `resolutions` and
`extensions.provider_completed_at` on the source. Record the actual
provider-reported timestamp through `transition_operation(...,
provider_completed_at=...)` or `operation_store.py transition
--provider-completed-at`; see the [lifecycle API](production-policy.md#local-preflight-tooling).
Missing evidence stays unresolved; local polling time is not completion evidence.
Reinspect actual finals.
Historical plain tasks never become native Draft through a new profile.
Nonlegacy native controls and selected-source eligibility come from the verified
native preview parameters, including boolean `draft: true` and its evidenced
resolution, not an arbitrary 480p predicate. Profile parity applies whenever
either promotion side is profiled; wholly unprofiled history keeps its hash rules.

## Ordinary Finals

Use `prepare_request.py --ordinary-final-source <registered-operation-id>
--ordinary-final-decision <decisions/id.json>` with the same independently
resolved destination and evidence. Preparation freezes an `ordinary_final`
object inside `extensions.execution_profile`, so existing profile-aware hash
consumers bind intent and lineage without changing no-profile hash algorithms:
`kind: ordinary_final`, `source_operation_id`, `source_request_sha256`,
`decision_path` and `decision_sha256`.

The selected source must be one registered successful terminal ordinary preview
with the exact destination/evidence, prompt, references, creative parameters and
current source digest. Validate decision identity, artifact/review/upstream
hashes and project policy. Validate final controls independently against the
operation schema. The final has a new registry identity, review and authorization;
submission rechecks the persisted selection and source. Missing, stale, failed,
unselected or changed sources block before writes. Intent does not disable
`preview_required` and does not authorize changed creative inputs. Neither
ordinary previews nor ordinary finals carry `draft` or `draft_task_id`.

## Variant Compiler

`variant_matrix.py register` accepts the same independent provider, revision
and transport options, including `--transport seed-mcp`. For new Seedance
bindings, `--stage draft` selects the verified ordinary or native preview.
When a preview is unavailable, select an authorized `--stage final` explicitly.
Use the profile's exact `--final-resolution` token, including `4k` where
supported. Both emitted commands carry the same resolved execution stage.
The compiler derives hook duration from verified `duration.minimum_s` and
preview fields from the frozen profile. A prompt-only
`plan` leaves generation duration unresolved. Audio/delivery rows get no video
controls. Resolve evidence and independent destination per executable operation:
video uses `--capabilities`, `--expected-provider`,
`--expected-tool-schema-revision`; audio can use `--audio-capabilities`,
`--audio-expected-provider`, `--audio-expected-tool-schema-revision`.
Audio-only invocations may use the common flags for their audio destination;
mixed operations require separate matching evidence. Each operation's emitted
hash and register commands reuse identical capability, destination and transport
flags. Audio has no video controls or video prerequisite. Delivery has no
provider command. Shared lineage, costs and `max_variants` remain unchanged.
The matrix cannot emit native promotions because it has no per-row selected
task identity; hand off each actual selected task for individual preparation.
For required ordinary previews, `--stage final` needs
`--ordinary-final-selection <row-name>=<source-operation-id>:<decision-path>`
for each executable row. Preserve source creative parameters and references in
the actual final command; compile-time validation never replaces final preflight.
Optional absent-preview operations emit no invented preview parameters.

## Imported Compatibility

The imported unified `seedance_create_task` and `gen_task_get` names remain
unchanged. Historical separate 2.5/Premium names in the consolidated reference describe
their original binding only. Current regular 2.5 ordinary 4K declarations do
not imply 4K native promotion; imported promotion and Flash limits remain
distinct. Resolve account, tool and provider exposure through current evidence.
No model activation, generation, default migration or fallback is implicit.
