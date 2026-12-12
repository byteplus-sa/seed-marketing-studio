# Seedance talking-head templates

Inputs: bind the selected portrait or sheet and any selected voice reference in the supported roles.
Use `generate_audio: true`,
`resolution: "480p"` with `draft: true` for the first take, `watermark: false`,
and `duration` from measured or language-aware speech timing, including onset
and final-word tail, within current tool limits. On hosted Seed MCP call
`seedance_create_task` directly after registration. Use `ark_job_submit`
only on a legacy connection offering it. Save the provider task ID immediately,
poll `gen_task_get` and promote the selected draft by `draft_task_id`.

These are optional framing recipes, not a default market or performance.
Resolve language, accent, setting, wardrobe, delivery, gestures and final
expression from the current campaign brief and approved talent. News pacing,
statistics, smiles and studio styling apply only when requested.

## A. Locked take for split-screen (ratio 1:1)

Choose the source crop and safe area from the actual destination layout.

```
[Character]
<Name> is the presenter in @Image 1. Preserve the visible face, hair and wardrobe details specified in the brief. One presenter is on camera throughout.

[Scene]
<Approved setting and backdrop>. <Approved visible microphone or accessories, if any>.

[Shot]
<Name> delivers <requested subject and performance> straight to camera in one continuous take, in a centered medium close-up. Use <brief-selected gestures tied to exact script words, with anatomical and frame sides>. Keep gestures inside the delivery crop and lips synchronized with the dialogue. After the last word, hold <brief-selected final expression and pose> to the end.

[Style and camera]
Soft frontal key light slightly above eye level with gentle falloff into the dark background, clean 50mm-equivalent look, neutral slightly cool studio grade with natural skin tones. Static locked-off medium close-up at eye level, no camera movement, no cuts.

[Audio]
Dialogue language: <requested language and accent>. <Name> says with <brief-selected delivery, emphasis and pauses>: {<full approved script>}
Close lavalier-mic studio voice over quiet room tone. A clean, text-free frame.
```

With a multi-view sheet, add a character instruction that its views depict
one presenter and that the scene has the requested background. With a selected
voice clip, add `[Audio reference]` and bind `@Audio 1` for timbre, accent
and pacing. The script supplies all spoken words.

## B. Vertical take with camera beats (ratio 9:16)

Use for remix edits that go full-screen on the presenter. Add a `[Timeline]`
with 4–5 timestamped beats covering the full duration: medium waist-up →
slow push-in to chest-up on the pivot line → ease back → hold for the closer.
Tie one gesture to one quoted word per beat, keep gestures inside the frame
edges, and end the last beat with a held pose. Add: "Single continuous take,
vertical framing, <Name> centered and facing the camera throughout." and
"Close lavalier-mic studio voice with quiet room tone. No background music."

## Notes

- Measure intended delivery in its language, including pauses, onset and final
  tail. Word counts are language-specific estimates, not permission to alter
  approved dialogue. Keep active gestures visible through the delivery crop.
- Adapt pronouns to the presenter; the templates use one example presenter.
- Wardrobe and accessories come from the selected visual reference, but the lav mic does not
  reliably appear from text alone. If it matters, QA it and say it twice
  (scene + subject).
- Resolve supported dimensions and Draft/promotion capabilities
  from the selected tool. Report available cost or unknown without blocking.
  Keep estimates separate from measured output and
  confirmed billing; do not reuse another production's timings or token counts.
