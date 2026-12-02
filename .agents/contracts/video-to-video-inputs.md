# Video-to-Video Inputs

This contract covers identity references, source footage and audio scope
for Seedance video-to-video work: Motion Transfer
(`seedance-motion-recast`), Object Swap (`seedance-object-swap`), Restyle
(`seedance-restyle`) and the shot runner (`seedance-vfx-pipeline`).

Users can generate with real people through BytePlus Advanced Creation Rights or [Lumina KYC](https://docs.byteplus.com/en/docs/seedream/lumina-kyc-verification) when enabled for their account. Use the selected image or video in a supported input role. An explicitly selected reusable library asset must be active, accessible to the project and accepted for the intended reference role. Use an ordered reference label in the prompt and keep transport identifiers in the request.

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

A `PrivacyInformation` or other sensitive-content rejection is evidence to
diagnose. Report the request ID and the flagged input, and follow the
moderation rule in the [production policy](production-policy.md).

Stop the affected request. Do not alter inputs, change accounts or switch routes to bypass a rejection. Report the provider's stated reason and request ID.
