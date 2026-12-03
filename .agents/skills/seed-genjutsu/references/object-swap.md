# Object Swap

Follow the [entrypoint](../SKILL.md) scope. This guide prepares a prompt
package; only explicitly authorized production continues to
[execution](execution.md). Source preservation is an acceptance target, not
a pixel-perfect or exact-timing guarantee.

Object Swap changes **one named element** in existing footage and keeps the
rest of the shot as filmed. `@Video 1` is the sole editing master; one or more
reference images define only the target's appearance.

For character-class swaps, load [scene-image preparation](scene-image.md):
default-on, explicit off wins. Enabled uses an approved individual character
view and an actual source frame with measured timestamp/hash lineage for
Seedream 5.5, then binds the selected generated scene to appearance only.
Announce necessary preparation when existing production scope covers it;
honor explicit no-image limits, image pins and both capability gates.
This is not authorization, a mask workflow or an editing-master replacement.
Other classes/modes remain unchanged.

## Boundary

| Need | Skill | What survives from the source |
| --- | --- | --- |
| Replace one character, outfit, product, prop, object or the location | this mode | Preservation target outside the swapped element |
| New cast and world doing the same performance | [motion-recast guide](motion-recast.md) | Motion, camera and timing only |
| Same shot redrawn in a new visual medium | [restyle guide](restyle.md) | Content, layout, motion and camera; the look changes |
| Added creature, effect, weather, relight, or a background rebuild that relights the subjects | [vfx-edit guide](vfx-edit.md) | Everything except the edit |

Swap one element class per request. Two unrelated changes run as two sequential
swaps with inspection between them. When most of the frame changes, the job is
a Motion Transfer.

A progressive or partial change inside one new shot (an outfit that changes
only on the part of the body that has crossed a line) is not an edit of kept
footage. It is a pure reference-to-video generation with the stages written by
timestamp and body part; compose with `seedance-pacing-presets`, which words
that pattern.

## Swap classes

| Class | Target reference | Typical scope |
| --- | --- | --- |
| Character | Approved individual view plus selected scene image by default; direct views when off | One person replaced; others kept |
| Outfit | Garment packshot, flat-lay or mannequin view | One garment on one person |
| Product | Official or authorized packshot | One product, including grip and labels |
| Prop or object | Prop sheet view | One object, including its path and contacts |
| Location | Location sheet or plate | Environment behind kept subjects |

## Input and output contract

Input:

- A source clip inspected per the
  [video-to-video inputs contract](../../../contracts/video-to-video-inputs.md):
  duration, frame rate, ratio, audio streams, cuts, SHA-256.
- The source with its audio preserved under the same contract.
- One approved target element with hashes. Use the selected character view or product reference per
  [element identification](../../../contracts/element-identification.md).
- An optional `subject_map.json` with `status: ready`.
- Character scene-image on: an actual source frame with measured timestamp,
  source/frame hashes and decoded lineage; pending slots are writing-only.
- Audio intent; native audio suffices unchanged, other routes need explicit scope.

Output: a swap prompt package with ordered `@Video 1`/`@Image N` bindings,
roles and hashes, the five-part contract facts, contact windows, the prompt,
parameters, the audio route, and the test-ladder rung.

## Hard rules

1. **State the five-part contract**: identification, object count, Timeline
   Inheritance, residual-original guard and preservation. Read
   [swap contract](swap-contract.md).
2. **Bind the character view** to identity and keep the source performance.
   Scene-image on binds the selected scene to scene appearance only. Target
   body proportions/clothing win over source anatomy; uniform scale preserves
   camera distance, placement and contact anchors without copying the silhouette.
3. **Preserve audio scope** per the [video-to-video contract](../../../contracts/video-to-video-inputs.md#audio-scope). Native audio is sufficient unchanged.
4. **Reference budget.** Use supported counts and retain selected product views.
   Enabled character order is identity @Image1, scene @Image2, then extra
   individual views at @Image3 onward. Count all images and verify the full
   simultaneous original-video combination before dependent assets.
   Explicit off keeps the existing direct-view recipe.
5. **No baked text.** A label printed on a product is part of the product;
   captions, taglines, CTAs and end cards are added in post.
6. **Test ladder**: follow the workspace draft policy with currently supported
   parameters. Propose a contact-window probe for a difficulty in the current
   source or result, with user approval for its selected span. Every new retained native 2.5
   generation uses explicit `resolution: "480p"` and boolean `draft: true` in
   both review modes. Resolve schema or transport conflicts without dropping
   the flag; promote only selected native Drafts. Re-check final audio and
   picture. Prior runs are not gates.

## Route and parameters

Seedance 2.5 edit, through `seedance_create_task`:

- `videos`: the source as `@Video 1`, first in order (see the
  [video-to-video inputs contract](../../../contracts/video-to-video-inputs.md)).
- `images`: supported appearance references in binding order; enabled character
  swaps use identity then selected scene then additional individual views.
- `omni_reference_task_type`: `edit`. Seedance 2.5 does not accept
  `edit_video`. Confirm the accepted value from current capability evidence for
  the case at hand.
- Preserve source ratio and duration; omit those parameters when the current
  edit schema locks them to the source.
- `generate_audio` follows brief intent and verified support, `watermark: false`,
  `resolution` per ladder rung.

Resolve the live tool schema and model ID before writing parameters.

Preserve the original source and its full timeline. Do not impose an 8n+1 trim,
whole-second rounding, padding or retiming without current capability evidence
and user approval for that specific adaptation. Explain any required change before
submission. Keep an approved adaptation as a separate derivative with source
span, source and derivative hashes, and timing/audio consequences recorded;
preserve independent audio tails unless explicitly changed. Measure returned
media rather than treating a frame-count recipe as a guarantee.

## Procedure

1. **Route check.** One element class changes; everything else is kept.
2. **Source intake.** Inspect and retain the source with its
   audio ([video-to-video inputs](../../../contracts/video-to-video-inputs.md)).
3. **Facts.** Copy descriptors, counts and contact windows from the subject map,
   or inspect the source and record them. Uncertain facts stay open questions.
4. **Target.** Confirm the approved element and hash. Resolve character on/off
   through [scene image](scene-image.md); reuse a matching selected scene or
   prepare its still stage within existing scope. No selected scene means the
   enabled video's slot remains pending, not silently omitted.
5. **Prompt.** Fill the class template in
   [swap templates](swap-templates.md).
6. **Package.** Prompt-only returns both enabled prompt blocks and pending scene
   slot. Production continues through this orchestrator's [execution](execution.md):
   inspect/select the still, rebind/review/register video, then full-source Draft.
   Analysis-only writes no transformation or image prompt.
7. **QA and audio.** Run [swap QA](swap-qa.md) on the output and
   check actual audio and sync. Audio edits require explicit scope.

The canonical 2.5 edit blocks and face-protection lines are in
[VFX edit](vfx-edit.md); use [source analysis](source-analysis.md) when needed.
`seedance-prompt` remains the separate general prompt capability.

## Submission boundary and failure behavior

The caller owns production authorization, request preflight, hash-bound prompt
review, the task registry and submission through [execution](execution.md).
Prompt-only mode never submits, polls or
deletes tasks. Unselected target views or open
contact-window questions remain open items in the package.

A provider rejection follows the rejection rule in the
[video-to-video inputs contract](../../../contracts/video-to-video-inputs.md#provider-rejections).
When a take fails QA, record the locked decisions, the one requested delta and
the observed failure, then change only one of wording, reference or route per
retry.

## Checklist

- [ ] One element class changes; recast and restyle requests routed elsewhere
- [ ] Source inspected and hashed
- [ ] Original timeline preserved; adaptations have current evidence, user
      approval and separate derivative records
- [ ] Source bound as `@Video 1`; audio preserved with capability-verified handling
- [ ] Original identified by observable descriptors and first appearance;
      hands named by anatomy and frame side ("her right hand, frame-left")
- [ ] Object count stated for the whole video and per cut when it changes
- [ ] Timeline Inheritance clause present
- [ ] Residual-original guard phrased positively
- [ ] Contact and occlusion windows listed with approximate times
- [ ] Preservation list names faces, accessories, hands, camera and lighting
- [ ] Selected character target bound to the intended image role
- [ ] Character scene-image choice resolved; enabled uses both capability
      gates, lineage, actual scene QA/selection and separate image registration
- [ ] Target reference states what to ignore in the image
- [ ] Reference count includes scene and additional views; full combination
      fits verified edit schema, with no board-origin input
- [ ] Audio scope recorded
- [ ] Ladder rung stated
