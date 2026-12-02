# Shot plan format

Use this optional record for a selected coverage plan. For an ordinary shot, the brief, source locks and expected event can go directly into its prompt.

## Where the plan lives

When a coverage plan was selected, store it with the scene so the prompt author and reviewer share the same direction.

| Location | Contents |
| --- | --- |
| `scene.md` `## Shot plan` | The `shot_plan` record for the scene |
| `shot.md` | The slice of the plan that this clip's prompt carries, beside the prompt snapshot |
| `project.md` `directorial_axes` or `locked` | The confirmed project-wide camera, lens, lighting and pacing stance the plan must carry |

In chat-only or prompt-only work, return the record without creating files. When
project files are in scope, save the plan in the scene file; Studio's `status`
does not read scene files, so reopen `scene-breakdown` and re-run prompt-review
when the plan changes (pre-Studio canvas: add the scene file to the
`scene-breakdown` stage sources so a changed plan fails the freshness check).
Mark the plan `draft` until
the scene's locations are approved, then revalidate it before shot generation.

## The plan record

Keep only fields that communicate a selected decision. Intentional stillness can be the full treatment. For instance, when a coverage brief calls for one fixed two-shot, the relevant record might read:

```yaml
shot_plan:
  scene: scene-02
  status: draft
  shots:
    - id: s02_sh010
      framing: fixed two-shot showing both hands and the returned object
      job: see the handoff and the recipient's pause before accepting it
```

For a camera move, describe its start, end and subject. For a focus pull, identify the starting and ending sharp planes, preserve the requested camera path and verify the focus change in playback. For changing light, give the source, trigger and action it must reveal. Use a timing or performance beat ID when it affects the handoff. Keep existing energy labels, axis overrides, `static_reason` or source metadata when carrying a prior plan forward.

## Sequences in a long spot

Separate internal shot changes from authorized provider sources. Within one permitted generation, all internal shots belong to that source. More source operations require authorization. Keep exact copy, claims, disclosures, product identity, dialogue and source timing. Verify in-clip cuts by watching the result.

## Carrying the plan into the prompt

Include selected directions and reference bindings where they apply. When a planned fact conflicts with a lock or exceeds supported control, return that specific conflict. Compare the visible or audible outcome with the brief after playback.
