# Execution

Read the [entrypoint](../SKILL.md) scope and
[generation access](../../../contracts/generation-access.md) first.
This guide applies only to explicitly authorized production or recovery.
Analysis-only and prompt-only require no upload, generation, production state,
task registration or Studio initialization.

Produce a saved, manifested source transformation with the selected mode's
prompt package and `ark-mcp` submission, polling and download tools under
`projects/<project>/`. Default Seedance 2.5; preserve exact model pins and verify
every operation. The single entrypoint owns orchestration.

Resume the project's HyperFrames Studio project before the run. Keep the source
clip, exact prompt, references, before/after outputs, comparison render, QA,
task provenance and selection state together in the shot manifest. Run
`studio_project.py sync` after each material change and pass the Studio
stage-exit checks in the [production policy](../../../contracts/production-policy.md)
before reporting the shot stage complete. Pre-Studio canvas projects with `showcase.json`
keep the `showcase-html` canvas and its `--check --stage shot-generation`.

> **Version note**: This pipeline runs on **both** Seedance generations.
> **Default to Seedance 2.5** (`dreamina-seedance-2-5-260628`,
> `omni_reference_task_type=edit`) for full-duration edits — 2.5 preserves ~the
> source length, while **2.0's `edit_video` caps output at ~5s** in practice.
> Preserve a selected exact model and verify requested capabilities through
> `.agents/contracts/routing.md`; these observations do not select Fast/Mini
> or a 4K alternative. For general T2V/R2V prompts, use `seedance-prompt`.

Use this skill when the user wants to:
- **run a complete VFX shot** from source clip to saved output
- **submit a VFX edit** to Seedance and get the result back as a local file
- **produce a manifested, reproducible VFX asset** with `shot.md` + prompt file
- **swap one element, recast a whole clip or restyle it** (Object Swap, Motion
  Transfer or Restyle) through the same reviewed submission and delivery gates
- **produce batch variants** of one approved take for markets, talent or products

Do **not** use this skill when the user only wants to:
- write a VFX prompt without submitting (see [vfx-edit guide](vfx-edit.md))
- generate text-to-video or image-to-video (see `seedance-prompt` for any selected exact model)
- generate standalone images or audio (use Seedream / Seed Audio skills).
  Necessary scoped scene/visual preparation is the internal exception below,
  not permission for unrelated image generation.


## Input and output contract

Input: source footage, approved change contract, output path, selected model/mode, and generation authorization.

Output: a prepared operation, durable output, manifest, and technical/semantic review.

## Procedure and reference loading

Resolve inputs and preflight below first. Read submission before any provider call, delivery-and-manifest after acceptance, and shot-chaining only for a requested multi-shot continuation. Read recast-and-variants first for an Object Swap, a Motion Transfer recast, a Restyle, or batch variants.

Read only the mode-specific resources needed for the request. Reference paths
mentioned in prose are relative to this skill directory unless a link says otherwise.

- [Submission](submission.md): Steps 3-4, MCP submission and polling.
- [Delivery And Manifest](delivery-and-manifest.md): Steps 5-8, local persistence, manifest, prepared prompt verification and reporting.
- [Shot Chaining](shot-chaining.md): requested multi-shot continuation.
- [Recast And Variants](recast-and-variants.md): routes, source/audio authority, subject maps, batch rows, concurrency, cost preview and QA; read before swap/recast/variant prompt writing.
- [Character Scene Image](scene-image.md): default-on character swaps, fixed input order, both prechecks and scoped still lifecycle before video rebinding.
- [Visual Reference](visual-reference.md): default-on restyle/motion transfer, actual full-frame Image1 then optional supplied Image2+; selected still follows supplied video refs. Explicit off/words-only skips prep.

## Orchestration boundary

The entrypoint sequences prompt writing, review, registration, submission, persistence and QA under production policy;
every paid step needs generation authorization. Internal mode guides do not invoke this skill recursively.
Missing inputs stop the run; technical success sets `review`, never approval.

Read `review_mode` and `approval_mode` independently. Default uses minimal preflight and applicable required evidence.
Strict uses complete hash-bound prompt review inline unless sub-agent review was explicitly requested.
Freeze the exact prompt, source and ordered current reference hashes; register through
`prepare_request.py --register` with documented arguments before submission. Any supplied failing, stale or incomplete review blocks either mode.
Native Draft-first applies to exact legacy bindings; other models follow their verified operation profile.
Creative selection never authorizes source timing adaptation, extra probes or a broader audio edit.

### Scoped still preparation before video

Before video, execute [scene image](scene-image.md#production-and-selection) for
enabled character swaps or [visual reference](visual-reference.md#scope-and-lifecycle)
for restyle/motion transfer; keep mode-specific orders separate. Default-on uses
existing production scope, without new per-stage/financial approval. Explicit
off, words-only/no-image-generation wins; resolve image-pin conflicts.
Precheck Seedream's complete operation (including visual frame-only synthesis)
and original video plus **all** images before assets. Use supported source-ratio,
opaque 2K-scale settings, not hardcoded raw API flags.

Register the still in the same project registry before submission; save every
output locally with provenance. Independent review/approval modes, actual QA
and hash-bound selection precede use. Reuse matching selected scenes;
failed/unselected candidates keep video pending. After selection, rebuild video
prompt, ordered hashes and selections; separately register before full-source
native Draft. Promotion keeps creative inputs unchanged; changed bindings need
another Draft. Preserve target anatomy differences, contact anchors, unrelated content,
literal copy/claims and original audio under the focused guide.
Analysis-only adds no uploads, extraction, image prompts or production state.
Prompt-only returns two blocks/pending scene when on. Other swap classes/VFX
retain their direct recipes.

## Prerequisites

- `BYTEPLUS_MODELARK_API_KEY` (compatibility alias `ARK_API_KEY`) set in environment or `.env`
- `ark-mcp` MCP server running and healthy
- Source video clip accessible as a local file path or URL
- Project directory exists under `projects/<project-name>/`

## Pipeline overview

```mermaid
flowchart TD
    IN[Inputs: source clip, change description, project context] --> SCENE
    SCENE{"Enabled character swap, restyle or motion transfer?"} -->|Off or other class/VFX| PROMPT
    SCENE -->|Yes| BOTH[Precheck image and full video combination]
    BOTH --> SUPPORTED{"Both operations supported?"}
    SUPPORTED -->|Unsupported or unknown| BLOCKED["Stop before dependent assets; resolve without downgrade or omission"]
    SUPPORTED -->|Yes| STILL[Reuse selected scene or register and generate within scope]
    STILL --> ACCEPTANCE{"Submission accepted?"}
    ACCEPTANCE -->|Unknown| RECOVER["Reconcile existing operation; never duplicate"]
    ACCEPTANCE -->|Known task or reused still| AVAILABLE
    AVAILABLE{"Matching selected scene or persisted candidate available?"}
    AVAILABLE -->|Failed or unavailable| SCENEPENDING["Keep video pending; preserve candidates and task history"]
    AVAILABLE -->|Yes| SELECT["Inspect actual scene; validate or record selection"]
    SELECT --> SELECTED{"QA passing and current hash-bound scene selected?"}
    SELECTED -->|Failed or unselected| SCENEPENDING
    SELECTED -->|Yes| REBIND[Rebind video prompt and ordered selected references]
    REBIND --> FRESH{"Current mode, source/frame, brief, refs, roles and selected output?"}
    FRESH -->|Changed| INVALID["Invalidate dependent reviews/requests/promotion; new lineage and selected Draft"]
    INVALID --> BOTH
    FRESH -->|Yes| PROMPT
    PROMPT[1. Write prompt from the selected mode guide] --> VALIDATE
    VALIDATE[2. Validate inputs and references] --> PREPARE
    PREPARE[Persist exact prompt and reviewed request] --> SUBMIT
    SUBMIT[3. Submit via resolved model and operation tool] --> POLL
    POLL[4. Poll via gen_task_get until terminal] --> CHECK
    SUBMIT -->|Unknown acceptance| RECOVER
    CHECK{status?} -->|succeeded| SAVE
    CHECK -->|failed/cancelled/expired| ERROR[Report error + retry guidance]
    SAVE[5. Download asset to scene shot directory] --> MANIFEST
    SAVE -->|Download failed| RETRIEVE["Retry same artifact retrieval, not generation"]
    RETRIEVE --> SAVE
    MANIFEST[6. Write shot.md manifest] --> PROMPTFILE
    PROMPTFILE[7. Verify prepared prompt hash] --> REPORT
    REPORT[8. Report cost, latency, paths, last-frame] --> QA["Actual full-source QA and mode-authorized selection"]
    QA -->|Failed, missing perception or unselected| PENDING["Keep final pending"]
    QA -->|Selected with unchanged inputs| FINAL["Supported Draft promotion or separately registered ordinary final"]
    FINAL --> FINALQA["Reinspect actual final; sync and pass existing stage gates"]
```

Route selection precedes Step 1: [VFX](vfx-edit.md) and [Object Swap](object-swap.md)
submit as edits; [Motion Transfer](motion-recast.md) uses motion reference or its
full-frame edit alternative; [Restyle](restyle.md) uses edit or reference.
Object Swap, Motion Transfer and Restyle preserve source audio scope with verified
support. Native audio suffices unchanged; no mute, extraction or mux is required.
Object Swap/Motion Transfer first run [source-analysis guide](source-analysis.md) once
per source. Batch rows repeat Steps 1-8 with full-source profile-supported preview,
optional explicitly authorized probes that never replace source timing/audio
tails, source side-by-side and a Studio frame per row. This orchestrator owns
sequencing; see [Recast And Variants](recast-and-variants.md).

## Before/after demo recipe (turnkey)

Only when creation of both clips is explicitly requested, use this before/after
demo pattern. A missing source never authorizes creating one:

1. BEFORE — Seedance 2.5 T2V draft, `resolution: "480p"`, `draft: true`, `16:9`, natural duration (4–30s), no
   references, written with a shot plan (one action and its intent per shot, a
   lens intent, a stated camera move and a named light source). Save + manifest.
2. `media_upload` the BEFORE clip; record its `object_key` in the project
   `ref_cache.json` with content SHA-256 and storage scope. Re-presign unchanged
   objects on demand; re-upload only for changed content or a missing object.
3. AFTER — `seedance_create_task`, verify the live edit-mode token, `resolution: "480p"`, `draft: true`,
   `@Video 1` = the BEFORE URL; `duration` and `ratio` auto-lock. Write the
   prompt with [vfx-edit guide](vfx-edit.md) (2.5 editing section). Review and select the
   draft comparison before final generation. Promote the selected BEFORE,
   inspect and select it, then bind that final source to a new native AFTER
   Draft before promoting it. Recheck the AFTER output against
   its current source; a regenerated BEFORE invalidates the draft source binding.
4. Transcode the AFTER (usually HEVC) to H.264 for review/Lark — see the
   "Delivery transcode" recipe in Step 5. Keep the HEVC master.
5. Comparison — if the halves differ mainly in audio (language swap / dialogue
   rewrite), use the staggered one-at-a-time split from
   `ffmpeg-side-by-side-comparison`; otherwise a simultaneous `hstack`.
   The comparison and the H.264 transcode are review material; a deliverable
   composite is placed in Studio and rendered with `studio_project.py render`.
6. Studio and manifests — complete Steps 6–7, add the source, prompt, outputs,
   comparison and QA to the manifests, run `studio_project.py sync`, open the
   project in Studio, and pass the stage-exit checks (pre-Studio canvas projects: the
   canvas `shot-generation` freshness check). Then set `review`; a passing temporal
   review and mode-authorized, hash-bound decision may set `approved`.

## Inputs

| Input | Required | Description |
|---|---|---|
| `source_video` | Yes | Local path or URL to the source clip to edit |
| `change_description` | Yes | Plain-language description of the VFX change |
| `project` | Yes | Project name (kebab-case, must exist under `projects/`) |
| `scene` | Yes | Scene ID (e.g. `scene-01`) |
| `shot` | Yes | Shot ID (e.g. `s01_sh010`) |
| `element_refs` | No | List of element reference paths (characters, locations, props) |
| `resolution` | No | Every new retained native 2.5 generation requires explicit `resolution: "480p"` and boolean `draft: true` in both modes. Resolve schema or transport conflicts without dropping the flag; promote only selected native Drafts. No skip-draft exception; verify the selected path for 4K |
| `duration` | No | For 2.5 edit, validate source length and omit auto-locked duration; legacy limits require live operation evidence |
| `ratio` | No | Inherit the source in edit modes where ratio auto-locks; use supported explicit values only |
| `return_last_frame` | No | Default `true` (enables shot chaining) |
| `safety_identifier` | No | Default `<project>-<scene>-<shot>` |

## Step 1 — Write the VFX prompt

Compose the prompt with the selected mode guide after resolving the model and
operation. Character swaps use [swap templates](swap-templates.md#character-swap)
and [scene image](scene-image.md), not the generic one-reference VFX block.
The default 2.5 edit uses its structured edit-goal grammar. The
legacy 2.0 branch uses the following natural-language heading structure:

```text
Asset preparation:
@Video 1: source clip — [subject, action, camera motion, duration]
@Image 1: [element reference] — [role]

Subject definitions:
Define the [features] in @Video 1 as [Label]

Prompt:
Task type: Video Editing
Strictly edit @Video 1, and modify [what changes] at [timestamp]. Preserve [locks].

[New world — full description of the replacement or added environment/element]

Lighting: [embedded lighting]
Space: [foreground, midground, background depth]
Timing: [if applicable]
Audio: [diegetic only]

Quality and constraints:
Quality: photoreal, [look/grade], [observable detail criteria]
Constraints: [NON-IP, face protection, no-warp, camera-motion lock]
```

Apply the user's `change_description` with the selected internal mode guide.
Keep its may-change / must-preserve contract in the structured prompt text.

## Step 2 — Validate inputs

Before submitting, verify:

1. **Source video exists** — confirm the local file path resolves or the URL
   is reachable. If local, note the file size (large base64 uploads compete for
   bandwidth; the MCP server handles encoding).
2. **Selected references exist** — confirm each selected file and current hash.
   Supplied human images/videos use supported direct roles; no mandatory sheet
   creation or portrait registration. Reusable library assets retain their
   active/project/role checks. Never bind a
   storyboard, board panel or sketch grid: its panel numbers and drawn look
   leak into the video and output-copyright rejections rise.
   Enabled character swaps require a selected generated scene at @Image2, not
   the stage-one source frame or a pending slot. Additional views start at
   @Image3; count all inputs and recheck both operation profiles. Enabled
   restyle/motion transfer follows [visual binding](visual-reference.md#downstream-binding):
   supplied refs Image1..N, generated still ImageN+1 (Image1 if none), never
   the raw frame; complete capability and selection evidence precedes video.
3. **Source role** — use the selected clip in the supported video role.
4. **Prompt is complete** — use the selected model/operation checklist.
   Apply 2.5 edit-goal grammar to 2.5 edits and legacy heading rules only to
   the legacy path. Include observable face-fidelity criteria when relevant.
5. **Model and operation** — resolve the model, transport tool, edit operation,
   and reference mode before choosing a checklist. Default 2.5 edit uses
   `seedance_create_task` with `omni_reference_task_type: edit`; 4K follows the
   4K routing in `.agents/contracts/routing.md` and needs live tool evidence for
   the chosen path. Faces
   require fidelity QA, not a model switch.
6. **Duration and mode compatibility** — for 2.5 edit, validate source length
   against live edit limits and omit auto-locked `duration` and `ratio` fields.
   On a 2.0 path, validate its operation-specific limits. A generation maximum
   is not evidence of edit support. Mixed first/last-frame and reference bundles
   require explicit capability evidence even when chaining is requested.
7. **Project/scene/shot directory exists** — create it if missing:
   - `projects/<project>/scenes/scene-NN/sNN_shNNN/`

## Error handling

| Error | Cause | Action |
|---|---|---|
| `InputVideoSensitiveContentDetected.PrivacyInformation` | Provider rejected the video input | Record the exact error and stop the affected route. |
| Content safety rejection | Provider rejected the request or output | Preserve code/reason and request/task evidence; review actual content and rights, then make a legitimate reviewed revision or seek provider support |
| `OutputVideoSensitiveContentDetected.PolicyViolation` | Provider-reported policy rejection; cause may be unknown | Record the exact evidence without presuming a false positive; use support/appeal or a legitimate content correction, not wording intended to evade the filter |
| `resource download failed` (`InvalidParameter` on the video reference) | Presigned reference URL expired or a transient fetch failure | Reconcile acceptance first; refresh the recorded object's URL. A confirmed failed submission needs a new authorized, prepared operation; unknown acceptance never resubmits. |
| Invalid reference format | Video URL unreachable, image not valid PNG/JPEG | Verify file paths; re-encode images as PNG; use `kind: "base64"` for local files |
| Prompt too long | Exceeds 32,000 character limit (the MCP `seedance_create_task` video-generation tool accepts up to 32,000 characters) | Condense `New world:` and `Lighting:` sections; remove redundant detail |
| Local timeout / unknown acceptance | Completion or acceptance is unresolved | Retain `submission_unknown`; reconcile the same request, poll its known task ID, and never automatically resubmit |
| Provider terminal expired | Provider confirms expiration | Record terminal evidence; any authorized new take gets a new prepared operation and reviewed request |
| Face warp in output | Observed fidelity defect; cause unresolved | Review source detail, motion, references, and locks; record one requested delta and select a supported resolution for any authorized new take |
| Camera motion drift | Camera lock too vague in `Locks:` | Specify exact motion type (handheld bob, lateral sway, tracking speed) and add "frame-for-frame" lock; resubmit |

Always surface the `task_id` in error reports — it is the reference for support
and debugging.

## Cost considerations

Estimate costs using the chosen model, resolution and operation when evidence is available. Verify ordinary 4K support separately from Draft promotion limits. Preserve model pins.

Guidelines:
- **Default to a single take** (`t01`) for VFX development. Generate multiple
  takes only for final selection.
- **Use a supported variation tool for the resolved model/operation** when the user
  requests multiple takes and current capability evidence supports that model,
  operation, and resolution. Prepare and track each variation independently;
  choose concurrency within the transport limits.
- **Cost reporting is informational.** Report available per-take estimates
  or unknown, including for 4K. Do not require cost confirmation or a spending
  authorization for in-scope generation; preserve the project approval mode.
- **Cache and reuse** — if a take is approved, mark `status: approved` in the
  manifest. Do not regenerate approved takes.

## Pipeline checklist

Before declaring a VFX shot complete, verify:

- [ ] **Review mode applied** — applicable focused evidence in default;
      complete hash-bound review in strict. Use 2.5 edit-goal grammar for 2.5
      edits and legacy headings only for a supported selected 2.0 branch.
- [ ] **Supported model/mode/resolution** — face/detail fidelity included in QA
- [ ] **Enabled scoped still** — matching selected scene/visual reference reused or separately
      registered, persisted and selected; video rebound after selection
- [ ] **Final audio re-checked** — a promoted final's audio is not byte-identical
      to the draft's
- [ ] **Chaining inputs** — requested last-frame output and the next shot
      reference roles are supported by the selected model/operation.
- [ ] **Audio mode** — matches the request and uses only supported parameters.
- [ ] The completed create job returned per-variation task IDs, recorded before polling.
- [ ] `gen_task_get` returned success for the selected task ID.
- [ ] **Video saved locally** — asset in `scenes/scene-NN/sNN_shNNN/`
- [ ] **Last frame saved** — PNG alongside the video (if chaining)
- [ ] **`shot.md` manifest written** — full YAML frontmatter with model, prompt
      references, seed, params, cost, status, artifacts
- [ ] **Prepared prompt verified** — the immutable `prompt_...md` snapshot was
      saved before submission beside the planned output and its hash still
      matches the request and `shot.md`.
- [ ] **Cost recorded** — estimated cost, confirmed billing, and provider usage
      remain separate; unavailable fields are recorded as unavailable.
- [ ] **Status set** — technical success enters `review`; a mode-authorized,
      hash-bound decision records `approved` or `rejected` after actual QA.
- [ ] **No secrets in manifest** — API keys, tokens, credentials never in
      frontmatter or prompt files
