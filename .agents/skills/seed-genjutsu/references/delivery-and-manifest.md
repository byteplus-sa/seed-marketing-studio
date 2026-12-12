# Delivery And Manifest

Focused reference for [execution guide](execution.md). Read [the entrypoint](../SKILL.md) for
mode selection and caller responsibilities.

- [Step 5 — Download and save the asset](#step-5--download-and-save-the-asset)
- [Step 6 — Write the shot.md manifest](#step-6--write-the-shotmd-manifest)
- [Step 7 — Verify the prepared standalone prompt file](#step-7--verify-the-prepared-standalone-prompt-file)
- [Step 8 — Report results](#step-8--report-results)

## Step 5 — Download and save the asset

On `succeeded`, retrieve the video and any requested last frame via the
[verified transport](submission.md#step-4--poll-for-completion). Download
hosted outputs before expiry. If server persistence was requested, check
the returned artifact and persistence status. Verify local bytes and hashes
before claiming delivery. Recover failed transfers without regenerating.
Record only returned IDs and durable URIs. Keep signed URLs out of manifests.

Save the video in its shot directory:

```
projects/<project>/scenes/scene-NN/sNN_shNNN/sNN_shNNN_t01_v01.mp4
```

File naming follows the workspace convention:
- `<scene>_sh<NNN>_t<NN>_v<NN>.mp4` — e.g. `s01_sh010_t01_v01.mp4`
- If approved as final: `<scene>_sh<NNN>_final_v<NN>.mp4`

If `return_last_frame=true`, save the last frame image alongside the video for
chaining:

```
projects/<project>/scenes/scene-NN/sNN_shNNN/sNN_shNNN_t01_v01_lastframe.png
```

> **Delivery transcode (HEVC → H.264).** Seedance 2.5 edit outputs are usually
> HEVC (`video_codec: hevc`). Lark/doc previews and many players need H.264. Keep
> the HEVC master as the archival take. Convert only when needed for the requested
> delivery, copying compatible audio unchanged; disclose any audio transcoding:
>
> `ffmpeg -i <take>.mp4 -map 0:v:0 -map 0:a? -c:v libx264 -pix_fmt yuv420p -profile:v high -crf 20 -c:a copy -movflags +faststart <take>_lark_h264.mp4`

## Step 6 — Write the shot.md manifest

For enabled character swaps, retain the [scene-image lineage and decisions](scene-image.md#reuse-and-invalidation)
in existing shot/element notes: effective on/off, named source subject,
original video hash, full-frame path/hash and measured timestamp/index/PTS/
time_base/extraction, target view hash/selection, clothing policy, image
prompt/request/profile, image task/artifact IDs, scene-output hash and actual
QA/selection evidence. The scene element remains appearance-only, not canon
for motion or a new editing master. Preserve explicit pins and all history.

The video request records original @Video1, identity @Image1, selected generated
scene @Image2 and extra views at @Image3 onward with current hashes and manifest
selection evidence. The stage-one source frame is not a downstream reference.
Bind source/target/frame/prompt/request files and an immutable lineage snapshot
in decision `upstream_sha256`, not the selecting manifest itself, so changes
invalidate affected decisions without self-invalidating the writer; do not rewrite
old records or treat provider success as approval. Persist images as well as
videos locally, with actual dimensions/opacity, bytes, SHA-256 and separate
estimated/confirmed costs. Explicit off has no scene dependency.

Enabled restyle/motion transfer adapts the same records through
[visual-reference lineage](visual-reference.md#reuse-and-invalidation).
Record mode, effective choice, source/frame lineage, approved target brief,
each supplied ref hash/selection and declared role, mappings, still prompt/
params/model/operation/transport/schema, output hash and selection.
Image stage is actual full-frame Image1 then supplied Image2+; video stage is
original Video1 then supplied Image1..N and selected generated ImageN+1
(Image1 if none), with no downstream raw frame. Immutable lineage and upstream
selection files bind decisions, not the still's own mutable selecting manifest.
Reconcile current choices before reuse; changes invalidate dependent reviews,
requests and Draft promotion. Preserve history and independent marketing gates.
Explicit off/words-only/no-image-generation retains direct video with no still.

Write the `shot.md` file in the shot directory with full YAML frontmatter for
reproducibility:

```
projects/<project>/scenes/scene-NN/sNN_shNNN/shot.md
```

**Manifest template:**

```yaml
---
project: <project>
scene: <scene>
shot: <shot>
model: <resolved model from the prepared request>
mode: V2V
vfx_level: <1 | 2 | 3>
references:
  - <source video path or URL>
  - elements/<character-id>/<character-sheet>.png
  - elements/<location-id>/<location-sheet>.png
prompt_file: scenes/scene-NN/sNN_shNNN/prompt_sNN_shNNN_t01_v01.md
prompt_sha256: <sha256 of exact submitted prompt>
seed: null
params:
  resolution: <submitted supported resolution>
  omni_reference_task_type: edit
  audio: <actual submitted audio setting, if supported>
  watermark: false
  return_last_frame: true
  submission_mode: single
take: t01
version: v01
status: review
cost_usd: <from MCP response>
billing_tokens_total: <from MCP response>
artifacts:
  - take: t01
    id: <artifact_id from MCP>
    uri: <seed-media:// URI from MCP>
    task_id: <task_id from MCP>
    media_type: video
    mime_type: video/mp4
    bytes: <file size>
    sha256: <hash>
    width: <probed width>
    height: <probed height>
    duration: <actual duration>
    audio_channels: <probed channels, or absent>
    audio_sample_rate: <from MCP>
    completion_tokens: <from MCP>
    cost_usd: <per-take cost>
    created_at: <ISO timestamp>
safety_identifier: <project>-<scene>-<shot>
---

# <shot> — VFX edit (<vfx_level>, <actual resolution>, <actual audio>)

<Description of the VFX edit performed on the source clip.>

## Source clip

- **Source**: `<source video path or URL>`
- **VFX level**: <1 — World Swap | 2 — Element Change | 3 — Handheld Showcase>

## Element references

- **@Image 1**: `<sheet>` — <element description>
- **@Video 1**: `<source>` — source clip for VFX edit

## Generation parameters

- **Model**: <resolved submitted model>
- **Resolution**: <probed width and height>
- **Ratio**: <probed aspect ratio>
- **Duration**: <N>s
- **generate_audio**: actual submitted supported setting matching the brief
- **Audio scope**: native unchanged, or explicitly requested silence, exact master or audio edit
- **Source**: `<path>` — SHA-256 `<hash>`, with actual audio presence and timing
- **Audio derivative, only when requested**: `<path>` — SHA-256 `<hash>`, authorized changes and independent tails
- **watermark**: `false`
- **return_last_frame**: `true` (for shot chaining)
- **safety_identifier**: `<project>-<scene>-<shot>`

## Cost

- <N> take × $<cost>/take = **$<total> total**
- <N> × <tokens> completion tokens = <total> total tokens

## Prompt

Full prompt text saved at:
- `scenes/scene-NN/sNN_shNNN/prompt_sNN_shNNN_t01_v01.md`

## Reproduction

To re-create this take from this manifest alone:

1. Resolve the prepared request and its exact prompt/reference hashes.
2. Validate the currently supported transport, model, operation, and ordered
   inputs; do not copy stale parameters or presigned URLs blindly.
3. A reproduction is a new authorized operation, not a retry of the original.
   Persist the new prepared request and complete its review before submission.
4. Poll the new task to terminal, then download and inspect the actual media.
5. Record actual streams, dimensions, duration, usage, and confirmed cost.

```

## Step 7 — Verify the prepared standalone prompt file

Verify the immutable prompt snapshot saved before submission, alongside the asset:

```
projects/<project>/scenes/scene-NN/sNN_shNNN/prompt_sNN_shNNN_t01_v01.md
```

The file is plain Markdown containing the full VFX prompt text (from
the selected model's complete edit grammar), human-readable and
shareable without parsing YAML frontmatter.

## Step 8 — Report results

After completion, report to the user:

| Field | Source |
|---|---|
| **Status** | `succeeded` / `failed` |
| **Local file path** | `projects/<project>/scenes/scene-NN/sNN_shNNN/<file>.mp4` |
| **Artifact URI** | `seed-media://artifacts/<id>` (only for a returned stored artifact) |
| **Task ID** | From MCP response |
| **Cost** | `cost_usd` from MCP response |
| **Tokens** | `completion_tokens` from MCP response |
| **Resolution** | Probed output width and height |
| **Duration** | Actual output duration |
| **Last frame** | Path to saved last-frame PNG (if `return_last_frame=true`) |
| **Latency** | Wall-clock time from submit to succeeded |
| **Manifest** | `projects/<project>/scenes/scene-NN/sNN_shNNN/shot.md` |

If the task failed, report:
- The `error` field from the MCP response
- The `task_id` for support reference
- Suggested retry action (fix prompt, change reference, resubmit)
