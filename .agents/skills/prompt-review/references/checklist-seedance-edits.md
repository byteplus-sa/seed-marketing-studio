# Seedance Edits Checklist

Edit, object swap, recast and restyle checks for Seedance 2.5 video-to-video
work, plus the shared video-to-video input items. Apply the universal items in
[the index](review-checklists.md#universal--all-prompts) first.

## Seedance 2.5 edit (video-to-video)

Source skills: `seedance-prompt` (editing) + `seed-genjutsu` (vfx-edit) (2.5 section).

Apply the universal items first, then this section. Mark N/A any item
whose feature is absent (no references → skip material mapping).

### Editing task

1. `[Edit Goal] Edit @Video 1 …` present and one-sentence; submit with
   `omni_reference_task_type="edit"` (2.5 values: `auto | reference | edit |
   extend` — `edit_video` is 2.0-only and is rejected).
2. `[Source Video Role]` declares `@Video 1` as the sole editing master and
   lists what it defines (subjects, scene, actions, camera, event order).
3. `[Target Material Role]` (or `[Target Reference Role]` in an object swap)
   present iff references are used: each `@Image N` mapped to one target, and
   the image's unowned content excluded ("Do not use its background/people").
   Exempt what the target class owns: a character reference owns its person, a
   location reference owns its background. Single-person sheets directed to
   use the close-up panel only on the direct-view route. Enabled character
   scene preparation requires an approved individual view, not a sheet/grid.
4. `[Edit Scope]` states what changes and, for what must not change, a positive
   "exactly one <subject> — never a second or duplicated copy" guard.
5. `[Content to Preserve]` lists identity/motion/timing/camera/lighting to keep.

### Preservation locks (only where MUST PRESERVE says so)

6. Quantity: "Exactly one <subject> in frame — never a second or duplicated copy."
7. Non-reaction (when the subject must not react): "…facial expression, gaze,
   and gestures remain exactly as in @Video 1; only <the changed thing>
   re-animates."
8. Grounding: "…naturally grounded — no cut-out edge, no halo; rim light
   matches the key direction."
9. Face protection (any preserved face): "real human skin with pores and
   catchlights — never waxy, smoothed, or warped."

### Audio / lip-sync

10. New dialogue in `{}` with language + regional variety + delivery style +
    speaker; lips directed to the NEW words. CJK punctuation: `……` not `——`.
11. Same-content contract (language swap): target `{}` line is the source line
    translated, no paraphrase/omission.
12. Audio matches the brief and verified operation support; native sound is
    sufficient unchanged. SFX in `<>`, music in `()` when applicable.

### Camera (only when the edit intentionally re-stages the camera)

13. Preserve coherent requested choreography when re-staging is intentional.
    One or two moves is a planning heuristic, not a cap; check readability,
    endpoints and incompatible simultaneous directions, not count alone.
    Use semantic cues and add numeric timing only for requested or critical
    synchronization. Expand uncommon terms (orbit: direction + parallax).
    Apply the camera-direction item of the [Seedance 2.5 checklist](checklist-seedance-25.md#shot-plan-and-structure).
14. Camera-move items are N/A when the edit must preserve the source camera.

### Change contract

15. Flag only breakage of MUST PRESERVE or a quality defect in the change
    description — never an item the user explicitly asked to change.

### Object swap (only when one named element is replaced)

Source skill: `seed-genjutsu` (object-swap). Apply audio items only to requested
audio changes. A visual swap does not require silence or post sound.

16. **Residual original (`swap.residual_original`).** The original object is
    identified by observable descriptors (position, colour, material, who holds
    or wears it) and a positive guard states that it is fully replaced in every
    frame and only the target appears. A missing guard or a vague original
    ("the product") is a MAJOR finding.

17. **Count and Timeline Inheritance (`swap.timeline_inheritance`).** The prompt
    states the target count for the entire video (and per cut when it changes)
    and a `[Timeline Inheritance]` clause: the target inherits every
    appearance, motion, occlusion and exit of the original, including timing,
    duration, path and speed changes. Missing either is MAJOR.

18. **Contact and preservation.** Each grip, mouth contact, occlusion and
    set-down window is listed with its approximate time; hands, faces,
    accessories and mouth movement stay under `[Content to Preserve]`. Swapping
    several people or the whole cast belongs to the recast section below.

19. **Video-to-video inputs.** Apply the shared items under
    [Video-to-video inputs](#video-to-video-inputs-swap-recast-restyle).

For character-class swaps, apply [scene-image guidance](../../seed-genjutsu/references/scene-image.md)
only when enabled (default-on; explicit off wins). Strict review checks both
prompt blocks against exact stage bindings and current capabilities:
Image1 approved individual character, Image2 actual frame with timestamp/hash
lineage; downstream original @Video1 sole motion/camera/timeline authority,
@Image1 identity and @Image2 selected generated scene appearance only.
Count the scene and extra views after @Image2 together with every input.
Target anatomy/clothing wins; uniform overall scale preserves placement/contact
anchors without copying the silhouette or forcing identical joint/outline.
Check source-ratio opaque 2K-scale intent through supported tool settings only,
explicit image-pin conflict resolution, no board-origin inputs and no
first_frame/mask/master substitution. Missing scene/capability/lineage/selection
blocks execution, not provisional prompt-only writing; analysis has no image prompt.
Verify image registration/persistence/actual QA/selection before video rebind.
Existing production scope may cover preparation; do not demand extra per-stage
or financial approval. Honor no-image limits and marketing copy/claims.
Explicit off and non-character classes retain existing checks; this conditional
strict checklist is not a mandatory default-mode prompt-review report.

---

## Seedance 2.5 recast (motion transfer)

Source skill: `seed-genjutsu` (motion-recast).

For recast and restyle, apply the enabled
[visual-reference adapter](../../seed-genjutsu/references/visual-reference.md):
absent choice is on; explicit off, words-only/no-image-generation wins, never
missing supplied imagery. Check image order actual full-frame Image1 then
optional supplied Image2+ with declared roles; downstream supplied Image1..N
then selected generated ImageN+1 (Image1 if none), never the raw frame.
Verify both complete combinations before assets, including frame-only synthesis.
QA/selection and immutable mode/source/frame/brief/refs/roles/prompt/params/profile
lineage precede video rebind/registration and native Draft. Unknown support,
unavailable model, failed or unselected still remains pending without downgrade.
Do not hash the still's mutable selecting manifest as its own upstream input.
Changed bindings invalidate reviews/requests/promotion. Still never supplies
first_frame/master/mask/motion authority; original video owns camera/timing.
Recast target anatomy/wardrobe beats donor silhouette with coherent contacts;
no replaced donor identity/scenery. Restyle style refs supply only medium and
keep same people/place/layout. Keep explicit pins, marketing approvals, access
and preferences independent; this strict section is not a default review mandate.

Apply the universal items and the [Seedance 2.5 reference items](checklist-seedance-25.md#references)
first, then this section. A recast keeps the source clip's motion, camera path,
framing changes, cuts and timing, and rebuilds cast, wardrobe, product,
location and style from references. Mark N/A any item whose feature is absent
and record why.

### Motion authority

1. **Motion excludes appearance (`recast.motion_authority`).** The prompt limits
   `@Video 1` to motion, pose sequence, screen positions, camera path, framing,
   cuts and timing, and assigns faces, hair, wardrobe, products, location,
   palette and style to the references. A motion video with no appearance
   exclusion reproduces the source look; that is CRITICAL. The operation and
   task type match the recorded mode decision and capability evidence
   (`model.supported_mode`).

2. **Inherit, don't restate.** Only the inherited attributes are named; the
   prompt does not re-describe every source action, which conflicts with the
   motion video (Seedance 2.5 video reference inheritance).

### Subjects and mapping

3. **Every subject has a disposition (`recast.subject_disposition`).** Each
   visible source subject is listed exactly once as mapped (to a selected
   reference or an approved text-defined target when no supplied image exists),
   removed, or background extra, and the list agrees with the source
   inspection or subject map per cut. An unlisted subject, or an unresolved
   ambiguity carried into the prompt, is CRITICAL.

4. **Unambiguous mapping (`recast.mapping_unambiguous`).** Each mapped subject
   is identified by observable descriptors (screen position, clothing, action)
   and bound to its selected target ref or unambiguous approved brief target,
   e.g. "the person on the left in the red jacket → @Image 2".
   Blanket wording ("replace everyone", "the people", "@Images 1–4
   are the cast") or one reference serving two subjects is CRITICAL. Several
   views of one subject state that the output contains only one of them
   (`references.ordered_bindings`).

### Guards

5. **Accessory bleed and extra people (`recast.guards`).** Each target wears
   only the wardrobe and accessories in its reference; source glasses,
   jewellery, hats and bags are named where they must not carry over. The
   person count per cut is stated, background extras are given as a count or
   density, and no additional people appear. Missing either guard is MAJOR.

6. **Audio route (`recast.audio_route`).** The package preserves the requested
   sound and verifies operation support, with lip-sync QA when someone speaks.
   Native generated audio is sufficient unchanged. Silence, exact-master
   attachment, mixing and re-voicing require explicit scope; an unresolved
   capability or a contradictory route stays open, never defaults to muting.

7. **No overlay text.** No captions, taglines, CTAs, end cards or readable brand
   copy are requested (`video.text_free`). Source on-screen text has a stated
   disposition (removed or replaced by a plain surface); overlay copy is added
   in post.

### Limits and rights

8. **Reference counts.** Within hard limits (≤ 30 images, ≤ 10 videos, ≤ 10
   audio) and the recommended range: 1–8 image subjects and one motion video.
   Exceeding a hard limit is CRITICAL. More than eight mapped subjects, or
   references above the recommended range, is MAJOR unless the
   prompt records the trade-off; suggest splitting into shots and assembling.

9. **Video-to-video inputs.** Apply the shared items under
   [Video-to-video inputs](#video-to-video-inputs-swap-recast-restyle).

### Video-to-video inputs (swap, recast, restyle)

Shared by the object swap items, the recast section and the restyle section.
Policy: [video-to-video inputs](../../../contracts/video-to-video-inputs.md).

V1. **Source and audio scope.** `@Video 1` is the selected source with its hash.
    Existing audio is allowed with verified input support. Do not require
    muting, extraction, `generate_audio: false` or muxing for a visual edit.
    Exact-audio preservation is verified separately from native generation.

V2. **Reference roles (`v2v.virtual_portrait_identity` for library assets).**
    Use the direct image or video input accepted by the operation for the
    selected subject, including real people. Apply the library-asset rule only
    for an explicitly selected library asset. Verify its usable status and
    project, and record its source hash and ordered reference role.

V3. **Provider response.** Stop and report a rejected request. Preserve its
    input and request ID. Never modify or re-route the input to bypass the block.

---

## Seedance 2.5 restyle

Source skill: `seed-genjutsu` (restyle).

Apply the universal items, the [Seedance 2.5 reference items](checklist-seedance-25.md#references) and,
for the edit route, Seedance 2.5 edit items 1, 2, 4 and 5. Edit item 3 is
replaced by restyle item 3 (`[Style Reference Role]`, `[Identity Anchors]`);
edit item 9 is N/A because the photoreal face line contradicts drawn and
crafted styles (use it only for a capture look); edit items 10–12 apply only
where relevant to the requested audio scope (V1). A restyle keeps the source's subjects,
layout, actions, camera, cuts and timing and changes only the rendering
medium. Mark N/A any item whose feature is absent and record why.

1. **Content preserved (`restyle.content_preserved`).** The prompt pins the
   subject count, observable subject descriptors with identity cues, key props
   and set layout from the content inventory, and keeps poses, camera, cuts and
   timing with `@Video 1`. Introducing, removing or replacing a subject is
   CRITICAL; that request belongs to Object Swap or Motion Transfer.

2. **Medium lock.** One style applies to people, props, set, sky and effects,
   and nothing is left photographic unless the style is a capture look. A
   partial or conflicting style block is MAJOR.

3. **Style-only reference (`restyle.style_reference_only`).** Each style image
   supplies only medium, palette, line, texture and light quality and excludes
   its subjects, layout and characters. A style image without that exclusion
   is MAJOR. Studio, artist or franchise names, or frames from copyrighted
   productions, are CRITICAL.

4. **Identity anchors.** Use a selected reference in a supported role, match its look to the target
   medium, and map it to the source subject by observable descriptor.
   A photoreal anchor under a drawn or crafted style is MAJOR.

5. **Cadence and text.** Stepped styles state that beat poses still land.
   Source text surfaces become abstract shapes; no lettering is requested.

6. **Route and limits.** The operation matches the recorded route decision and
   current capability evidence (`model.supported_mode`); an unverified route
   stays provisional and execution feasibility unresolved. A denied probe
   stays absent. A probe or source derivative needs explicit authorization
   for its span and consequences; strict review grants no generation scope.
   Preserve exact fractional source duration, cuts, ratio and the independent
   audio tail. Unsupported values block execution, never authorize rounding,
   trimming, padding or retiming. Verify reference limits for the selected
   operation and omit absent image roles. Exact legacy native Draft policy
   still applies to authorized full-source requests.

7. **Same place.** A restyle keeps the source's place: the background is
   redrawn in the requested medium through words-only surface descriptions
   or an independently selected optional environment image of that place.
   Naming a different location (a city street becoming a seaside village) is
   MAJOR unless the user asked for one. Keeping source geometry, subject
   positions and furniture is correct while every surface takes the requested
   medium. Missing supplied imagery alone is not a defect or opt-out from
   default-on preparation. Existing authorization, not absence of an upload,
   governs generation; explicit words-only/off has no still. Flag incomplete medium description or observed
   photographic leakage, not an assumed words-only failure. Unknown reliability
   stays unresolved. A deliberately photographic background is N/A.

8. **Video-to-video inputs.** Apply the shared items under
   [Video-to-video inputs](#video-to-video-inputs-swap-recast-restyle).
