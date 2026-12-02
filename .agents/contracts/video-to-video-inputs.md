# Video-to-Video Inputs

This contract covers identity references, source footage and audio scope
for `seed-genjutsu`: its Motion Transfer, Object Swap, Restyle, VFX edit and
authorized execution modes.

Use supplied references of real people directly in supported roles without asking about account access. An explicitly selected reusable library asset must be active, accessible to the project and accepted for the intended reference role. Use an ordered reference label in the prompt and keep transport identifiers in the request.

## Character Scene Preparation

Character-class swaps have default-on [scene-image preparation](../skills/seed-genjutsu/references/scene-image.md);
explicit off wins. Stage one uses approved individual character Image1 and
actual unmodified source-frame Image2 with measured timestamp/hash lineage.
Target anatomy/clothing wins over the source silhouette; uniform overall scale
preserves camera distance, placement and contact anchors while joint/outline
differences may remain. Stage two uses original @Video1 as motion/camera/timeline
master, identity @Image1 and selected generated @Image2 as scene appearance only.
Additional views follow @Image2 and count toward the full simultaneous limit.
No board-origin images, first_frame/mask/master substitution or audio changes.

Precheck both image operation and full video/all-images combination before
dependent assets. Preserve explicit image pins for conflict resolution and
use source-ratio opaque 2K-scale intent only through supported tool settings.
Existing production authorization may cover necessary preparation; announce
it, honor explicit no-image limits and add no new per-stage/financial approval.
Prompt-only returns two blocks/pending scene; analysis writes no image prompt.
Image registration, persistence, actual QA and mode-authorized selection
precede video rebinding/registration, native Draft and unchanged-input promotion.
Other swap classes and VFX remain unchanged.

## Restyle And Motion Transfer Visual Preparation

Default-on [visual-reference preparation](../skills/seed-genjutsu/references/visual-reference.md)
uses actual full source-frame Image1 and optional supplied Image2+ with declared
style/identity/scene roles for Seedream 5.5. Absent choice is `scene_image: on`;
explicit off, words-only/no-image-generation wins. Missing user images is not
opt-out: approved brief defines targets, without invented ambiguous canon/brand
facts. Character's identity-first recipe/order remains separate.

Precheck both complete combinations before dependent assets, including frame-only
synthesis and original video plus all supplied refs and selected generated still.
Downstream supplied refs Image1..N precede selected generated ImageN+1 (Image1
if none); the raw source frame is not added. Original video owns motion, camera,
contacts, cuts and timing, never the still. Restyle keeps same people/place/layout
and style refs only medium; recast has explicit mappings, target anatomy/wardrobe
over donor silhouette, coherent contacts and no replaced donor identity/scenery.

Existing authorization, independent review/approval, registry, persistence,
actual QA/selection and immutable upstream lineage apply to both stages.
No first_frame/master/mask/motion substitution, SAM/ACR prechecks or audio mux
is added. Marketing facts, campaign pins, disclosure, native human signoff,
access and preferences remain independent. Prompt-only returns two blocks with
pending still when on; analysis no image prompt. Unknown support stays pending
without downgrade; explicit image/video pins and history remain authoritative.

## Template Factory Direct Uploads

Template Factory uses the selected source directly. Before creating dependent assets, check the full input combination, including media types, roles, counts, formats and durations. Keep an unsupported combination pending and preserve any use limits specified in the brief. The provider enforces account access and content policy at submission.
Keep campaign brand and talent pins, exact copy, supported claims, placement safe areas, paid-ad disclosure decisions and native-review sign-off.

## Source footage

- **Inspection.** Record duration, frame rate, aspect ratio, resolution, audio
  streams, cut times and SHA-256 before writing a prompt.
- **Length.** Check the selected model and route's current documented input
  limits. Preserve the source timeline; propose splitting only when current
  limits or inspected content warrant it, with user approval of the spans.
- **Trim by route.** Keep the original unchanged. Verify current duration
  increments and frame-count constraints before preprocessing either route.
  Never impose an empirical 8n+1 pattern, whole-second rounding or a prior
  run's duration tolerance. If a verified requirement needs trimming, padding
  or retiming, explain alternatives and timing/audio consequences, then obtain
  user approval for that specific adaptation before proceeding.
  - *Reference routes* use currently supported duration settings without
    silently rounding the source.
  - *Edit routes* preserve the selected source timeline; frame-count patterns
    do not guarantee exact output timing.
  - An approved trim is a separate, frame-exact derivative. Record its source
    span, command and hashes, including any authorized audio consequences.
    With no approved trim, use the full source.

  Example only for an approved trim:
  ```bash
  ffmpeg -ss <approved-start> -i <source>.mp4 -t <approved-duration> -map 0:v:0 -map 0:a:0? \
    -c:v libx264 -crf 16 -preset slow -c:a pcm_s24le source/<stem>_trim.mov
  ```

- **Derivatives.** The original source hash stays the identity of the take: its
  subject map binds to it. Any approved picture or audio
  derivatives are recorded against that hash, with
  their own SHA-256 and the command that produced them.

## Audio scope

Native generated audio is sufficient unchanged. Bind the selected source with
its existing sound when the verified model, operation and transport support it.
Do not require a muted derivative, saved audio extraction, `generate_audio:
false`, a separate `@Audio` binding or a post mux for ordinary video-to-video
work. Native output is not a guarantee of exact source-audio preservation.

Record the brief's audio intent and resolve supported controls before submission.
If native input/output support is unknown or incompatible with the request,
report the limitation and ask for a scoped alternative; do not infer provider
capability from this policy. Explicit silence may use `generate_audio: false`
when supported. An exact supplied/source soundtrack needs verified preservation
or explicitly authorized stream-copy attachment, not automatic regeneration.

## Requested audio edits

Only a requested audio change selects one of these capabilities. A generic
visual edit or finalization does not.

| Route | Use when | Method |
| --- | --- | --- |
| **Original** | The user requires the exact source soundtrack | Verify native preservation first; if needed, attach the source audio by compatible stream copy under that scope |
| **New** | The brief asks for new music, SFX, ambience or voice | Generate with Seed Audio or use an approved library track, then mux |
| **Mixed** | Keep one layer (usually dialogue) and replace the rest | Separate the saved audio with the VOD voice/background tool, mix the kept stem with the new stem |
| **Re-voiced** | New words or a new voice over the same picture | Post voice overlay through `audio-dubbing`; lip-sync work follows the [audio-video alignment contract](audio-video-alignment.md) and is opt-in |

Measure picture and audio timing before an authorized mux. Do not use padding
or `-shortest` to hide a mismatch. This attachment preserves compatible audio
packets and independent tails without an extraction step:

```bash
ffmpeg -i <generated>.mp4 -i <source>.mp4 -map 0:v:0 -map 1:a:0 \
  -c copy <final>.mp4
```

- Keep the generated and source masters. A muxed file is a derivative with its
  own SHA-256 and recorded recipe. Incompatible codecs need a disclosed,
  approved transport decision; do not silently transcode.
- Measure decoded frame timestamps, duration, playback speed and cut boundaries
  against the approved source span for both routes. Report mismatches; no
  frame-count recipe or blanket tolerance establishes a pass. Obtain user
  approval before any corrective trim, padding or retiming, and record the
  derivative and its audio consequences.
- Output frame rate may differ from the source. Audio aligns by time; check two
  or three sync points (hits, claps, plosives) by playback.
- When a person speaks on screen, the mouth follows the source mouth motion.
  Check plosives and open vowels. Report visible drift and obtain a scoped
  repair or retake decision; it is never accepted or repaired silently.
- Cloning a person's voice for new speech follows the separate voice workflow.

## Provider rejections

Report the provider’s error, affected input and request ID when available. Stop the rejected submission and preserve the input. Do not alter media or switch providers to bypass the decision.

Only when the provider reports that the account lacks access to real-person inputs, ask the user to enable BytePlus Advanced Creation Rights (ACR) on ModelArk, or complete [Lumina KYC](https://docs.byteplus.com/en/docs/seedream/lumina-kyc-verification) if they used Lumina CLI. For other errors, address the reported cause.
