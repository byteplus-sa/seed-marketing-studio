# Submission

Focused reference for [execution guide](execution.md). Read [the entrypoint](../SKILL.md) for
mode selection and caller responsibilities.

- [Step 3 — Submit via MCP](#step-3--submit-via-mcp)
- [Step 4 — Poll for completion](#step-4--poll-for-completion)

## Step 3 — Submit via MCP

Enabled character swaps must complete [scene-image production and selection](scene-image.md#production-and-selection)
first: register the image operation before its own submission, persist and
inspect the actual still, select under the approval mode, then rebind and
register the video separately. The source frame is not the selected scene.
Video inputs are original @Video1, identity @Image1, selected scene @Image2,
then additional selected views; verify the entire simultaneous combination.
Only supported tool fields apply, not assumed first_frame/mask or raw API flags.
Explicit off retains the direct-view submission with no image stage.

Enabled restyle/motion transfer follows [visual-reference preparation](visual-reference.md):
precheck frame plus optional supplied refs (including frame-only synthesis)
and original video plus supplied refs plus one generated still before assets.
Register/persist/QA/select the still first, using actual frame Image1 then
supplied Image2+. Rebind video to original Video1, supplied Image1..N and
selected generated ImageN+1 (Image1 if none); never attach the raw frame.
Fresh prompt/selection hashes and a separate registered video request precede
full-source Draft and unchanged-input promotion. Unknown support or failed/
unselected still keeps video pending. Explicit off, words-only or
no-image-generation skips still prep, never merely an absent user image.

Apply [execution](execution.md) authorization and review modes first.
Persist the exact prompt snapshot and prepared operation in `task_ids.json`
through `prepare_request.py --register` before submission. Bind applicable
required evidence to its request hash, model, edit mode and change contract.
Strict requires complete prompt review; default does not acquire that report
unless requested or required by an applicable rule. Any supplied failing,
stale or incomplete review blocks. Submit only after preflight.
Resolve the selected exact operation first. The example shows the retained native 2.5 edit route. Supply only accepted reference roles and replace placeholders with the selected model and approved inputs.

On hosted Seed MCP, call `seedance_create_task` directly in the foreground
with the supported provider input. For example,

```json
{
  "input": {
    "model": "<selected exact model>",
    "prompt": "<approved prompt>",
    "videos": [
      {
        "kind": "url",
        "url": "<authorized source>",
        "role": "reference_video"
      }
    ],
    "omni_reference_task_type": "edit",
    "resolution": "480p",
    "draft": true
  }
}
```

Use the [execution profile](../../../contracts/seedance-execution-profiles.md) for model-specific resolution, duration and edit controls. Keep source ratio and duration locked when required. Ordinary output resolution, native Draft and promotion have separate capability evidence.

- **Audio controls** follow the brief and verified model/operation support.
  Native audio is sufficient unchanged for VFX, Object Swap, Motion Transfer
  and Restyle. Do not require silent input or a post soundtrack, per the
  [video-to-video inputs contract](../../../contracts/video-to-video-inputs.md).
- **`return_last_frame = true`** — returns the last frame image, enabling
  shot chaining for multi-shot VFX sequences.
- **`safety_identifier`** — set to `<project>-<scene>-<shot>` for
  traceability.

Only on a legacy connection offering `ark_job_submit`, wrap the provider input, save the returned job ID immediately and poll `ark_job_get`. A completed create result can contain several `tasks[]` entries; store each accepted provider task ID with its registered operation before polling, and record variation-specific errors or ambiguous acceptance separately.

## Step 4 — Poll for completion

Poll known provider IDs together in the foreground, respecting the returned polling interval:

```json
{"input":{"task_ids":["<provider task ID>"],"persist_output":false}}
```

Call `gen_task_get` with that input. Read each task’s status and errors by ID. On hosted MCP download successful results before expiry.
Where storage is supported use `persist_output: true` on successful task IDs
with the selected direct operation or advertised legacy job wrapper.

Record per-task outputs and inspect the returned artifacts. On a timeout, recover the known job or task. Retry only retrieval or persistence for an already generated output. A failed, cancelled or expired task requires a separately authorized new operation to generate again.
