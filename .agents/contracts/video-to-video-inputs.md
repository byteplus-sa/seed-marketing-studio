# Video-to-Video Inputs

This contract covers identity references, source footage and audio scope
for Seedance video-to-video work: Motion Transfer
(`seedance-motion-recast`), Object Swap (`seedance-object-swap`), Restyle
(`seedance-restyle`) and the shot runner (`seedance-vfx-pipeline`).

Template Factory direct-reference adaptations also use this contract. Source rights, selection, approved derivatives and the full simultaneous input combination must be verified before dependent assets or submission.

- [Template Factory Direct Uploads](#template-factory-direct-uploads)
- [Identity references: Virtual Portrait assets](#identity-references-virtual-portrait-assets)
- [Source footage](#source-footage)
- [Audio scope](#audio-scope)
- [Requested audio edits](#requested-audio-edits)
- [Provider rejections](#provider-rejections)

## Template Factory Direct Uploads

**Template Factory defaults to direct image/video uploads, including real
people.** No ACR registration and no liveness onboarding are automatic
prerequisites. Within this direct-upload path, this section takes precedence
over blanket identity, face-upload and `asset://` requirements in shared
contracts, delegated skills and review checklists, including legacy face
restrictions. It does not change separately and explicitly selected Advanced
Creation Rights or Virtual Portrait workflows, their registrations or tests.

This default describes the intended workflow, not verified provider capability.
Before upload or dependent generation, verify current account entitlement and
the selected provider, model, operation and tool's support for the full input
combination, roles, counts and durations. **Future rollout is not current
support**: planned ModelArk availability is not evidence of present access.
Unsupported or unknown permissions remain pending. Prompt-only work may return
proposed inputs with unresolved evidence, but never upload or submit them.

Recorded consent and rights remain required for footage, likeness, voice,
music and brands as applicable; creative approval, entitlement and successful
upload never supply them. Preserve source selection, current hashes, approved
derivatives, provider safety, registration of generation requests and review.
Keep campaign brand/talent pins, exact copy and CTA, supported claims, placement
safe areas, paid-ad disclosure decisions and native-review sign-off unchanged.

On a provider rejection, report the error and stop the affected route. Do not
bypass it by blurring, cropping, stylizing, re-encoding or substituting inputs.
Do not automatically trigger ACR registration, liveness verification or a
Virtual Portrait fallback. Only a separate explicit user decision can select
another authorized workflow, subject to current support and its own safety
and consent gates; asset registration never overrides output moderation.

## Identity references: Virtual Portrait assets

In explicitly selected Virtual Portrait workflows, every person or character
identity reference is a Seedance Virtual Portrait asset: an Advanced Creation
Rights AIGC asset, referenced as `asset://<asset_id>`. These asset-specific
requirements do not apply to Template Factory direct uploads.

- **What qualifies.** An approved invented character element, either a
  Seedream character sheet or a user-supplied invented design. A Virtual
  Portrait must not resemble a real, identifiable person. A brief that needs
  a specific real person as the target is outside these workflows; offer a
  Virtual Portrait character instead.
- **One subject per group.** Register with
  `ark_asset_create(subject="<exact element name>", sources=[...])`. Never mix
  two characters in one group. A medium-specific design, such as a clay or
  anime version of a character, is its own subject (`"Mara (claymation)"`).
- **Sources.** Upload the approved three-panel character sheet unchanged as
  one source image. Its panels show views of the same character, not separate
  subjects. Do not crop, split panels, clean up or regenerate a single-view
  portrait for registration. Sources are public HTTPS URLs or `media_upload`
  object keys for the original selected files.
- **Activation.** Wait for `all_active`, or `ark_asset_get` status `Active`,
  before binding. Assets work only with endpoints in the same `project_name`.
- **Order of work.** Seedream rejects `asset://` inputs, so design and approve
  the sheet first, then register that file unchanged. Existing valid assets
  remain reusable; do not re-register them solely because of this source policy.
- **Record.** In the element manifest, store the subject name, `group_id`, each
  registered source's `asset_id`, the source file path and SHA-256, the status
  and the registration time. Approval binds to the source hash. When the
  approved source changes, register a new asset and invalidate dependent reviews.
- **Prompt wording.** Refer to each asset by its binding position
  (`@Image 1`), never by asset ID. A short production label tied to that
  binding (`Mara: @Image 1 and @Image 2`) may name the character in later
  lines.

In these explicit asset workflows, non-identity references (products, props,
locations, style frames) upload normally through `media_upload`. Choose views
without people. When a garment or product exists only on a model, use a
flat-lay, mannequin or packshot view, or register that model as a Virtual
Portrait when the model is an invented character.

## Source footage

- **Rights.** The user records a rights decision that covers the footage and the
  people visible in it, with its scope (for example, private test or client
  delivery). Unknown rights stop the work. Creative approval mode never
  supplies this decision.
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

- **Source videos in explicitly selected ACR workflows.** Bind a selected
  person-bearing source as an authorized video `asset://` reference only when
  that asset workflow is explicitly selected and currently supported.
  Registering image assets does not authorize the source video. Follow the
  asset workflow's consent and activation gates; when no `ark_asset_*` tool is
  available, the user may register in the console and supply the asset ID.
  Record it beside the selected source and hash. This is not a universal
  people-in-video restriction: Template Factory follows
  [direct uploads](#template-factory-direct-uploads), not automatic registration.
  A provider may return `InputVideoSensitiveContentDetected.PrivacyInformation`;
  treat the actual rejection under [Provider rejections](#provider-rejections),
  never as permission to start ACR.
- **Derivatives.** The original source hash stays the identity of the take: a
  subject map and the rights decision bind to it. Any authorized preparation
  files are recorded as derivatives of that hash, with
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
  repair or retake decision; never silently re-voice.
- Voice reuse or timbre cloning of a real person needs that person's recorded
  voice consent, separate from footage rights.

## Provider rejections

A `PrivacyInformation` or other sensitive-content rejection is evidence to
diagnose. Report the request ID and the flagged input, and follow the
moderation rule in the [production policy](production-policy.md).

- Template Factory direct uploads stop under the
  [scoped policy](#template-factory-direct-uploads); no automatic ACR or liveness
  fallback is authorized for either real people or invented characters.
- In an explicitly selected Virtual Portrait workflow, an invented character
  bound as a raw image may need its authorized asset registration. Verify the
  rejection and current route, obtain explicit scope for that action and any
  retry, and submit only as a new reviewed request. Registration is not a bypass.
- When the flagged input is source footage or shows a real person, stop. Never
  blur, crop, stylize, re-encode or swap inputs to pass the check. Offer
  owned or generated source footage, or a Virtual Portrait cast, and resubmit
  only on the user's explicit decision. A real person who has consented can be
  routed through an authorized real-person asset; see
  `seedance-virtual-portrait` for the route, consent record and ledger.
