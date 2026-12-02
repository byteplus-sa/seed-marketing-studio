# Shot Staging

Focused reference for `seedance-prompt`. Read [the entrypoint](../SKILL.md) for
mode selection and caller responsibilities.

- [Shots or stages](#shots-or-stages)
- [Building a spot from sequences](#building-a-spot-from-sequences)
- [Per-shot template](#per-shot-template)
- [Carrying a shot plan](#carrying-a-shot-plan)
- [Dialogue inside shots](#dialogue-inside-shots)
- [Examples](#examples)
- [Checks](#checks)

## Shots or stages

Group cuts by shot and continuous action by stage when useful (see [Scene staging](scene-action.md#scene-staging)). A shot can contain ordered actions, reveals or a sustained state. Describe the event and carry any requested camera path or hold.

## Building a spot from sequences

Choose coverage from the approved premise, readable beats, source count and
budget. A held setup can sustain attention; more cuts do not create a premise.
If a long pass overloads the action, shorter sequences are an optional repair:

- Preserve a single take, equal durations or repeated framing when those serve intent.
  Additional paid clips require authorization.
- About 0.8 s per shot and about 7 shots per clip are provisional generation
  heuristics, not provider limits or guaranteed merge/drop thresholds. Preserve
  requested rhythm and source timing without automatic retiming or shot removal.
  Offer assembly for precise cuts or omitted action; return genuine feasibility
  conflicts rather than silently changing locks.

Presets refine timing and holds; they do not create energy on their own.

## Per-shot template

State the subjects, shared scene and brief-derived treatment once, then one
line per shot. Scope look transitions to their intended shots or intervals;
preserve locked palettes and unchanged looks.

For each cut, describe what viewers should perceive. Include size, angle,
camera movement, lens or lighting when the brief or selected plan calls for them.
See [Camera language](audio-performance-camera.md#camera-language).

- One or two camera moves is a planning heuristic, not a cap on coherent
   requested choreography. Preserve endpoints, compatible simultaneous
   components and ordered phases; check readability and flag incompatible
   directions. Assess shot density separately using the provisional guidance
   above, not a shot-count cap or minimum shot length.
- Preserve lighting continuity when a source or cue is specified.
- Describe an action once, in the shot where it happens. Do not repeat it in the
   shared opening.
- A cut resets relationships. Restate the invariants that matter in each shot:
   head count, screen direction, prop ownership and wardrobe. Bind each reference
   once in the opening and name the subject in the shot lines.
- Time ranges are consecutive and non-overlapping and are a time budget, not
   frame-accurate cut points. Use bare ranges inside the shot line parentheses.
- Keep generation parameters (duration, resolution, aspect ratio) out of the
   prompt.

## Carrying a shot plan

When a shot plan exists for the scene, copy each shot's size, angle, move and
light facts into its shot line without softening them. If the prompt cannot hold
a planned fact, report the conflict to the plan owner instead of dropping it. A
confirmed project axis appears in the shot lines or carries a scene override.
Storyboard grids and blockout images are planning aids; the plan's facts go in
the prompt text.

An ordinary shot can proceed directly from its brief and approved inputs.

## Dialogue inside shots

Place a spoken line inside the shot that frames the speaker, and budget it
(`dialogue.speech_budget`). The following are provisional planning allowances,
not universal timing limits; measured or native-language-informed delivery
determines fit:

- Initially allow 0.5-1.5 s for speech onset after the shot or cue begins,
  accounting for any pre-line action; verify the actual delivery rather than
  excluding speech after a busy beat.
- About 2.2 words per second is an English planning estimate, not a universal
  gate. Budget measured delivery or a native-language-informed read, including
  pauses, onset and tail; without delivery evidence, timing is provisional.
- Initially allow about 0.4 s of tail after the last line, then verify the
  intended ending in playback. Judge closing beats by readability of words,
  action and response, not a state-change count. Simplifying a crowded ending
  is an optional repair for demonstrated failure within source locks, not a
  reason to drop approved actions or insert holds by default.
- Opening hook words are short and transcribe cleanly; a mumbled first word
  costs the hook.
- Trimming the clip head in assembly does not lengthen the tail; fix timing in
  the prompt, before the draft. Preserve requested language and locked words;
  propose a longer shot or split before an authorized wording revision.

Choose actor intensity, camera energy and edit rhythm separately. Dialogue can
remain kinetic or quiet; assess readability of words, required lip-sync,
speaker attribution and listener responses at the planned framing and speed.
Repair demonstrated masking or occlusion without imposing a speech-wide energy
ceiling. For non-English or multilingual lines,
compose with the dialogue partner skill for the delivery direction.

## Examples

### Four-shot kitchen beat

```text
@Image 1 defines the mother, @Image 2 the visiting aunt and @Image 3 her
seven-year-old son; each appears once. @Image 4 defines the kitchen: window and
stove at screen-left when facing the front door, table at center-right, front
door at screen-right. The room has two light sources: low late-afternoon sun
through the window, and daylight from outside once the door opens.
The visuals feature a natural warm grade with soft contrast.

Shot 1 (0-3 s): wide shot, high angle; slow crane down from ceiling height to
table height, left to right. The mother crosses the kitchen to the front door.
Light: the window sun from camera-left, long soft shadows across the table.
Shot 2 (3-5.5 s): medium close-up, eye level; slow push-in on the door handle,
ending on the mother's right hand, frame-left, as she opens the door inward. Light: the same window
sun from camera-left, her face half in shade.
Shot 3 (5.5-9 s): close-up, low angle; static hold on the son leaning out from
behind the aunt's near leg to tap the door frame once with his fingertips.
Light: contre-jour from the open door behind him, a warm halo on his hair, his
face kept readable by window fill.
Shot 4 (9-12 s): medium shot, eye level; slow drift right as the mother glances
once at the four-place table, turns back and smiles, the aunt answering with an
easy smile. Light: the window sun from camera-left with a warm rim from the open
door.

Audio includes a door latch, one light tap on wood and quiet kitchen ambience.
```

### One continuous take

```text
One-take shot with no cuts. The camera starts at a medium wide on the courier
at the street door while the doorman waves her in, tracks beside her through the
lobby at walking pace, and ends on a close-up of her hand pressing the lift
button. Light: street daylight at the door, cooler lobby fill at the end.
```

## Checks

Before submitting a cutting clip, confirm:

1. Every shot line carries size, angle, a move or a recorded static hold, and a
   light fact from a declared source, matching the shot plan.
2. The shot count and lengths preserve requested rhythm and fit the duration;
   return genuine conflicts, not a count-based rejection. A single shot across
   a long clip is a recorded one-take or hold choice.
3. Every spoken line fits inside its shot with the speech budget above.
4. No shot stacks competing moves.
