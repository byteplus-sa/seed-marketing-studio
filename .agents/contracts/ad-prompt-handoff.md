# Ad prompt handoff

Use the relevant sections when handing off a Seedance ad prompt. The
specialist owns the creative treatment. The caller verifies capabilities,
permissions and production scope, then handles registration, generation,
persistence, selection and release. A prompt or revision requires no
production locks and grants no permission to generate or publish.

## Brief ledger

Resolve the following from the brief and existing locks before calling a
package complete. Leave missing items as open inputs; do not invent them.

- Product identity, supported facts, limitations and intended next action.
- Audience, language/register, setting and any supplied cultural sensitivities.
- Cast, roles, status relationships, character knowledge and rights.
- Runtime, ratio, frame rate, placement, reveal deadline, finishing hold,
  source durations and handles, generation count and take/cut locks.
- Exact dialogue, audio route, CTA, overlays and currently selected references.
- Revision scope, `review_mode`, `approval_mode` and existing creative
  decisions.

Ask about missing facts that materially affect the representation. Offer a
clearly provisional observation-only treatment when the operation is unknown.
Never invent brand canon, real customer anecdotes, mechanisms, selected files,
personal experience, product outcomes, price, approved identity or a
reproducibility guarantee. Do not assume a country, accent, workplace
hierarchy, market, gender, skin tone, handedness or body measurements.

## Claims and evidence

- Map claims to `supported` facts or reverified `perishable` offers, prices
  and availability within the approved freshness window. No unsupported
  efficacy, ranking, certificate, saving, comparison or real before/after
  result reaches a prompt, super or voiceover. Generated scenes illustrate a
  premise; they never provide measured proof.
- A synthetic performer is an actor or presenter, not an actual customer. Do
  not invent customer histories, verified-buyer badges, invented names,
  locations, review stars or review counts for interview or testimonial-style
  scenes.
- Distinguish a visual metaphor from a factual demonstration. Label fantasy
  clearly where needed; avoid unsupported implications (ingredients, repair
  efficacy, lightness, durability, satisfaction).
- Honor any stated use limits on supplied footage, music and brand assets.
  Source-ad timing claims need inspected footage, not recollection or a
  transcript. Report provider rejections.

The authoritative fact-status, comparative, testimonial, brand-copy and
disclosure rules live in [Ad Compliance](ad-compliance.md); this contract does
not restate them.

## Runtime, source count and drafts

- Preserve the fixed generation count exactly. One source generation may
  contain native cuts when allowed; it does not authorize multiple sources.
  Source count is not shot count. A continuous-take request means no cuts,
  concealed joins or teleportation; reduce complexity by agreement if the
  action cannot fit.
- Prompt timing is approximate. Frame-exact reaction holds, cut delays,
  alignment, crop, permitted retiming, musical hits and final sound cue
  placement belong to post, not promised native model behavior. Plan handles
  around a pause without claiming a fixed duration guarantees the effect.
- Surface source-count conflicts before generation. Never bypass drafts or
  silently expand scope, add generations, retries, extensions, drafts or
  paid seconds because independent control would be easier.
- For silence or post-only sound, express `generate_audio: false` when the
  selected operation supports it. An authorized alternative that returns audio
  needs explicit mute/discard scope before the post mix. Otherwise preserve
  native audio unchanged. Audio QA requires listening.

## Preview and final selection

Follow the [execution profile](seedance-execution-profiles.md#preview-mechanics)
for the exact model, provider, operation, transport and schema revision.
Unknown support blocks execution only. Preserve the selected route and never
invent controls. Review mode cannot waive a required preview.

- **Exact legacy native bindings** require `resolution: "480p"` and boolean
  `draft: true` in both review modes. Check the profile for any explicitly
  authorized exception. Never silently drop the flag.
- **Other native bindings** use only the verified controls for that operation.
- **Ordinary previews** cannot be promoted. When required, bind the selection
  by hash before a [separately registered final](seedance-execution-profiles.md#ordinary-finals).
  Omit a preview only with verified absence and a profile permitting it.

Promote only a selected, registered successful native Draft with verified
promotion support, unchanged inputs and current evidence. Inspect every
final again.

## Placement and delivery

- All added overlays, CTA, logos, captions, mock lower-thirds and exact UI stay
  in deterministic post, never generated into the video. Product printing
  remains canonical and needs inspection against acquired references; exact
  product fidelity may need real imagery or compositing.
- Use verified placement templates and safe zones. Unknown margins are not
  universal defaults and stay unresolved. Do not crop a critical subject or
  hand to make room for the CTA.
- Measured music cues may guide the cut; absent audio supports only proposed
  timing. Generic SFX are stylized, not actual product recordings.
- Paid-ad disclosure remains a user-recorded decision, distinct from comic
  labels and creative choices; it is never delegated to a fictional narrator.
  Platform placement values come from [Ad Platforms](ad-platforms.md), and
  native audio preservation follows [Audio-video alignment](audio-video-alignment.md).

## Review and approval

- Honor `review_mode` independently of `approval_mode`. Prompt-only work
  generates nothing; checks and production remain caller-owned.
- Absent fields mean `default` review and `approve_for_me` for new actions
  only. Invalid values block production. Use minimal preflight and check
  actual finals in `default`. Keep detailed review in `strict`. Explicit
  review requests and applicable evidence rules apply in either mode.
  Under `approve_for_me`, the agent can select an in-scope result after
  inspection and must record the decision. Under `ask_for_approval`, wait
  for the user's choice.
- Rights, supported claims, generation scope and paid-ad disclosure remain
  separate concerns.

## Returned package

Return the proposition, evidence gaps, source/shot plan, complete prompts per
requested source, request intent, post handoff and observable acceptance
criteria. Document ordered reference roles and identity anchors, then carry
their details into the prompt. Keep request fields (duration, ratio, resolution,
count and audio settings) and unresolved bindings outside the prompt.
Label provisional drafts clearly. The prompt contains subject
bindings, literal actions and cues, environment, visual style/light,
treatment behavior, exact speech and audio; a treatment label alone is not a
complete prompt.

For a narrow revision, change only the affected layer and its dependencies. A
request for a smaller reaction or a scale adjustment is not permission to
rewrite dialogue, replace the cast, add cutaways, rebuild the campaign or
regenerate the whole ad. Preserve the fixed count, accepted mechanism,
product, source masters and unrelated shots. Report pass, fail or untested with
evidence; a frame cannot prove timing, enjoyment, efficacy, sales ranking,
conversion gain or platform acceptance. Unknowns stay untested.
