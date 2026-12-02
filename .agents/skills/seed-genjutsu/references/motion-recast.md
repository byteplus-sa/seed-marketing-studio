# Motion Recast

Follow the [entrypoint](../SKILL.md) scope. This guide prepares the prompt
package; only explicitly authorized production continues to
[execution](execution.md). Motion and timing correspondence require actual
output inspection, not a guarantee from prompt wording.

Use default-on [visual preparation](visual-reference.md): actual full source
frame Image1, optional supplied Image2+ with declared identity/scene/style
roles, then Seedream 5.5. Original video remains motion/camera/timing authority;
downstream supplied refs Image1..N precede selected still ImageN+1 (Image1 if
none). Explicit off, words-only or no-image-generation wins; no upload is not
an opt-out. Precheck both complete operations, including frame-only synthesis,
before dependent assets. Prompt-only returns two prompts/pending still;
analysis no image prompt. Character scene-image order does not apply here.

Motion Transfer rebuilds everything a viewer sees and keeps only how it moves.
The source clip supplies body motion, pose sequence, screen positions, camera
path, framing changes, hard cuts and timing. Selected supplied refs and the
approved brief supply the new cast, wardrobe, products, location and style.
No supplied images is valid when the approved brief unambiguously defines the
targets; do not invent ambiguous identity, anatomy, wardrobe, canon or brand facts.

## Boundary

| Need | Skill | Source pixels |
| --- | --- | --- |
| Rebuild cast, world and look around the same performance | this skill | Discarded; only motion and timing survive |
| Replace one character, outfit, product, prop or location | [object-swap guide](object-swap.md) | Preserved outside the swapped element |
| Redraw the same cast and place in a new medium | [restyle guide](restyle.md) | Content kept; rendering replaced |
| Add effects, weather or relight | [vfx-edit guide](vfx-edit.md) | Preserved outside the edit scope |

If the user wants to keep the original people, faces or location and change
only one thing, route to Object Swap. If they want the same people in a new
medium, route to Restyle. If they want new people in a new place doing exactly
what the source people did, stay here.

## Input and output contract

Input:

- A source clip inspected per the
  [video-to-video inputs contract](../../../contracts/video-to-video-inputs.md)
  (duration, fps, aspect ratio, audio presence, cuts, SHA-256), retaining its source audio.
- Either a `subject_map.json` from a separate subject-mapping step, or the
  agent's own inspection of the source (see
  [multi-subject mapping](multi-subject-mapping.md)). Use a subject
  map only when its `status` is `ready`; open ambiguities block prompt writing.
- Approved target brief and any supplied selected elements with hashes and
  declared roles. Use selected views/sheets or authorized downloads only when
  supplied or needed; missing imagery alone does not require sheet creation.
- The requested style (a named preset or free text) and audio intent.

Output: a recast prompt package containing the ordered `@Video`/`@Image`
bindings with roles and hashes, the disposition table for every source subject,
the prompt text, the selected route and parameters, the reference-count check,
the supported audio route and the test-ladder rung it targets.

## Source timing

Preserve the full measured source: fractional duration, frame count, fps,
decoded timestamps, cuts, playback speed, the final word and audio tails.
Use the selected source unchanged unless a specific derivative is approved;
preserve the original picture and sound. Native audio is sufficient unchanged.

Missing or malformed timing measurements stop an execution-ready package.
Never guess duration, round a supplied value, or invent inspection evidence;
return an unresolved handoff requesting valid measurements.

A timing adaptation requires a specific current provider requirement for the
selected model, operation and transport, plus explicit derivative adaptation
approval from the user after explaining alternatives and timing/audio effects.
`approve_for_me` does not supply that approval. Empirical stability advice,
prior-run tolerances and creative selection do not establish a requirement.

Denied or missing adaptation approval leaves the original unchanged: no
derivative is prepared and no incompatible request is recommended for
submission. Offer unselected source-preserving alternatives or a handoff.

For an approved derivative, record source SHA-256, derivative SHA-256, the
exact window, command, timing delta and audio consequences. Keep source and
derivative measurements separate; any requested audio derivative uses its
approved span. Never overwrite the original or extend the approved scope.

No automatic 8n+1 frame recipe or whole-second rounding is permitted. Do not
trim, pad or retime to satisfy a preferred length. Check current input limits;
a suggested split is not an approved split.

These timing rules govern referenced recipes: examples, repair suggestions
and old ladders do not authorize adaptations or extra probes. If a reference
conflicts, preserve the full measured timeline and the approval gates above.

An output mismatch remains unresolved after measuring picture, saved audio,
timestamps, cut boundaries and playback speed and inspecting opening/ending
sync. Never hide it with `-shortest`, padding or truncation. Retain the masters,
report lost frames, the final word or sound tails, and obtain the same
requirement evidence and specific approval before a corrective adaptation.

An optional partial probe is a needs-based proposal for a bounded uncertainty,
requiring explicit approval of its window and additional generation scope.
It is not delivery and never changes the full source target. Record its span
and hashes separately; a passing probe cannot replace the full-duration native
Draft or approve untested opening/ending content.

Every new retained native 2.5 generation uses explicit `resolution: "480p"` and boolean
`draft: true` in every review mode, including an approved probe. Missing native
Draft controls stop the package until capability or transport conflicts are
resolved; never drop `draft` or substitute plain 480p. Review and select the
full-duration native Draft before supported promotion by `draft_task_id`.

## Hard rules

1. **Every visible source subject gets a disposition**: mapped to a selected target,
   removed, or kept as a background extra. Never write "replace everyone" or
   any wording that leaves the model to guess who becomes whom.
2. **References come only from approved elements or supplied selected inputs**
   with current SHA-256. Keep views unchanged; a text-defined target must be
   approved and unambiguous. The visual still is not canon or motion authority.
3. **Bind character views in request order.** Use the provider's supported image
   reference role for each selected subject. Brands and products follow
   [element identification](../../../contracts/element-identification.md).
4. **Rejections are diagnosed, not routed around**, per the contract's
   [rejection rule](../../../contracts/video-to-video-inputs.md#provider-rejections).
5. **Verify the full reference budget**: include every supplied image and the
   generated still. Historical 1–8 subject/1–5 edit-image recommendations are
   heuristics, not current hard limits or evidence for this combination.
   Current model/operation/transport/schema evidence owns limits; any split
   needs scope approval, never automatic trimming or dropped references.
6. **No baked text.** Keep generated footage free of captions, taglines, CTAs,
   end cards and legible signage copy; add text in post.
7. **Preserve audio scope.** Native generated audio is sufficient unchanged;
   no mandatory mute, extraction or post mux. Verify operation support in
   [audio and lip-sync](audio-and-lipsync.md).
8. **Native Draft first**: use the full measured source span, then native
   promotion of the selected full-duration Draft. An extra key-beat probe is
   optional, needs-based and explicitly approved; it does not replace
   full-duration QA or authorize shortening delivery. Every new
   2.5 generation sets explicit `resolution: "480p"` and boolean `draft: true`
   in both modes. Resolve schema or transport conflicts without dropping the
   flag. Each rung is a separate reviewed request.
9. **Target anatomy and wardrobe beat donor silhouette.** Preserve overall
   camera distance, placement, motion intent, contacts and occlusions while
   adapting joints and outline to the target. Never deform anatomy to match
   donor proportions. Replaced identities, accessories and scenery never leak
   back; explicit source-outfit locks apply only to the named mapped subject.

## Mode selection

The default route binds supplied targets then the selected generated still as
images and the original source as a motion reference. Explicit off uses direct
supplied refs or the approved text-defined targets. Evaluate multi-subject, location-image and moving-camera
cases in the full-duration native Draft and record the result. Do not infer
route verification from another run or require an extra partial probe.

- **Default route: multimodal R2V.** Bind the source as
  `@Video 1` with role `reference_video`, stated as a motion-only reference.
  Bind targets as `reference_image`. Set `omni_reference_task_type` to `auto`,
  `ratio` to the source ratio and preserve native audio when supported. Set `duration`
  to the full measured fractional source length only when the selected
  operation and transport accept it. Unsupported or unknown fractional
  duration support leaves an unresolved handoff, not a rounded request.
  Offer an unselected source-preserving edit route or a specifically approved
  derivative after checking current requirements; never silently switch routes.
  Measure returned picture and audio; mux only for an explicit attachment request.
- **Alternative plan B: full-frame edit.** If the output keeps the source's
  replaced people, clothing or location, propose the edit task type the live tool
  accepts for Seedance 2.5 and write the edit variant in
  [recast grammar](recast-grammar.md#plan-b-full-frame-edit-variant).
  Its scope sentence names the approved replacements and per-subject mapping,
  not changes to kept elements. A route change requires selection and fresh
  complete prechecks/reviews. Edit locks and limits require current evidence.
- An explicit `reference` task type is a needs-based alternative only when
  recorded capability evidence confirms it and the caller authorizes that
  additional test. Do not mandate a second test before plan B.

Resolve the live tool's accepted parameters and model ID before writing
parameters; do not assume a `seed` parameter exists. Check the extension operation’s input support before extending a recast take.

## Procedure and reference loading

1. **Route check.** Confirm the request is a recast, not a region edit.
2. **Gates and intake.** Measure source timing and keep
   the full-span source with its audio without tail loss.
   Any adaptation follows [Source timing](#source-timing).
3. **Source analysis.** Load the subject map, or inspect the source yourself.
   Build the disposition table and per-cut presence.
   Read [multi-subject mapping](multi-subject-mapping.md).
4. **Reference budget and visual prep.** Count distinct subjects, all supplied
   views and the selected generated still per rule 5. When enabled, precheck
   both complete combinations before assets, then reuse or register/generate/
   persist/QA/select through the scoped adapter. Target anatomy/wardrobe wins;
   resolve contact conflicts and all mappings before image/video prompts.
5. **Prompt.** Assemble the template in
   [recast grammar](recast-grammar.md). Add guards from
   [guards and failures](guards-and-failures.md), a look from
   [style presets](style-presets.md), and the requested audio intent
   from [audio and lip-sync](audio-and-lipsync.md).
6. **Package.** Return bindings, dispositions, prompt, route, parameters and
   ladder rung; on includes two prompt blocks with pending selected still in
   prompt-only. Production rebinds video only after actual still selection.
7. **QA after generation.** Apply the QA checks in
   [guards and failures](guards-and-failures.md), preserve the
   soundtrack without hiding timing mismatches, and run the lip-sync checks when
   someone speaks on screen. Inspect the full span, including final words,
   audio tails and cut boundaries, before selection or promotion.

Load only the references the request needs. A stylized medium such as
claymation or toy miniature may also use the `seedance-animation-styles`
recipes by name; the six-part formula and reference syntax stay with
`seedance-prompt`, preserving the selected exact model. A shared subject map
comes from [source analysis](source-analysis.md).
External capabilities are composition hints; same-bundle guides are internal
references, not sibling skills.

## Submission boundary and failure behavior

The caller owns production authorization, the exact request preflight, the
hash-bound prompt review, the task registry and submission through
[execution](execution.md). Prompt-only mode returns a package and never
submits, polls or deletes tasks. Missing gates,
unapproved references, unresolved subject-map ambiguities or an unconfirmed
route remain open items in the package; a draft or technical success does not
establish approval. A provider rejection is evidence to diagnose (rule 4).

When the output fails QA, record the locked decisions, the one requested delta
and the observed failure, then change only one of prompt wording, reference
bundle or route per retry.

## Checklist

- [ ] Request is a recast; single-element swaps and same-cast restyles routed
      to [object-swap guide](object-swap.md) and [restyle guide](restyle.md)
- [ ] Full fractional source timing inspected: duration, fps, frame count,
      timestamps, ratio, audio, cuts, SHA-256; final word and tails kept
- [ ] Any timing derivative has current requirement evidence, explicit user
      adaptation approval, separate span/hashes, timing delta and audio effects
- [ ] Source bound as `@Video 1`; audio preserved with capability-verified handling
- [ ] Each character reference has a selected view and role
- [ ] Subject map ambiguities resolved, or own inspection covers every cut
- [ ] Every visible source subject and swappable object has a disposition
- [ ] Each mapped subject has an observable descriptor (position, clothing, action)
- [ ] References approved, hashed, ordered and bound in supported roles
- [ ] Full combination verified with supplied refs plus selected still when on;
      off/words-only/no-image-generation honored without an image stage
- [ ] Motion Authority names what `@Video 1` supplies and excludes its appearance
- [ ] Guards: exact people count, wardrobe only from references, residual originals
- [ ] Style block present; no overlay text, captions or legible signage requested
- [ ] Audio scope recorded, with lip-sync QA when someone speaks on screen
- [ ] Full-duration native Draft first; any extra partial probe is optional
      and explicitly approved, recorded separately and not delivery
- [ ] Picture/audio timing measured; no automatic padding, truncation or `-shortest`
