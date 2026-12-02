---
name: seed-genjutsu
description: >-
  Orchestrator for transforming existing footage with Seedance: replace one
  character, outfit, product, prop or location; rebuild cast and world around
  source motion; restyle the same content; or add VFX, weather, relighting and
  scoped dialogue edits. Also use for source-subject analysis and batch
  variants. Supports analysis-only, prompt-only and explicitly authorized
  production through review, registration, recovery and local persistence.
  Character swaps, restyles and motion transfers include default-on Seedream
  5.5 visual preparation.
  Not for character-sheet creation, portrait management, template adaptation
  or general new-shot prompts.
---

# Seed Genjutsu

Transform a selected source clip under an explicit **may-change / must-preserve**
contract. This declared orchestrator owns mode selection and, only when
authorized, execution. Mode guides below are internal references, not separate
skills. Load only the guide and focused references needed for the current task.

## Scope First

Read the workspace [preferences](../../contracts/workspace-preferences.md) and
[generation access](../../contracts/generation-access.md) before selecting an
execution scope. Connection is not generation authorization.

| Scope | Deliverable | Side-effect boundary |
| --- | --- | --- |
| Analysis-only | Observable source facts, subject map, ambiguities and questions | No upload, no generation, no production state, no task registration and no Studio initialization. Inspect locally; save analysis artifacts only when requested. |
| Prompt-only | Paste-ready prompt, ordered reference roles, separate parameters and unresolved inputs | No upload, no generation, no production state, no task registration and no Studio initialization. Keep drafts in chat unless saving is requested. |
| Authorized production | Reviewed, registered operation, saved output, manifest and actual QA | Requires explicit generation scope, usable transport and current exact capability evidence; follow [execution](references/execution.md). |

Analysis-only never writes a transformation prompt unless the user also requests
one. Local inspection is preferred; a separately requested provider-understanding
pass needs explicit upload/analysis scope and usable tools. It does not authorize
generation. If local perception or measurements are unavailable, report them as
unresolved, never invent a ready map, observed timing or a QA pass.

Without usable MCP, return the prompt handoff. Do not automatically switch to
Ark CLI, HTTP, another model or another provider. Explicitly selected alternative
transports retain the same gates. Recover existing operations in any scope.

## Select The Mode

| Intent | Load | Source authority |
| --- | --- | --- |
| Identify cuts, subjects, objects, contacts, speakers or ambiguity | [Source analysis](references/source-analysis.md) | Observable descriptors and source hash; no real-person identification |
| Replace one named character, outfit, product, prop, object or location | [Object swap](references/object-swap.md) | Preserve everything outside that element, including performance and camera |
| Replace multiple subjects or rebuild cast and world | [Motion recast](references/motion-recast.md) | Motion, poses, screen positions, camera, cuts and timing, not source appearance |
| Same cast and place rendered in a new medium | [Restyle](references/restyle.md) | Content, identity cues, layout and motion; whole-frame rendering changes |
| Add effects, weather, relight, integrate elements or explicitly edit dialogue | [VFX edit](references/vfx-edit.md) | Only the declared region, time range or audio category may change |
| Submit, recover, deliver or run authorized variants | [Execution](references/execution.md) | Selected mode plus production policy; never a second call to this skill |

Character-class object swaps have **default-on** Seedream 5.5
[scene-image preparation](references/scene-image.md) with identity-first order.
Restyle and motion transfer use default-on frame-first
[visual preparation](references/visual-reference.md): actual full source frame,
optional supplied refs, then selected still appended after supplied video refs.
Absent choice is `scene_image: on`; explicit off, words-only or
no-image-generation wins. Missing user images are not an opt-out.
Prompt-only returns still/video prompts with a pending scene slot; analysis
writes no image prompt. This orchestrator announces and executes necessary
image preparation when existing authorized production scope covers it.
Honor no-image limits and explicit image pins; precheck both the image operation
and original-video plus all-images combination before dependent assets.
Outfit, product, prop/location swaps and VFX remain unchanged.

A single-person replacement is a swap, not a whole-cast recast. A location-only
swap keeps the subjects' lighting; rebuilding the environment while relighting
them is VFX. A new cast in a new medium is a recast, not a same-cast restyle.
Two unrelated element changes need sequential inspected swaps or an explicitly
chosen recast; do not silently expand one swap. Progressive transformations
inside a new shot belong to `seedance-prompt` with requested pacing guidance.

Keep `seedream-character-sheet`, `seedance-virtual-portrait`, `template-factory`
and `seedance-prompt` separate: they own sheet creation, managed portrait assets,
template adaptations and general new-shot/edit/extension wording respectively.
Use them only when that distinct capability is actually needed.

## Prepare A Focused Package

1. Confirm the selected source, requested change, protected content and audio
   intent. Follow [video-to-video inputs](../../contracts/video-to-video-inputs.md).
   Ask only for missing decisions that materially affect the brief.
2. Inspect available local footage: source SHA-256, duration, frame count, fps,
   decoded timestamps, ratio, streams, cuts, contacts and speech. Reuse a
   hash-matching ready map; otherwise load source analysis only when needed.
   Unresolved mappings block source-specific prompts; a provisional template
   may label missing facts, but never claim execution readiness.
3. Request references only when needed to define the selected change. One
   product packshot can suffice for a swap; recasts need unambiguous subject
   dispositions. Explicit words-only restyles and text-defined VFX are valid. Do not
   demand a style image, environment plate, new sheet or portrait registration
   merely because a reference is absent.
   An enabled character scene stage needs one approved individual target view
   and an actual source frame with timestamp/hash lineage. Never use boards
   or board-origin images; missing inputs stay pending, not invented.
   Enabled restyle/recast uses the actual full frame as Image1 and optional
   supplied Image2+ with declared roles; no supplied images means frame-only
   synthesis from the approved target brief, not invented canon/brand facts.
4. Use supplied real-person images and footage directly in supported roles.
   The provider manages face eligibility, account access and moderation; do not
   invent consent, KYC or ACR prerequisites. Honor brief use limits. Only an
   explicitly selected managed library asset needs its active/project/role
   checks. Stop on rejection and report the actual error under the input
   contract, without disguising inputs or routing around it.
5. State ordered `@Video N` / `@Image N` bindings, source and target authority,
   counts, per-subject dispositions where applicable, the prompt, separate
   model parameters, audio scope, QA targets and unresolved decisions. Preserve
   campaign pins, exact copy, claims, product identity and required human
   disclosure/localization decisions. Add overlay copy in post, not generation.

## Preservation And Execution Gates

**Preservation is a target, not a guarantee.** No pixel-perfect preservation,
exact returned frame count, timing or source-audio fidelity is guaranteed by
wording, a reference image or an edit token. Measure and inspect actual outputs.
Keep the full fractional source timeline, cut boundaries, final words and audio
tails. Never impose 8n+1, whole-second rounding, padding, trimming, retiming or
`-shortest`. A required adaptation needs current operation evidence and explicit
approval for its precise span and consequences; preserve the original and
record a separate hashed derivative. `approve_for_me` does not grant this scope.
Optional probes need separate window and generation authorization; they never
replace full-source preview, QA or selection.

For authorized production, read [execution](references/execution.md),
[production policy](../../contracts/production-policy.md) and the
[execution profile](../../contracts/seedance-execution-profiles.md):

- Resolve the selected exact model, operation, transport and schema revision,
  with current input types, roles, counts, formats, duration, audio, resolution,
  preview and promotion support. Keep model pins; examples and past successes
  do not prove current support or account access.
- Read independent `review_mode` and `approval_mode`. Default review uses
  applicable focused evidence; strict uses complete hash-bound prompt review,
  inline unless sub-agent review was explicitly requested. Both retain required
  rules, source/reference locks and actual output inspection.
- Freeze prompt and current ordered reference hashes. Use
  `prepare_request.py --register` before submission, following its documented
  arguments. Invalid, stale, failing or incomplete required evidence blocks.
- Exact legacy native bindings retain explicit `resolution: "480p"` and boolean
  `draft: true` in both review modes. Select the full-source native Draft before
  supported promotion. Other models follow their verified operation profile,
  including selected ordinary-preview prerequisites and separately registered
  finals. Missing support stays unresolved.
- Persist acknowledged job/task IDs immediately. A known task resumes;
  `submission_unknown` requires reconciliation, not duplicate submission.
  A failed download retries retrieval of the same artifact, not generation.
- Save outputs locally with hashes, actual streams, provenance and separate
  estimated/confirmed costs. Provider success sets `review`, not `approved`.
  `approve_for_me` records an inspected agent decision; `ask_for_approval`
  waits for the user's choice. Sync Studio or the existing pre-Studio canvas
  and pass applicable stage-exit checks before claiming completion.
- Preserve native audio unchanged when it satisfies the brief. Silence,
  exact-master attachment, mixing, dubbing and lip-sync repair need explicit
  scope and verified support. Recheck actual picture and audio after promotion.
  Retain original masters, prior variants, selections, task history and hashes.

## Report

Return the selected mode, scope, package or saved-artifact paths, evidence
actually inspected, unresolved inputs and next decision. In writing-only work,
state that no media operation ran. In production, report task/operation IDs and
actual QA status. Do not convert an offline check or provider success into a
claim of visual quality, sound fidelity or user approval.
