# Visual Reference Preparation

Scoped adapter for [restyle](restyle.md) and [motion transfer](motion-recast.md).
The orchestrator owns this still-to-video dependency, not a new standalone
image workflow. Preservation and target fidelity require actual inspection.

## Policy

Restyle and motion transfer use **default-on** visual preparation. An absent
choice means `scene_image: on`; record effective `scene_image: on|off` in the
handoff and existing shot notes, never provider parameters or saved preferences.
Explicit off, words-only or no-image-generation wins over defaults and brief
preferences: use the direct video recipe, with no still prompt or pending still
slot. Missing user image is **not an opt-out**. Invalid, null, empty or
ambiguous choices remain pending; clarify rather than guessing.

Character swaps retain [scene-image.md](scene-image.md), including their
identity-first recipe and fixed downstream scene slot. Other swap classes
and VFX remain unchanged. Do not apply this frame-first adapter to them.
Default-on is not authorization; missing capability evidence never selects off.

## Inputs And Authority

| Image-stage binding | Input | Authority |
| --- | --- | --- |
| Image1 | Actual unmodified source frame from the original video | Source composition, camera distance, pose intent, placement, contacts and occlusions, not replacement identity |
| Optional Image2+ | Supplied, selected refs with declared style, identity or scene roles | Only the named appearance attributes; exclude unrelated subjects, backgrounds, poses and copy |

Select a representative **full-frame** decoded image, not necessarily the first.
Record measured timestamp, `source_sha256`, `frame_sha256`, `frame_index`, PTS,
`time_base`, dimensions, source-relative lineage and extraction/decoding method.
Preserve the original and lossless full-frame frame; no crop, repaint, retouch,
replacement or undocumented orientation. A supplied unrelated still is not
source lineage. Requested seek time alone is not decoded timestamp evidence.
Missing source or measurements remains pending. Board-origin inputs are
forbidden, including panels, grids, crops, redraws and regenerated derivatives.

**Restyle:** keep the same people, place and layout, subject counts, identity
cues, wardrobe, props, contacts and motivated light. Style refs supply only the
medium, palette, line, texture and rendering quality, never their people,
scenery, geometry or brand. Optional identity anchors only reinforce the same
source subjects; a new identity or place routes to swap/recast.

**Motion transfer:** explicit subject mappings and per-cut dispositions define
each source subject/object as replaced, removed or kept. Resolve ambiguous
crossings, cuts, occlusions and contact partners before source-specific prompts.
Target anatomy and wardrobe win over donor silhouette and outfit. Use uniform
overall scale at the original camera distance; adapt joints/outline to target
proportions while keeping contacts and occlusions coherent. Never stretch
limbs to fit donor anatomy or reveal hidden anatomy. An explicitly locked source
outfit replaces the wardrobe default only for that mapped subject.
Target refs/brief define replaced cast, products, scene and style; source
appearance survives only in explicitly kept content. An incompatible removal,
grip, partner lift or wardrobe lock needs resolution, not invented choreography.

With no supplied images, the **approved brief defines the target** and style.
Frame-only synthesis is valid; never invent ambiguous targets, canon or brand
facts. Ask for missing identity, anatomy, wardrobe, scene or factual decisions
when material; do not require an upload or new character sheet automatically.
Text-defined targets must be sufficiently explicit and selected under the
existing approval policy. Prompt-only may leave these facts visibly pending.

## Capability Gate

Use Seedream 5.5 `dola-seedream-5-5-261028` for the unpinned still. Preserve
explicit image and video pins and saved defaults. Surface an image-default
conflict and ask which pin to use before execution; never rewrite a pin.

Precheck **both complete combinations before dependent assets**, including
frame extraction, reference creation/upload and still generation:

- Image: actual frame Image1 plus every optional supplied Image2+, with each
  declared role and the approved brief. Verify **frame-only image synthesis**
  when N=0, not just multi-image support. This is full-scene reference synthesis,
  not an assumed mask/coordinate edit.
- Video: original video plus **N+1 images** simultaneously: all N supplied
  images and one selected generated image. Verify each appearance role,
  conditional combination, counts, formats, dimensions, full fractional source
  duration, audio behavior and requested parameters together.

Bind current support and independently resolved destination to exact
model, operation, transport and schema revision, plus validity and account
availability. Isolated modality support, a catalog entry or previous output
does not prove the full combination. Native Draft/promotion and ordinary
preview controls follow the [execution profile](../../../contracts/seedance-execution-profiles.md).
Prefer an opaque source-ratio full-scene still at supported 2K-scale dimensions;
verify actual output dimensions rather than crop or invent flags.

Unknown, unsupported or unavailable support keeps both stages pending.
No silent downgrade, omission, automatic off, role substitution, paid probe or
transport switch. No SAM or ACR prechecks are added. Supplied human inputs use
supported direct roles; stop and report actual provider rejection evidence
under the [input contract](../../../contracts/video-to-video-inputs.md#provider-rejections).

## Prompt Blocks

Keep models and supported parameters separate from text. Instantiate only
observed source facts and approved targets; optional role lines are omitted
when no supplied images exist. Image-stage Image2+ labels are **not** the
downstream labels. Never copy donor appearance into an unspecified target.

### Restyle still

```text
Generate exactly one full-scene still in <approved medium>.
Image1 is the actual source frame at <measured timestamp and source lineage>.
Keep its same people, identity cues, wardrobe, place, props and layout.
Keep camera distance, framing, placement, pose intent, contacts and occlusions.
<Image2+ role lines: each supplied style ref defines only medium, palette,
line and texture; identity anchors reinforce the named source subject;
scene refs render only the same source place without changing geometry.>
Redraw every subject, prop, surface and background in <approved medium>.
Use none of the style references' people, scenes, layout, text or brands.
Keep <approved source text disposition and exact product/claim locks>.
Add no people, props, new copy, overlays or invented brand facts.
Return one opaque full-frame scene, not a board, collage or isolated subject.
```

### Motion transfer still

```text
Generate exactly one full-scene still of <approved target cast and world>.
Image1 is the actual source frame at <measured timestamp and source lineage>.
It defines source camera distance, composition, pose intent and contact anchors.
<Image2+ role lines assign each supplied ref's identity, wardrobe, scene or
style attributes to its explicitly mapped subject/object/place.>
<One mapping per source subject/object with observable descriptor and
approved target, removal or kept-content disposition; per-cut continuity.>
Target anatomy and wardrobe win over donor silhouette and outfit.
Adapt pose to each target's own proportions; joints and outline may differ.
Use uniform overall scale at the source camera distance, preserving screen
placement, depth order, contact anchors and coherent occlusions.
Do not stretch limbs, copy donor anatomy or reveal hidden anatomy.
Use no donor identity, accessories or scenery for replaced content.
<Explicit approved source-clothing exception, only when selected.>
Keep exactly <approved count and per-cut presence>; no duplicated characters.
Keep <approved products, literal copy disposition, claims and kept elements>.
Use the approved brief for targets not defined by supplied refs.
Return one opaque full-scene still with no boards, grids or overlay copy.
```

### Video role block

Add to the selected [restyle grammar](restyle-grammar.md) or
[recast grammar](recast-grammar.md), preserving the mode's may-change scope:

```text
[Source Video Role / Motion Authority]
@Video1 is the original video. It owns motion, camera, cuts and timing.
The still supplies appearance only; its frozen pose must not freeze motion,
gaze, camera movement or the timeline.

[Supplied Reference Roles]
<@Image1..N: restyle style-only/same-identity/same-place roles, or explicit
motion-transfer target mappings; exclude unowned backgrounds and subjects.>

[Generated Visual Reference Role]
@Image <N+1> is the selected generated full-scene appearance hypothesis.
Use it only for <requested medium or explicitly mapped target cast/world>.
It is not a first frame, source master, mask or motion reference.
Original @Video1 wins motion, camera, placement, contacts, cuts and timing.
Selected supplied targets/approved brief win identity, anatomy and wardrobe.
Ignore incidental still artifacts and preserve the mode's unrelated locks.
```

No supplied refs: @Image1 is the selected generated still; omit supplied-role
lines. For restyle, the video retains the same people/place/layout. For recast,
exclude donor appearance only where replaced, and repeat explicit mappings,
target-anatomy precedence and coherent contacts in the video prompt.

## Downstream Binding

Retain supplied refs as **Image1..N**, in the same declared order and roles.
Append the **selected generated image as ImageN+1** (**Image1 if none**).
The raw source frame is **not added downstream**. Never bind an unselected
candidate, pending slot or extracted frame in place of the generated still.
Record current selected output hash, manifest and structured selection evidence.

The original video owns motion, camera and timing, plus source content for
restyle and explicitly kept recast elements. Supplied refs and approved brief
own only selected appearance; the still is appearance-only.
Never use it as `first_frame`, master, mask or motion authority. Its single
pose cannot override moving-camera parallax, gaze, contacts or event timing.
No donor identity or scenery carryover when replaced; do not transfer source
wardrobe into a target, or style-image subjects into a restyle.

## Scope And Lifecycle

Authorized production announces necessary prep and executes within **existing
authorization** covering the still and dependent video; add no new financial
or per-stage consent. Respect explicit no-image limits through the off branch.
Review/selection policy remains independent of generation permission.
Prompt-only returns **two prompts with pending** selected-still slot when on:
still Image1 actual frame, optional Image2+ supplied roles; video original
Video1, supplied Image1..N and pending ImageN+1. No uploads, extraction,
generation, registration or production state. Analysis produces **no image
prompt**, no transformation prompt or prep side effects.

Adapt [the existing lifecycle](scene-image.md#production-and-selection) only
for registration, persistence, QA, selection and reuse mechanics. Its
character recipe/order does not apply here:

Derive a separate `element_id` from the original, valid, nonempty `shot_id`:
`element_id = shot_id.replace("_", "-") + "-visual-reference"`.
For `s01_sh010`, use `s01-sh010-visual-reference`; do not rename the shot.
Require `[a-z0-9]+(?:-[a-z0-9]+)*`; do not silently sanitize other characters
or accept missing/invalid shot IDs. Reuse this exact ID in all element paths,
manifest/decision asset IDs and lock commands. Record the original shot ID,
project-relative shot-manifest path, mode and derived element ID in immutable
lineage notes, not new runtime/schema fields.

**Check collisions before any write**, including normalized shot IDs and
restyle versus motion-recast sharing the suffix. Compare an existing
directory's original shot ID, shot-manifest path and mode in immutable lineage,
then the full reuse key. Missing or conflicting association is unresolved:
stop and explicitly resolve a distinct unused kebab-case ID, record it in new
lineage and use it exactly. Never overwrite the existing element, rewrite
historical lineage or silently add a numeric suffix.

1. Reconcile current source, brief and refs; precheck both complete combinations.
   Reuse a matching selected visual reference only after freshness checks.
2. Use `elements/<element-id>/element.md` with
   `ref_<NN>_visual-reference_t<NN>_v<NN>.png`, immutable prompt and
   `lineage_v<NN>.md`. Store mode, frame lineage, approved brief, mappings,
   supplied selections/roles and request/profile identity in the snapshot.
   Keep source-frame and supplied-ref manifests separate and selected.
   Register each still with `prepare_request.py --register` and `--write`
   before submission; ordered `--ref` arguments are frame first, supplied
   refs second, each with its verified transport role and selected manifest.
3. Claim through the registry, submit only on the resolved usable transport,
   save acknowledged task/artifact IDs immediately, and persist local bytes,
   hashes, dimensions/opacity and separate estimated/confirmed costs.
   `submission_unknown`: reconcile the existing operation; known tasks resume and failed
   downloads retry retrieval, never duplicate generation.
4. Default uses one still and focused sanity; strict three same-spec samples
   and complete review, unless a requested count wins. Save candidate variants
   and hash-bound `review_candidate_<stem>.json` before selection. Inspect
   mode-specific authority, whole-frame medium, mappings, target anatomy,
   wardrobe, contacts, counts, placement, kept content and copy/claim locks.
   Missing perception, failed or unavailable output and unselected candidates
   keep the video pending. Provider success sets `review`, not approval.
5. Use existing production-review/decision schemas and validated Studio
   `studio_project.py lock-element <project> <element-id> --decision <file>`
   or pre-Studio selection writer.
   `approve_for_me` records actual inspected agent evidence;
   `ask_for_approval` waits for the user's selected candidate. Bind immutable
   lineage, source/frame/ref files, exact prompts/requests and upstream decisions
   through immutable `upstream_sha256` bindings. Exclude the still's mutable `element.md` from its
   own selecting decision to avoid self-invalidation when the writer updates it.
6. Rebuild video prompt and ordered hashes **after selection**; freshly review
   and separately register the video. Native full-source Draft precedes
   unchanged-input promotion on retained bindings; changed creative inputs need
   another selected Draft. Other models retain their verified execution profile.
   Inspect actual final playback/listening, fractional timeline, cuts and tails;
   synchronize Studio and pass existing stage gates.

Marketing claims, copy, campaign pins, disclosure decisions and native human
signoff, access and preferences remain independent. This adapter grants none
of those approvals and changes no rules for them. Preserve native audio under
the existing brief; no automatic audio mux, mute, extraction, bed, padding,
retiming or normalization. Separate sound edits still need explicit scope.

## Reuse And Invalidation

The reuse key covers **mode + source/frame + brief + refs + roles + prompt +
params + model/operation/transport/schema + output hash/selection**. Include
measured timestamp/index/PTS, mappings, clothing policy, ordered ref hashes,
their selections, full downstream counts and current capability evidence.
A filename, unchanged mutable manifest or provider success is insufficient.

Changes invalidate dependent reviews, requests and Draft promotion eligibility.
Reconcile current brief/source/ref choices against immutable lineage snapshots
before reuse; a snapshot is evidence, not authority to ignore a newer choice.
Bind changed choices in a new version and obtain fresh QA/selection/request
evidence. Never hash the still's selecting manifest as its own upstream input.
Retain original assets, history, historical eval payloads, tasks, requests,
hashes and decisions. Batch reuse requires identical mode and complete key;
one owner serializes shared registry, selection and Studio mutations.
