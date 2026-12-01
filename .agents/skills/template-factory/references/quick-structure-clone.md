# Quick structure clone

A light mode for "same structure as this ad, with my product". It keeps the
reference ad's **hook, pacing, scene jobs and CTA flow** and maps them onto a
product card, then writes one Seedance prompt per beat. It skips keyframes,
the storyboard, the per-beat motion breakdown and the reusable recipe.

## When to use it, and when not

| Use quick structure clone | Use the full factory or another route |
| --- | --- |
| One ad for one product, structure is what matters | Authorized source conditioning is wanted (direct-reference factory mode) |
| A compact inspected beat sheet is sufficient | Longer or denser edits need bounded inspection with source offsets and continuity notes |
| Motion can be re-staged freely | Source motion must carry through with rights and compatible inputs (direct-reference factory mode) |
| Product, CTA and supported facts are known | A music-led montage whose cut grid must be rebuilt shot by shot (compose with `reference-edit-rebuild`) |

A quick structure clone **is** a reference-ad recreation: the reference's own
opening is the hook. Do not add a hook from the `seedance-ugc-ads` hook library on
top of it.

## Inputs

- **Reference ad:** decodable local media resolved as pipeline step 1 (pin
  intake), with local path, SHA-256 and nonsensitive source provenance. Native
  inspection needs no upload; selected provider operations retain their own
  privacy, cost and transport contracts.
- **Product card:** the product manifest and its supported facts. When a
  `product-intake` card exists (`element.md` plus `facts.json`), only claims with
  `status: supported` may reach a prompt or a super. Without a card, use only
  facts the user supplied.
- **Product reference:** an official or user-supplied packshot, or an approved
  prop sheet, per [element identification](../../../contracts/element-identification.md).
- **CTA** and destination from the brief; a brand kit when one is pinned.

## Steps

1. **Rights check first.** The reference supplies structure only. Keep analysis
   in de-identify mode; follow
   [scope and evidence](../SKILL.md#scope-and-evidence):
   never bind the reference video or its frames, never carry over its
   taglines, typography, trade dress, music or recognizable talent, and give
   original talent distinct wardrobe and colours.
2. **Measure.** Probe picture duration and detect hard cuts with `ffmpeg`.
3. **Beat sheet.** Inspect the reference through capable native video/image
   tools, using timestamped frames and local measurements. Use permitted visual
   understanding tools when native perception is insufficient. Record, per
   beat: start and end seconds, the beat's job (hook, problem, demonstration,
   proof, payoff, CTA or another plain label), shot size and camera, pace (cuts
   inside the beat), the role of on-screen text (never its words) and the audio
   role (speech, music, effect, silence). Describe audio only after verified
   native/tool perception or documented human listening; a transcript or
   waveform alone is insufficient. Mark unavailable audio evidence unresolved.
   Correct boundaries against inspected cuts and return the beat sheet in chat
   for writing-only work. Save `templates/<pin-id>/beat-sheet.md` only when
   persistence or production is authorized, with a table:

   ```markdown
   | Beat | Start–end (s) | Job | Shot and camera | Pace | Text role | Audio role | Product mapping |
   ```

   Record the reference SHA-256, reviewer/tool, inspected ranges and uncertainty
   at the top. For production, the beat sheet is this mode's
   `scene-breakdown` evidence; no retired template-analysis schema is required.
4. **Map onto the product card.** Fill the "Product mapping" column for every
   beat with a supported fact or a demonstrable action. A beat whose job needs
   evidence the card does not have (a testimonial, a number, a comparison)
   becomes a neutral demonstration or is flagged unresolved; never invent the
   evidence. The CTA beat uses the brief's CTA verbatim.
   For an analysis-only request, stop at the requested beat sheet and mapping.
   For prompt-only work, write the requested prompts without creating production
   state. Neither mode authorizes submission or requires Studio stage locks.
5. **Shot plan and shot manifests, production only.** Group the beats into natural-duration
   clips (one beat, or a run of adjacent short beats), then write one shot
   manifest per clip at `scenes/scene-NN/sNN_shNNN/shot.md` so
   `studio_project.py sync` and `place` can find it. Each manifest records the
   clip's beats and the shot plan from the beat sheet: duration, shot size,
   angle, camera move, lens intent and a named light source. A static camera
   or constant light carries a recorded reason. When the beat sheet does not
   settle those values, compose with `seedance-shot-design` to fill them.
6. **One Seedance prompt per clip.** Write each beat, or a run of adjacent
   short beats grouped into one natural-duration clip, for the selected Seedance model
   prompt that carries its manifest's shot plan (compose with `seedance-prompt`, and with `seedance-ugc-ads` for the
   mode texture). Bind only the product reference and approved elements. Keep
   every clip text-free; supers, prices and the CTA card are finishing layers
   (`html-graphic-render` overlays).
7. **Review and submit, only when authorized.** Default mode uses inline
   preflight; strict or explicitly required review uses the applicable
   `prompt-review` checks with actual evidence. Prepare
   and register each request with `prepare_request.py --register`, then
   submit every new retained native 2.5 generation with explicit `resolution: "480p"` and
   boolean `draft: true` in both review modes, review it, and select under the
   project's approval mode before native promotion. Resolve schema or transport
   conflicts without dropping the flag. Other models use verified operation
   preview mechanics followed by a separately registered, reviewed final request.
8. **Assemble** in Studio against the exact beat sheet spans and audio tails.
   Keep requested native sound, exact supplied masters or purposeful silence.
   Add only authorized overlays and sound layers. Measured drift may motivate
   an unselected repair; retiming, padding, trimming and regeneration all need
   scope and separate provenance rather than an automatic post workaround.

## Stage mapping

| Work | Stage | Exit evidence |
| --- | --- | --- |
| Reference intake, rights check, product card | `brief-development` | reference hash, product card, CTA |
| Beat sheet, product mapping and shot plan | `scene-breakdown` | `beat-sheet.md` with reference hash and every beat mapped or flagged; one `shot.md` per clip with its shot plan |
| Product reference | `canon-elements` | approved product reference with hash |
| Storyboard | `storyboard-visual-plan` | skip with a reason only when pending/review, out of scope, and prerequisites are complete; preserve completed/skipped decisions |
| Per-beat clips | `shot-generation` | reviewed prompts, registered requests, Studio frame per take |
| Assembly, delivery | `assembly-review`, `delivery` | as the production policy requires |

## Still required

Skipping stages never skips gates: rights and de-identification checks,
mode-appropriate preflight and required review, registry entries before any
paid submission, draft-first review, hash-bound selections, and the Studio
stage-exit checks all apply as in the full factory.
