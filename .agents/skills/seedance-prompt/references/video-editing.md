# Video Editing

Focused reference for `seedance-prompt`. Read [the entrypoint](../SKILL.md) for
mode selection and caller responsibilities.

- [Video editing](#video-editing)

## Video editing

When editing, first define the source video as the **sole editing master**, then
specify edit target, scope, target material, and content to preserve. Preserve
the source's exact span, including fractional duration and audio tails; do not
round, trim, pad or retime it. Actual output fidelity needs inspection, not a
provider tolerance used to relax a source lock. Verify input compatibility and
ratio/duration controls for the exact model, operation and destination.

Use the workspace video-to-video input contract. Outside an explicit audio edit, native audio is sufficient unchanged.
Preserve source sound with verified support; no mandatory mute, extraction or mux.
This leaf does not mute, upload or probe a source. Preserve denied probes and
words-only scope; unknown support stays unresolved. The caller may compose
specialized `seed-genjutsu` object-swap, motion-recast or restyle modes
direction when applicable; this leaf does not load them.

For character-class swaps, the caller uses default-on
[scene-image preparation](../../seed-genjutsu/references/scene-image.md):
explicit off wins. Enabled assigns original @Video1 sole motion/camera/timeline
authority, approved individual @Image1 identity/anatomy/clothing and selected
generated @Image2 scene appearance only; extra views follow @Image2 and count
together. No first_frame/mask/master substitution or board-origin references.
Prompt-only returns two blocks/pending scene, analysis no image prompt.
The orchestrator owns supported two-stage precheck, necessary preparation within
existing authorization, scene registration/persistence/QA/selection and video
rebinding before Draft. This leaf never starts an image stage, changes a pin,
omits the enabled scene or adds per-stage approval. Other swap classes/VFX unchanged.

Restyle/motion-transfer callers use default-on frame-first
[visual preparation](../../seed-genjutsu/references/visual-reference.md).
Absent choice is on; explicit off, words-only/no-image-generation wins, not
missing supplied images. Actual full frame Image1 and optional supplied Image2+
with declared roles feed Seedream 5.5; video uses original Video1, supplied
Image1..N, selected generated ImageN+1 (Image1 if none), never raw frame.
The caller prechecks both complete combinations including frame-only synthesis,
registers/persists/QA/selects the still, then rebinds/reviews/registers video.
Prompt-only returns two prompts with pending still; analysis no image prompt.
This leaf writes only requested video wording, never starts the prep stage.
The original owns motion/camera/timing; restyle keeps people/place/layout,
style refs only medium; recast maps targets explicitly with target anatomy/
wardrobe over donor, contacts coherent and no replaced donor identity/scenery.
Retain independent marketing gates, model pins, no-image limits and native audio.

### General editing pattern

```
[Edit Goal]
Edit @Video 1. Within <the entire video or a specific time range>,
<add, remove, replace, or adjust> <visual object, region, or audio category>.

[Source Video Role]
@Video 1 is the sole editing master. It defines <characters, scene, actions, composition,
camera movement, occlusion relationships, audio, and event order>.

[Target Material Role]
@Image 1 or @Audio 1 defines <specified attributes of the target object or sound>.

[Edit Scope]
Modify only <object, region, time range, or audio category>.

[Content to Preserve]
Keep <visual content, motion, audio, and timing relationships that must not change> from @Video 1.
```

### Subject replacement with Timeline Inheritance

The target object **inherits every appearance, motion, occlusion, and exit** of
the original object, including timing, duration, path, and speed changes.

```
[Edit Goal]
Edit @Video 1. Change only <original object> to <target object>.

[Source Video Role]
@Video 1 is the sole editing master. It defines the original scene, camera position, camera
movement, motion path, occlusion relationships, and event order.

[Target Reference Role]
@Image 1 defines <target object>'s <appearance, structure, or material>. Do not use <irrelevant
background, people, or composition>.

[Edit Scope]
Modify only <specific object and area>. The entire video contains <number> target object(s).
Do not modify <content to preserve>.

[Timeline Inheritance]
<Target object> inherits every appearance, motion, occlusion, and exit of <original object>,
including timing, duration, path, and speed changes.
Except for the object or area explicitly modified above, keep all other people, props, scene
content, camera movements, cuts, and event order from @Video 1 unchanged.
```

### Background replacement

Swap the background while preserving the subject's silhouette, identity, motion,
and occlusion relationships.

```
[Edit Goal]
Edit @Video 1. Replace only <original background area> with <target environment> from @Image 1.

[Source Video Role]
@Video 1 is the sole editing master. It defines the people, foreground objects, actions,
composition, camera movement, and event order.

[Target Reference Role]
@Image 1 defines only <target environment>'s spatial layout, materials, depth of field, ambient
color, and lighting direction. Do not use the people or foreground objects in the image.

[Edit Scope]
Modify only <background outside the subject's silhouette>. Do not modify <subject identity, facial
features, hairstyle, clothing, expression, position, size, or motion>.

[Timeline Inheritance]
Keep the character actions and occlusion relationships from @Video 1. Except for the modified
area, keep all other content from @Video 1 unchanged.
```

### Audio editing

When the selected operation supports audio edits, specify dialogue, language,
voice, background music or sound effects **separately** from visuals. These
patterns express intent, not a guarantee of language support or isolated editing.

```
Edit @Video 1. Remove only the original background music. Keep the character dialogue, lip sync,
ambience, and action sound effects; preserve the visuals, camera treatment, and editing rhythm
from @Video 1.

Edit @Video 1. Change <Presenter>'s spoken language to natural American English while preserving
the dialogue content and speaking times. Keep all other character voices, background music,
ambience, and visuals from @Video 1.
```

For the full language-swap pattern (English ⇄ Chinese/Japanese, re-lip-sync with
visuals locked), see the "Language swap / audio edit (re-lip-sync)" subsection
of `seed-genjutsu` (vfx-edit).
