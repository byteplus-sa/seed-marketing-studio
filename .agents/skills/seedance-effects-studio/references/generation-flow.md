# Generation flow

Exact calls, parameters, records and checks for stages 6 to 10 of the
[orchestrator procedure](../SKILL.md). Observed on 2026-10-08 with the live
`ark-mcp` tools; recheck the tool schema before relying on a field.

## Project

For new work, prepare `projects/<name>/` with `project.md` and `task_ids.json`.
Initialize Studio with `studio_project.py init PROJECT` before registering
the first operation, including a generated start frame. Run
`studio_project.py sync PROJECT` once a take exists.
Keep existing review and approval modes. For new briefs, apply
[workspace preferences](../../../contracts/workspace-preferences.md) before
[production defaults](../../../contracts/production-policy.md).
Use `uv run python` for
the repo scripts. Local state follows the repo naming contract: prompt snapshot
`prompt_<stem>.md` beside the output, `<stem>.mp4` for the take.

## Start assets

| Need | How |
| --- | --- |
| Photo as `first_frame`, `last_frame` or `reference_image` | Use a supported image input. Where `media_upload` is available and can read the file, follow its schema for media type, MIME type, path, storage scope and expiry. The result URL is a signed, expiring transport value: pass it into the request, never write it to a file or a message |
| Missing start frame (giant frame, destination image, water wall, palm-up frame) | `seedream_generate_image` via the selected transport, the user's photo as `@Image 1` bound for identity only, size matching the target ratio. Do not pass `output_path` through the job |
| Source clip for `v2v-restyle` | Follow the video-to-video inputs contract and `seed-genjutsu` (restyle); use the selected clip and any identity references in their supported roles |

A generated or edited image is not usable as a reference until it is saved
locally, hashed, inspected and approved: write a candidate review (criteria,
observations, limitations, recommendation), a decision record and a manifest
with `selection_evidence`. `prepare_request.py --ref path:role:manifest`
rejects an unapproved reference.

## Provider rules

Verify current model and operation capabilities against the live tool schema
and authoritative provider documentation. Preserve documented unsupported
flags; unknown support is not permission to submit. Recipe validation is
separate from capability support (see [evidence status](evidence-status.md)).

- **Last-frame-only is rejected.** Require `first_frame` with `last_frame`;
  `earth-zoom` and `lidar` include a generated first frame plus the photo as the
  last frame. Verify identical first/last image support for `cutout`.
- **Ratio.** A first frame locks the ratio, so omit `ratio`. A route with no
  first frame must set `ratio`.
- **Audio review.** Review the current track against the requested sound design.
  Respect output-audio moderation (`OutputAudioSensitiveContentDetected.PolicyViolation`);
  a rejection is not permission for an automatic retry. Use native audio off
  and a separate post bed when that is the selected audio workflow.
- **Video-to-video.** Use selected footage in its supported role. Every new retained native 2.5 edit sets explicit
  `resolution: "480p"` and boolean `draft: true` in both modes. Resolve schema
  or transport conflicts before submission, never omit the flag.
- **Lettering review.** Check generated surfaces for unwanted lettering; exact
  readable overlays remain a post-production requirement.
- **Count review.** Preserve requested counts at every timestamp and count on
  full-size frames of the current take; report the numbers found.
- **Timing review.** Compare current cut timing and cadence with the recipe.
  Use deterministic post steps when exact timing is required.

## Hash, review, register

Default review uses inline preflight, current capability evidence and
registration. Use the detailed review below in strict mode or when requested.
Satisfy required rules with current evidence in either mode. A supplied
review remains bound to the exact request hash.

1. Write the prompt to its snapshot path and resolve capability evidence into
   `capabilities/<name>.json` (model, source, `verified_at`, parameter schemas,
   `reference_roles`, `max_references`,
   `supports_first_frame_with_reference_images`). First-frame and reference
   images cannot be mixed.
2. Run `prepare_request.py` with the arguments below but **without** `--review`,
   `--write` and `--register`. It validates the bindings and prints
   `request_sha256`; nothing is written.
3. Run `prompt-review` bound to that hash and write the review record with
   that `request_sha256`. Review inline by default; use a sub-agent only when
   the user explicitly requests sub-agent prompt review for the project or
   specific generation. Resolve CRITICAL and MAJOR findings; any changed
   prompt, parameter or reference byte changes the hash and needs a new review.
4. Re-run the same command with `--review`, `--capabilities`, the
   `--required-rule` values and `--write --register` (a Studio project needs no
   canvas for this; a pre-Studio canvas project needs its current `showcase.json`
   and `index.html`):

   ```bash
   uv run python .agents/scripts/prepare_request.py \
     --project projects/<name> --asset s01_sh010_t01_v01 \
     --prompt scenes/scene-01/s01_sh010/prompt_s01_sh010_t01_v01.md \
     --model dreamina-seedance-2-5-260628 --operation generate \
     --param 'resolution="480p"' --param duration=10 \
     --param generate_audio=true --param watermark=false --param draft=true \
     --expected-output scenes/scene-01/s01_sh010/s01_sh010_t01_v01.mp4 \
     --operation-id seedance-s01-sh010-t01-v01 --schema-version 2 \
     --ref scenes/scene-01/s01_kf01_v01.png:first_frame:scenes/scene-01/keyframe.md \
     --review reviews/review_s01_sh010_t01_v01.json \
     --capabilities capabilities/seedance-25-draft-480p.json \
     --required-rule asset.visible_consistency \
     --required-rule narrative.observable_event \
     --required-rule references.ordered_bindings \
     --write --register
   ```

   This example assumes supported native audio; explicit silence or post-owned
   sound selects its own verified controls. JSON values are quoted inside `--param`; paths for `--review`,
   `--capabilities` and `--ref` are project-relative. Omit `ratio` for a
   first-frame route (it locks to the image) and set it for `reference_image`.
   The request hash covers prompt bytes, parameters and ordered reference
   hashes and roles; a changed byte needs a new review.

   Shot rules: each recipe carries an explicit per-shot camera plan, so record
   that exemption in the shot manifest and do not pass `shot.plan_bound`,
   `shot.variety` or `shot.axis_carry` as required rules; the reviewer records
   them as `not_applicable` with the exemption as the reason.

### Start frames are operations too

For a missing start frame, freeze the prompt, hash inputs, run the
applicable review and register the operation. Use
`--model dola-seedream-5-5-261028 --operation generate` for the workspace
default, preserving explicit pins. Bind the user's photo as `@Image 1`
in the `reference_image` role. Honor the requested count, otherwise use one
sample in default mode and three in strict mode. Save, hash and inspect
results locally. Only an approved start frame may be passed to Seedance.

## Submit a draft

Move the registered operation to `submitting` before the call
(`operation_store.transition_operation`). On hosted Seed MCP call
`seedance_create_task` directly. For example, the first frame locks ratio.

```text
{input: {model: selected_exact_model, prompt,
  images: [{kind: "url", role: "first_frame", url}],
  resolution: "480p", duration, generate_audio, watermark: false, draft: true}}
```

- Use `ark_job_submit` only on an advertised legacy job route. Save the
  wrapper ID in `extensions.ark_job_id` and retrieve its result with
  `ark_job_get`. Never substitute that ID for the write-once provider ID.
- Persist every accepted provider ID immediately before polling.
  Poll `gen_task_get` with `task_ids: [provider_task_id]` and
  `persist_output: false` for hosted MCP. Resume known IDs after timeouts.
  Use `persist_output: true` only when supported by the transport.
- Express a locked camera in the prompt. Confirm supported fields and
  report actual usage separately from estimates.
- Two images use roles `first_frame` and `last_frame` and no `ratio`; the first
  frame locks it.
- Never resubmit after an ambiguous timeout; reconcile first.

## Persist and inspect

Download a successful hosted result before URL expiry. For a local store,
use the returned artifact or supported `seed_media_export_artifact` route
within allowed output roots. Verify the saved take and compare hashes when
available. Retry persistence without regenerating. Read stream properties
with `ffprobe`. Record any artifact ID, bytes,
SHA-256, duration, resolution, whether an audio stream exists, and the usage
tokens (observed 58k to 96k completion tokens per 480p draft of 6 to 10 s;
estimated cost stays separate from confirmed billing).

Inspect by sampling frames, not a single thumbnail:

```bash
ffmpeg -v error -i take.mp4 -vf "fps=2,scale=200:-1,tile=8x3" -frames:v 1 sheet.png
ffmpeg -v error -ss 3.6 -i take.mp4 -frames:v 1 count_check.png
```

Check each QA item of the recipe against the sheet. Count people and copies on a
full-size frame at the timestamp the recipe names. Listen to the native track for
music, singing and speech. Use authorized playback or an approved local
analysis copy. Where available and authorized, `seed_audio_understand`
can flag moments for human listening. Report any unverified audio.

## Decide and promote

- **Revise:** write Locked / Delta / Acceptance, change one thing, re-review,
  new operation ID and a new draft.
- **Promote:** first verify current native Draft/promotion support in the live
  tool/model/operation. A 480p output alone is insufficient. If unavailable,
  resolve the capability or transport; do not substitute a non-draft 2.5
  generation. For a supported native promotion, `seedance_create_task`
  with `draft_task_id` (the Draft task ID,
  at most 7 days old) and only `resolution`, `watermark`, `return_last_frame`.
  Prompt, images, duration and audio come from the draft. Promotion renders
  1080p in the documented path; revalidate these capability constraints.
  Report current cost when known, otherwise unknown without blocking promotion.
  If the promotion cannot provide the delivery target, resolve a supported
  export path; any new 2.5 generation still starts as a native Draft.
  Follow existing generation authorization and project approval mode;
  request authorization only when the final operation exceeds that scope. A promotion is a
  paid operation and is registered before it is submitted: operation ID
  `<draft operation>-promote`, the draft's prompt snapshot and references, params
  `draft_task_id`, `resolution`, `watermark`, so a timeout can be reconciled. Its
  prompt review may reuse the unchanged prompt findings, but its complete final
  request hash, parameters, references and current capability evidence need a
  fresh request review; inspect and select the final output again. Check the registry accepts the current operation shape before submission.
  Check the draft's audio track first (the promotion reuses its audio setting),
  then check the final's track again: final audio is not byte-identical to the
  draft's.
- Apply the recipe's **Post** steps to the accepted master; keep the provider
  master untouched.

## Post steps

| Post | Tool and note |
| --- | --- |
| HUD, labels, UI text, city names, captions | Author with `html-graphic-render` (static) or HyperFrames (timed), composite with FFmpeg; text is never prompted into the clip |
| Split-screen stack (painting effects) | `ffmpeg -i person.mp4 -loop 1 -i painting.png -filter_complex "[0]scale=W:W[a];[1]scale=W:W[b];[a][b]vstack" -t D out.mp4`; the painting is a public-domain scan with source URL and SHA-256 recorded. From a 9:16 clip: crop a 9:8 band (`crop=iw:iw*8/9:0:Y`, Y chosen so the head stays in), scale it to 720x640, stack it over a 720x640 painting panel for a 720x1280 result |
| Fisheye (animal ride) | Recipe for a 9:16 clip: scale to 720x1280, pad to a 1280 square, `v360=input=flat:output=fisheye:ih_fov=90:iv_fov=90:h_fov=90:v_fov=90:w=1280:h=1280`, black mask outside a circle of radius 630, crop the centre 720x1280. Review the chosen FOV and centre magnification on the current composite; the circle is wider than the frame, so black arcs show only at top and bottom |
| Stepped 10 to 12 fps cadence (restyle looks) | Drop to the stepped rate then hold-frame back to 24 fps (`fps=12,fps=24`) |
| Explicitly requested ambience or sound effects bed | Generate only the requested sound, verify timing and attach within scope; no default loudness processing or frame-sync guarantee |
| Chained second clip (eyes-in destination) | A separate draft whose first frame is the destination image, joined in FFmpeg |

## Failure behavior

| Failure | Response |
| --- | --- |
| Photo does not fit the recipe | Say what is wrong; rebuild the start frame or ask for a better asset |
| Moderation rejection | Keep the original error as evidence; revise only with a recorded, authorized delta |
| Count or position drift | Revise through Locked / Delta / Acceptance using the current take's observed discrepancy |
| Reference image rejected (privacy detection) | Stop the affected request and report the returned error |
| Last-frame-only rejected | Add a generated first frame; verify support before using the same file as first and last frame |
| Output audio rejected | Keep the error as evidence; retake with a recorded audio-sentence change or `generate_audio: false` |
| Native audio conflicts with the requested sound | Report the actual defect and obtain a scoped repair or retake decision; no automatic muting or post bed |
| Provider task failed | Evidence to review, not an automatic resubmission |
