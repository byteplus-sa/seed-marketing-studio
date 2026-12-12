# Character Scene Image

Focused preparation and execution branch for [object swap](object-swap.md).
Marketing's `seed-genjutsu` orchestrator owns both stages under its existing
[execution](execution.md) and [production policy](../../../contracts/production-policy.md).
The still is a composited scene hypothesis to inspect, not proof of fidelity.

## Policy

Apply to **character-class object swaps only**. Record effective
`scene_image: on|off` in the handoff and existing shot notes, not as a provider
parameter or a new workspace-preference field. An absent choice means
**default-on** (`scene_image: on`). Explicit user off wins over the default or
conflicting brief preference. Otherwise preserve the active brief's confirmed
choice. Invalid or ambiguous choices remain unresolved, not silently on or off.
Outfit, product, prop/object and location swaps and VFX remain unchanged.
Restyle and motion transfer use [visual-reference preparation](visual-reference.md),
not this character recipe. Its scoped adapter reuses the lifecycle below without
changing character input order or the downstream @Image2 scene slot.

**Default-on is not authorization.** For production, announce the still stage
and proceed when existing authorized production scope covers necessary image
preparation and the dependent video. Do not require another per-stage approval,
repeat settled authorization or invent financial approval beyond local policy.
Honor explicit off, words-only and no-image-generation limits as opt-outs;
never generate an image against those instructions.
Review and creative approval remain separate from generation authorization.
Explicit off uses direct selected character views without a scene stage.
Missing capability evidence never selects the off recipe.

## Inputs And Lineage

Keep stage-one reference order fixed:

| Binding | Required input | Authority |
| --- | --- | --- |
| Image1 | Approved individual character view with current hash and selection | Target identity, hair, body proportions, clothing and accessories |
| Image2 | Actual unmodified source frame from the original video | Original camera, framing, placement, pose, contacts, occlusions, environment and lighting |

Use a clean individual view, not a multi-view sheet. A face-only portrait with
unknown build or wardrobe leaves required inputs unresolved. Do not manufacture
a missing view, crop a board or treat an unselected image as approved.

Select a representative decoded frame where the named person and contacts can
be inspected; it need not be the first frame. Record its **measured timestamp**,
`source_sha256`, `frame_sha256`, decoded `frame_index`, PTS, `time_base`,
source-relative path lineage, dimensions and extraction method. A requested
seek time or rounded clip label is not decoded timestamp evidence.
Keep the original video and frame unchanged. Lossless full-frame decoding is
eligible; document orientation/decoding, not silent crop, repaint, retouch,
reframe or replacement. A supplied still without original-video lineage is not
the source frame. Missing measurements, hashes or selection remain unresolved.

Storyboard grids, panels, animatics, control boards and **board-origin crops
are forbidden** for either input and the downstream scene slot, even if
approved or regenerated. Multi-person ambiguity blocks source-specific
prompts and production: identify one subject by position, clothing, action,
first appearance and per-cut continuity. Preserve every other subject;
do not guess which similar person reappears after a cut or occlusion.

## Capability Gate

Use **Seedream 5.5**, exact ID `dola-seedream-5-5-261028`, for an unpinned image
stage. Preserve an explicit conflicting image-model pin and ask which pin to
use before execution; never change it silently. Retain the selected exact
downstream video model and saved defaults.

Precheck **both** the image operation and the **full simultaneous video input
combination before any dependent assets**, including frame extraction or image
generation. Bind evidence to exact model, operation, transport and schema
revision, independently resolved destination, current validity and support:

- Image: two ordered images, identity Image1 then actual source-frame Image2,
  yielding one full-scene still per sample. This is reference-led synthesis,
  not a coordinate/mask edit whose first image must be the editing base.
  Do not reorder inputs to satisfy an incompatible operation.
- Video: one original video plus two images simultaneously, with original-source
  editing authority, identity and scene-appearance roles. Count **all selected
  images**, including the scene and additional target views at @Image3 onward,
  and all other explicitly scoped inputs. Verify total and modality counts,
  formats, dimensions, full source duration, conditional settings and audio
  behavior. Isolated image/video support does not prove combination support.
  Resolve native Draft and promotion separately through the Marketing
  [execution profile](../../../contracts/seedance-execution-profiles.md).

Prefer an **opaque** full-scene still at the **source ratio** and a supported
**2K-scale** size. Use only supported tool settings, including verified explicit
dimensions when ratio must be fixed; a size tier is not proof of returned
dimensions. Do not copy hardcoded raw API flags, invent alpha/size controls,
or silently crop to force a ratio. Report an unresolved required size/ratio.

Unknown support or unavailable Seedream 5.5 leaves execution unresolved:
no silent downgrade, scene omission, implicit opt-out, role substitution or
unsupported parameter assumptions. A catalog entry or past success does not
prove current access. Offer alternatives unselected for explicit resolution.
No SAM, ACR, KYC or account-access prechecks and no paid capability probes
are introduced. Direct human inputs follow the
[input contract](../../../contracts/video-to-video-inputs.md#provider-rejections);
stop on an actual rejection and report its error and request/task evidence.

## Still Prompt

Keep model and supported parameters separate. Fill only inspected or approved
facts, leaving missing facts pending:

```text
Generate exactly one still showing <target character> in the original scene.
Image1 defines approved identity, hair, body proportions, clothing and accessories.
Ignore Image1's background, pose and studio lighting.
Image2 is the actual unmodified source frame at <measured timestamp> from
<original source lineage>. It defines the original scene and framing.
Replace only <source person: screen position, clothing, action and subject ID>.
Preserve Image2's camera, placement, pose intent, contacts and occlusions.
Use uniform overall scale at the source person's apparent camera distance.
Keep contact anchors, perspective and depth ordering; do not move the target
closer or zoom to showcase them.
Target body proportions and clothing win over the source silhouette and outfit.
Adapt the pose to the target's own anatomy; joint positions and the outer
outline may differ while contact anchors and occlusions remain coherent.
Do not stretch limbs, shorten legs or copy source anatomy to fit its silhouette.
Keep gaze and expression intent, clothing layers, sleeve coverage and only
<approved target accessories>; remove <unwanted source accessories>.
The target takes existing scene lighting and contact shadows.
Keep <other subjects, props, products, brands, background, literal copy and claims>
intact. Exactly one target occupies that person's role, not the whole frame.
Do not reveal hidden anatomy, add people, invent copy or add overlays.
Return a single full-scene image, not a board, collage or isolated cutout.
```

If the brief explicitly says **keep source clothing**, replace the clothing
and accessory defaults with named source locks in both prompt blocks. Target
identity and body proportions still win. If locked contacts cannot fit target
anatomy, surface the conflict rather than deform the target, unrelated subjects
or props. Literal source text is a preservation target, not a pixel-perfect
promise; inspect it. This branch never invents marketing copy or claims.

## Downstream Authority

After actual inspection and selection, bind:

| Binding | Input | Authority |
| --- | --- | --- |
| @Video1 | Original unchanged source video with current hash | Sole editing master; motion, camera, placement, cuts and timing |
| @Image1 | Same approved individual character view | Identity, target body proportions and brief-led clothing |
| @Image2 | Selected generated scene still with its output hash | Scene appearance only for this replacement |

The source frame used as stage-one Image2 is **not** downstream @Image2.
Never promote the generated still to `first_frame`, a mask or an editing master,
a source clip or motion reference. Its frozen pose cannot freeze motion, gaze,
camera movement or the timeline. @Image1 wins identity/anatomy/clothing conflicts;
original @Video1 wins motion, camera, placement and unrelated content.
Ignore incidental still artifacts outside the replacement.
Additional selected individual target views follow at @Image3 onward, with
appearance-only roles and updated binding labels/counts; none displaces @Image2.
Never attach an unselected candidate, source frame or pending placeholder.
Keep original source video and audio unchanged under existing audio intent:
no mute, extraction, bed, mux, padding, retiming or other audio modifications.
Use the [enabled template](swap-templates.md#character-swap).

## Writing-Only Handoff

**Prompt-only returns two prompt blocks with a pending scene slot**:

1. Still prompt, exact image model (or unresolved explicit pin conflict),
   ordered Image1/Image2, measured lineage or missing-input slots, clothing
   precedence, supported parameters or unresolved settings and concise QA.
2. Downstream prompt, selected exact video model, original @Video1,
   identity @Image1 and `@Image2: PENDING selected scene still`. List any
   additional views after @Image2 and the full combination dependency.

No uploads, source-frame extraction, media generation, registration, production
state or Studio initialization. Do not invent an image path, hash, selection,
inspection pass or live access. Provisional writing labels missing evidence;
it is not an executable request. Analysis-only produces **no image prompt** or
transformation prompt unless separately requested, and never starts this stage.

## Production And Selection

The orchestrator owns authorization, registration, transport, persistence and
selection for both stages. Read `review_mode` and `approval_mode` independently.
Default uses one image and focused actual sanity; strict uses three stochastic
samples of the same scene specification and complete hash-bound prompt/output
review. Explicit requested count wins; one composited scene per sample, not a
grid. Do not add retries or alternatives without scope.

Derive a separate `element_id` from the original, valid, nonempty `shot_id`:
`element_id = shot_id.replace("_", "-") + "-swap-scene"`.
For `s01_sh010`, use `s01-sh010-swap-scene`; do not rename the shot.
Require the derived ID to match `[a-z0-9]+(?:-[a-z0-9]+)*`; do not silently
sanitize other characters or accept missing/invalid shot IDs.
Reuse this exact ID in all element paths, manifest/decision asset IDs and
lock commands. Record the original shot ID, project-relative shot-manifest
path, mode and derived element ID in immutable `lineage_v<NN>.md`.
These are lineage notes, not new runtime/schema fields.

**Check collisions before any write.** Normalization can map different shot
IDs to one element ID. If its directory already exists, compare the original
shot ID, shot-manifest path and mode in its immutable lineage before reuse,
then apply the full freshness checks below. Missing or conflicting association
is unresolved: stop and explicitly resolve a distinct unused kebab-case ID.
Record that choice in new lineage and reuse it exactly; never overwrite the
existing element, rewrite historical lineage or silently add a numeric suffix.

1. **Check and reuse.** Announce the necessary still stage within existing scope.
   Resolve both complete capability gates and current inputs, then reuse a
   matching selected scene under [reuse](#reuse-and-invalidation) when available.
2. **Prepare the still.** Keep a shot-scoped element under
   `elements/<element-id>/element.md`; candidates remain in that folder,
   with `ref_<NN>_swap-scene_t<NN>_v<NN>.png` and immutable `prompt_<stem>.md`.
   Record `source: generated`, non-board lineage and scene-appearance-only
   intent. List each candidate filename in `variants` and save its actual
   hash-bound `review_candidate_<stem>.json` before using the selection writer.
   Preserve separate approved character and source-frame manifests.
   A decoded source frame needs actual inspection and hash-bound reference
   selection against its original video lineage, not a fabricated approval.
   Freeze the image prompt, exact model, parameters and ordered hashes.
   Use `prepare_request.py --register` with `--write` **before image submission**;
   no unregistered image call. Pass its existing `--project`, `--asset`,
   `--prompt`, `--model`, `--operation`, `--transport`, `--expected-output`,
   `--capabilities`, independently resolved provider/schema flags and ordered
   `--ref <path>:<verified-role>:<manifest>` (character first, frame second).
   Supply actual review/required rules as applicable; default never invents a
   full report. The exact operation and tool fields come from evidence.
3. **Execute and persist.** Claim the registered operation through
   `operation_store.py transition` before calling the supported image tool on
   the existing usable transport. Hosted MCP uses direct calls. Download
   successful image results before URL expiry with `persist: false` on
   hosted requests. Use `ark_job_submit` only where a legacy wrapper is
   offered and `persist_output: true` only for operations supporting it.
   Save acknowledged job/task/artifact IDs immediately; save local bytes,
   SHA-256, actual dimensions/opacity and separate estimated/confirmed costs
   in the registry and element manifest. Provider success enters `review`,
   not `approved`. On `submission_unknown`, reconcile the existing operation;
   poll known tasks, retry retrieval only for failed downloads, never duplicate
   submission.
4. **QA and select.** Inspect actual candidates against both inputs: identity,
   anatomy without copied silhouette, clothing layers, source framing/placement,
   uniform scale, pose intent, contacts, occlusions, gaze/expression, counts,
   lighting, unrelated subjects/props/brands and literal copy/claims.
   Missing perception, failed QA or no selected scene leaves video pending.
   In `approve_for_me`, record a truthful hash-bound agent decision after QA;
   in `ask_for_approval`, recommend and wait for the user's actual choice.
   Use existing production-review/decision schemas and
   `studio_project.py lock-element <project> <element-id> --decision <file>`
   for Studio; retain the validated selection writer for pre-Studio canvases.
   Never manually assign approval or put unselected candidates in Studio.
5. **Rebind the video after selection.** Rebuild ordered references and the
   exact video prompt with the selected scene hash, manifest and selection
   evidence, then apply fresh video preflight/review and register its distinct
   request through [submission](submission.md). Pending slots cannot register.
   Keep original @Video1, identity @Image1, scene @Image2 and additional views.
6. **Draft and final.** Execute the full-source native Draft on exact retained
   bindings with `resolution: "480p"` and boolean `draft: true` in both modes.
   Select after actual full-speed picture/listening QA. Promote only the selected
   `draft_task_id` with unchanged creative inputs and supported output controls;
   retain prompt/reference hashes locally but send only the native promotion
   ID and supported output settings to the provider. Other models follow their
   verified execution profile, not invented Draft controls. Reinspect and select
   actual finals, preserve fractional timing/audio tails, sync Studio and pass
   existing stage gates through [delivery](delivery-and-manifest.md).

## Reuse And Invalidation

Reuse an existing **matching selected scene**, not a new generation, when its
source hash, frame hash and measured timestamp, character-view hash/selection,
subject mapping, brief/clothing policy, exact image model, operation, transport,
schema revision, prompt, parameters, roles and ordered inputs match. Verify
current scene-output hash, actual QA and selection evidence; a filename or
provider success alone is insufficient. Recheck current capability evidence,
including extra video views, before dependent use.

Changes invalidate affected downstream decisions, pending requests and supplied
reviews: source/frame/timestamp, target view, subject, brief/clothing, prompt,
model/operation/transport/schema, parameters, roles/order/counts, scene output
or selection. Record an immutable `lineage_v<NN>.md` beside the scene candidates
with the measured frame, input hashes, subject/clothing choices and still
prompt/request identity. Bind that snapshot, immutable prompts/requests and
upstream source/target files in existing decision `upstream_sha256`; include
current reference selection evidence in dependent requests. Do not include the
scene's own mutable `element.md` in its selection decision's upstream hashes:
the validated writer updates that manifest when selecting. Reconcile current
brief/input choices against the snapshot before reuse; changes require a new
version and dependent decisions, not rewriting old evidence.
Retain history, original assets, task IDs, hashes, decisions and previous takes.
Changed creative bindings require a new selected Draft, never promotion of an
old one. Batch rows share a selected scene only for identical scene inputs and
direction; appoint one owner for shared generation and serialized registry,
cache, selection and Studio mutations. Existing schemas/lock semantics remain.
