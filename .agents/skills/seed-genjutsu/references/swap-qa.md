# Swap QA

Focused reference for [object-swap guide](object-swap.md). Read [the entrypoint](../SKILL.md)
for routing and caller responsibilities.

- [Picture checks](#picture-checks)
- [Audio checks](#audio-checks)
- [Failures and repairs](#failures-and-repairs)

## Picture checks

For enabled character swaps, first apply [scene-image QA and selection](scene-image.md#production-and-selection)
to the actual still. Check target anatomy/clothing layers, uniform scale,
source framing/placement, pose intent/contact anchors, occlusions, counts,
lighting and untouched subjects/props/brands/literal copy/claims. Joint/outline
differences are allowed; copying the source silhouette is not. Verify the selected
scene hash/lineage and appearance-only @Image2 binding before video preflight;
no first_frame/mask/master substitution. Explicit off has no scene requirement.

Inspect the output side by side with the source, frame by frame around
each contact window and cut. Record each item as pass, fail or not applicable.

- **Residual original.** No frame shows the original element, a blend of old
  and new, or a second copy of the target. Check the first and last frames and
  every re-entry.
- **Tracking on every appearance.** The target follows the original's path,
  timing, occlusions and exits across every cut; it does not drift, freeze or
  lag behind.
- **Hands and contact points.** Finger count, grip and knuckle placement match
  the source; lips, teeth and skin meet the target cleanly; no melted or
  merged edges at contact.
- **Logo and text fidelity.** Label layout, wordmark shape and colour match the
  reference. Small printed text is not guaranteed; flag drift for a fix pass or
  a post correction, and never accept invented copy.
- **Scale and lighting.** The target sits at the intended scale with the
  surroundings' key direction, reflections and contact shadow.
- **Character identity.** A swapped character matches the selected reference on
  every appearance, including profiles and after occlusions, and wears only the
  referenced wardrobe (or the explicit keep-source-clothing exception). Enabled
  scene conditioning cannot override target anatomy or freeze source motion.
- **Location integration.** The new environment holds its layout across the
  camera move, parallax is plausible, and kept subjects show no cut-out edge or
  halo.
- **Everything else untouched.** Faces, wardrobe, accessories, other props,
  background, camera, cuts and mouth movement match `@Video 1`.
- **Technical.** The output decodes cleanly; audio matches the requested scope.
  Measure duration, frame timestamps, cut boundaries and playback speed against
  the approved source span. No 8n+1 frame guarantee or blanket 0.3 s tolerance
  replaces this check. Report mismatches against the agreed target; do not
  silently trim or retime. Check for unintended black side bars.

## Audio checks

Apply to the actual output, following the
[video-to-video inputs contract](../../../contracts/video-to-video-inputs.md#audio-scope).

- Preserve independent audio tails and the agreed picture timeline; any authorized
  padding or trim is recorded on a derivative, with originals preserved.
- Two or three sync points (set-downs, hits, plosives) land on the picture.
- On-screen speech stays on the mouths. A visible offset needs a scoped timing
  repair or reviewed take; re-voicing requires authorization and does not by
  itself repair visible mouth timing.
- Listen in full; waveforms and loudness readings do not replace listening.

## Failures and repairs

Change one variable per retry: wording, reference or route.

| Symptom | Likely cause | Repair |
| --- | --- | --- |
| Original reappears at an entry or after a cut | Missing per-cut count or Timeline Inheritance gap | State the count per cut and name the re-entry time |
| Two targets appear | Several views read as several objects | Add `The output contains only one <target> throughout.` or drop a view |
| Hand rescales to fit the target | Scale change not stated | State the new scale and how the grip adapts |
| Target copies the packshot's lighting | Reference role did not exclude lighting | Exclude background, surface and lighting in the reference role |
| Source accessories return on a swapped character | Accessories not named | Name each source accessory that must not appear |
| Location halo or floating feet | Grounding not stated | Add the grounding line and contact shadows |
| Label text garbles | Small print beyond model fidelity | Keep the layout; correct in post if exact copy matters |
| Lettering appears on a plain target | Generic surfaces invite invented text | Describe the surface positively ("smooth solid surface, nothing printed") |
| Wrong hand holds the target | Left and right read as the character's own side | Name the hand by anatomy and frame side |
| `PrivacyInformation` on `@Video 1` before a task exists | The provider declined the submitted input | Stop and report the flagged input and request ID |
