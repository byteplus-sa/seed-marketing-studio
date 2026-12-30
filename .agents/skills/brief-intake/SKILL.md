---
name: brief-intake
description: Develop creative briefs and campaign bibles. Interview for material gaps, then map each cut into ordered beats. Keep stills and revisions scoped; hand off footage for inspection. No media generation.
---

# Brief Intake

Translate intent into a usable creative direction. Genre is context, not a
lookup key that selects a look. Preserve the user's existing creative choices
and authorization; distinguish recommendations from confirmed decisions.

## When to use

Use during project development, when a brief needs sharpening, or when the user
requests recommended directing choices. This leaf capability writes a brief or
proposal; it does not invoke other skills or generate media.

## 1. Read intent and constraints

Read the supplied brief and existing confirmed decisions first. Extract:

| Input | Question it answers |
| --- | --- |
| Audience and context | Who sees it, and where or under what viewing conditions? |
| Intended reaction | What should the viewer feel, understand, remember, or do? |
| Central visual idea | What specific event, contrast, image, or recurring action carries that reaction? |
| Story/product truth | Which supplied facts, characters, relationships, and claims must remain accurate? |
| Constraints | Runtime, format, available references, delivery needs, forbidden changes |
| Tone/genre references | What useful quality is being borrowed, and which convention should be avoided? |
| Confirmed decisions | Which axes and identities are already accepted? |
| Where the feeling lives | Which channels carry the intended feeling: performance, sound, light, framing, edit, literal effects or a combination? |
| Source bible | Is there a source text, script, brand book or prior canon whose lines and details must survive every stage? |
| Quality bar | Whose reaction is the bar: a named person, the user's own taste, or a past version of the user? |
| Sound plan | Does anyone speak on camera, or is the sound ambience, score or silence? |
| Look | Is this preservation/conform, a requested look, or delegated art direction that can propose a custom palette, lens or capture-format look? |
| On-screen copy | Which titles, captions, CTA, logo or end card does the piece carry, and is any label required? |

When a tone or genre reference is a **concrete brand video ad or other footage**
(URL, campaign name, or user-supplied file) meant for visual or motion
inspiration, record it under constraints or creative intent and **hand off** —
this skill does not download or analyze media. Downstream work must obtain
decodable local media for native host-agent video/image inspection. Inspiration
stays inspection-only; route authorized adaptations to `template-factory` for
direct reference by default or an explicitly requested storyboard, with local timing
measurements and timestamped evidence. Do not require an analysis upload or
cloud LLM call when native inspection suffices. Available MCP understanding,
ASR and separation tools may fill capability gaps under privacy and capability
constraints; local-only tools and known cost estimates are not required. Audio needs verified
audio perception or human listening. Transcripts, scripts and article write-ups may note claims or dialogue
but must not replace watching the video.

### Ask first or draft now?

Use the brief, script, evidence and earlier answers to decide what is still
open. Would a different answer change who this is for, the promise, what can
demonstrate it, the CTA, or which execution is needed? If a material choice
has not been delegated, **ask before drafting**. Ask one to three short
questions about the gaps that matter this turn, not every field in the table. A
locked CTA needs no question; an unsupported benefit central to the requested
demo needs a source or a different promise.

Wait for the reply. Do not append a speculative treatment, options, bible or
scene breakdown to the questions. Carry the answers forward; ask again only
if a remaining gap would change the result. Honor an explicit request for an
interview even under `approve_for_me`: authority to approve a direction is not
an answer to an intake question.

When there is enough to write the requested direction, proceed, even from one
line, unless the user requested an interview first. An absent genre or an
irrelevant production detail is not a blocker.
Identify minor choices the user explicitly left to you as proposals, separate
from supplied facts, approved copy and locks. Do not invent audience research
or product evidence.

For delegated creative authorship, invent in-scope fictional staging, actions,
imagery, performance intentions and visual metaphors that serve the brief.
Label additions as creative proposals, not established source facts or user
approvals. Preserve factual claims, supplied scripts, identities, source edits
and explicit locks. A source-preserving task changes only its authorized
`may_change` scope; creative delegation does not reopen protected material.
Missing product facts stay unresolved. Keep proposed framing, staging and
light open to revision.
Fiction and metaphor do not establish product efficacy, testimony or customer
history; preserve campaign pins, exact copy and disclosure decisions.

Three questions sharpen a dramatic brief without adding a questionnaire.
Answer them from the brief when you can and ask only when the answer changes
the result:

- **Where does the feeling live?** Suggestion, spectacle, absurdity, intimacy
  and counterpoint are equal tools. Choose their scale and frequency from
  intent, without a ceiling on stylized imagery or a minimum spectacle quota.
  Preserve quiet observation when requested; maximalism need not be reduced
  to a single symbolic image. Fast, loud or saturated is not inherently better.
- **Is there a counterpoint?** A location, prop or sound that plays against
  the genre can suggest a fictional world's rules without dialogue (a test
  held in a library may suggest an improvised lab, not prove there are no computers). Propose one only
  when it serves the reaction.
- **What is the bible?** When a source exists, list the lines, images and
  details that must survive, with their locators. Preserve their authority
  through script, generation, edit and sound; a cited brand book is not a campaign pin
  or evidence of a product claim.

State the creative spine in one sentence: **For [audience/context], show
[specific idea] so the viewer [intended reaction].** This is an aid to reasoning,
not mandatory output syntax. A static asset can use a visual contrast rather
than a narrative event; a sound-only brief can use a sonic idea.

### Full multi-scene brief

Once material choices are settled or delegated, return three compact sections
for a full multi-scene brief. Respect a narrower request or supplied format.

- **Creative Bible** — State the campaign promise, audience response,
  product role and shared picture and sound direction.
- **Scene Breakdown** — Show the ordered beats of each film or cutdown.
  Connect each action or hold to its purpose, the state it leaves and a
  visible or audible check.
- **Project Rules** — Separate confirmed locks and prohibitions from proposed
  choices. Identify allowed variation, local exceptions and the source or
  approval for brand, proof and copy. Keep unresolved decisions explicit.

For authorized project creation, save all three sections in `project.md`
prose alongside the existing decision metadata. On revision, update only
the affected material. Chat-only briefs stay inline.
If a requested save has no clear, writable destination, return the prose
inline and explain what is missing. Only report a save after verifying it.

### Campaign bible or fast path?

A single still needs one composition and a visible check, not invented scenes.
A single prompt, audio spot or one-axis edit needs only the applicable locks
and the requested direction. Even within a campaign, revise just the named
beat or axis and its dependent cue; leave sibling executions and shared copy
alone. Do not reopen intake to answer a settled prompt.

Once the brief is clear, if scenes or deliverables must work as a family or
the user asks for a bible, give the **campaign promise, rules that express it,
and how each named execution makes it visible or audible**.
The promise is what the audience should perceive, not a new claim
or tagline. Extract only applicable rules from supplied canon; do not rewrite
it. Distinguish what holds across cuts from what may change by beat or format:

- **Brand:** cite the applicable kit field and the campaign's `project.md`
  pin. Verify the canonical hash (`brand_kit.py pin --expect`) and that this
  campaign's `acceptance_ref` accepts that hash under the [shared library
  contract](../../contracts/shared-library.md). A draft, missing acceptance
  or stale pin is not a verified lock; never silently re-pin.
- **Product and copy** — Use only entries in `claims` from a successful
  `product_facts.py supported` result. Exclude `blocked` entries even when
  the command succeeds. Cite the `fact_id`, source quote, qualifiers and
  market conditions. For perishable facts require reverification within
  the applicable freshness window and pass that window as `--max-age-hours H`.
  Carry approved wording and CTA verbatim from their locator. Omit unsupported
  claims from staging as well as copy. If approved words conflict with evidence,
  flag the conflict and withhold the affected use. Ask before drafting any
  direction that depends on its resolution.

### Break down each moving-image treatment

Give each named execution its own **ordered scene or beat breakdown**, even
for one film with no supplied scene names. Keep existing names; otherwise
label beats by what happens. Follow the viewer from the opening through the
demonstration or payoff, including the CTA where applicable. For each beat
say what happens or holds, what it establishes or changes for the viewer,
and what someone could see or hear to check that it reads. A short may enter
later than its hero; show its actual progression, not "same but faster."

Beats need not be separate shots. The script owns events and order. Tie the
demonstration to qualified evidence; identify proposed staging separately.
Give timing only when a runtime, source cue or requested pacing decision
warrants it; distinguish proposed timing from measured timecodes.

Keep this in chat unless project updates are authorized; then use existing
`project.md` prose and the existing scene or variant notes. No separate bible
file, shot list, approval round or generation is implied. Pass only the
current beat's observable direction to the prompt
writer; keep exact on-screen copy in deterministic post, and locators, rule
IDs, rationale and acceptance cues in the handoff, not in the model prompt.
Text review checks the instruction; judging the result needs actual inspection.

### Develop the ad before its coverage

For a full ad treatment, use the breakdown to establish a compact creative
argument before lenses or continuity ledgers: **hook / viewer motivation /
development / payoff / product connection**. Use concrete events, not headings
filled with adjectives.
State what becomes newly understood, desired, surprising or emotionally different
after the opening. A sensory or contemplative ad can develop through texture,
anticipation or sound; it need not acquire a plot or a fast cut.

If the entire argument is "place an object, inspect it, hold," improve the
premise before polishing camera language, unless that observation is the actual
brief. Ask whether replacing the product with an unrelated object would leave
the idea unchanged. Strengthen its supported role rather than adding a slogan.
Keep authorized fiction and metaphor available without inventing capabilities,
customer history or evidence. A missing claim is not a ban on imagination.

For a format batch, compare opening event, setting, performer intention, product
role, progression and sound across concepts. Repeated quiet rooms, tabletop
handling and product holds need a brief-driven reason. A shared campaign identity
is valid; changing only lenses or labels is not format differentiation.
This is brief development, not a new approval gate, numerical quality score or
prediction of advertising performance. A narrow revision keeps its existing idea.

For a new vague or underspecified moving-image brief, resolve a compact creative
premise before execution: what the viewer is invited to notice or feel, what
carries attention, and what payoff makes the ending matter. A held observation,
recognition or unresolved question can be the payoff; no twist or escalation is
required. A mood or a preset stack alone is not a premise. Keep material gaps
explicit rather than inventing product truth, testimony or source-bound character
intent. Delegated fictional performance intentions remain labeled proposals.

## 2. Settle the production-critical defaults early

Three choices change how footage is generated, so record them in the first
proposal for a new moving-image treatment. For a scoped edit, inherit them.
Each is a proposal with a reason until confirmed. When the brief already
settles one (a "silent" spot is `silent`), record it in one line without a
question; static images and sound-only briefs skip the ones that do not apply.

- **Audio route.** Choose by sound ownership, not the presence of speech.
  `native` is sufficient unchanged for dialogue, score, diegetic ambience and wordless
  scenes; `picture_only` serves an explicitly requested exact master or controlled post
  sound, with silent picture and the authorized bed added in post; `silent`
  preserves purposeful silence. Separate lip-sync audio remains opt-in:
  use `lipsync_audio` only for a requested separate dialogue track. Preserve
  accepted routes. A draft may propose sound or leave its route open. If audio
  ownership is unresolved and affects the requested result, ask before generation.
  Wordless scenes may use native sound. Confirm supported controls;
  native audio may add unwanted speech or music despite exclusions. A post
  bed needs cue alignment to the measured cut, not a promise of frame sync.
  An explicitly requested original native soundscape or one-generation
  sound-led draft uses `native`; do not silently mute it or add an audio
  generation. Design the sound's role, including purposeful silence, instead
  of defaulting all claim-free ads to quiet room tone.
- **Look.** For delegated art direction, propose a custom palette, lens
  character or capture-format look when it serves the idea; no preset name
  is required. A neutral or ungraded look is equally valid. For technical
  conform or source-preserving work, retain original colours and optics
  without added grade, grain, halation or vignette unless that axis is
  authorized to change. Preserve approved palettes and explicit ungraded
  delivery. Record the proposed route: video texture/format treatments belong
  in post; a generation-time colour or lens proposal must say what it changes.
- **Editorial structure and source count.** Record provider generations
  separately from internal shots. One generation may contain native cuts;
  only a continuous-take instruction forbids them. Derive shot count and
  duration from development and payoff, within the supported runtime and
  authorized source count. Separate short sources can offer edit control
  when requested, but are not the definition of cinematic quality. Each shot
  needs a readable action or sustained state. Add framing and light when they affect its visibility.
  Short sequences can help crowded spots, but six clips, unequal durations, moves and standout images
  are optional techniques. Intentional stillness, repeated framing and a
  sustained take remain valid; do not add generations to meet a quota.

Also list the on-screen copy as post overlays: generated footage stays
text-free, and no "AI-generated" or "fictional" label is added unless the user,
platform or brief requires it.

Plan sound and editorial intent before generation alongside the premise:
what the audience hears before seeing, what the edit reveals or withholds,
and where silence, texture or an accent supports attention and payoff. Use the
existing brief or scene notes; no final audio asset or extra workflow is needed.
Final cues follow the measured edit and actual listening. Keep audio route,
rights and spend authorization separate from this early intent.

## 3. Choose the appropriate depth

- **Fast proposal (when ready):** give one compact treatment tied to the creative
  spine and the axes needed to execute it. For a film, the ordered beats can
  be the treatment. Add a camera or light stance when it matters to the event.
  Do not produce alternatives or a questionnaire merely because a project is new.
  Resolve a missing premise compactly; scoped prompts inherit the settled idea
  and change only the requested axis.
- **Exploration:** when the user asks for directions, alternatives, or help
  choosing among ideas within a sufficiently clear brief, offer
  concise alternatives (normally two). Distinguish
  them by central idea, viewpoint, or emotional strategy, not a lens or palette
  swap. Each names its idea, key visible/sonic moment, rationale, and tradeoff.
  Do not generate either or treat a recommendation as selection.
- **Full Q&A (opt-in):** interview the user in turns when requested. Depth is
  optional; clarifying an undelegated material gap is not. Do not revisit
  accepted choices unless their prerequisites changed or the user wants a revision.

For example, an invitation to feel welcome might use a subjective doorway view
with people making room, or a still overhead table accumulating personal objects.
The alternatives change the storytelling mechanism; warmer versus cooler grading
of the same shot does not constitute two treatments.

## 4. Derive applicable axes from the idea

Every recommended choice needs a concrete visible or audible purpose and a
tradeoff where it affects feasibility. Choose coherent instructions over an
exhaustive preset stack. The shot writer may proceed with a clear event, source locks and audio intent.

Separate performance intensity, action density, camera energy, edit rhythm
and sound dynamics when they differ. A locked wide can contain exuberant action;
a fast edit can include a quiet performance. Restrained is not shorthand for
brand-safe, lifeless or inactive. Do not force equal intensity across channels.

| Axis | Derivation | Composition hint for a calling agent |
| --- | --- | --- |
| Structure | Preserve the source under the selected framework; do not invent a turn for observational or static work | `scene-craft` |
| Acting | Bind intentions, triggers and listening to the source before encoding readable shot cues | `acting-direction` for planning; `seedance-acting-console` for encoding |
| Camera | Choose viewpoint, framing, movement or holds that reveal the central idea; variety is optional | `seedance-shot-design`, then `seedance-camera-presets` |
| Lens | In delegated art direction, propose custom perspective, separation and optical character; preserve source optics and lens locks in scoped edits | `seedance-lens-presets` |
| Lighting | Motivate a source and its direction, and let it change meaning across the scene | `seedance-shot-design`, then `seedance-lighting-presets` |
| Grade | Propose a custom look within delegated art direction; preserve approved palettes and ungraded conform/source edits; disclose prompt versus post route | `color-grade-palettes` |
| Pacing | Give the action enough time; stillness, repetition, contrast, and escalation are choices | `seedance-pacing-presets` |
| Staging | Define geography only when action or relationships depend on it | `blocking-map` |
| Medium | Preserve requested medium; propose only when the idea benefits from that choice | `seedance-animation-styles` |
| Audio | Record the audio route (native, picture only, lip-sync audio, silent); separate lip-sync audio remains opt-in | `seed-audio-prompt` / `seed-audio-commercial` |

These hints do not require loading sibling skills. Never require acting for a
product-only still, a camera move for an audio brief, or a speed ramp because a
genre is energetic. Use a camera or light stance when it changes what the viewer can perceive. Genre examples such as noir concealment or comic reaction
holds are optional creative heuristics, not model requirements or performance
claims. A bright noir comedy can use information withholding in cheerful light;
it need not inherit a neon palette or fear performance.

For hybrid briefs, combine compatible intent, not the first matching genre row.
When signals truly conflict, preserve explicit choices and identify the smallest
remaining decision. Explain what each interpretation would make the viewer feel.

## 5. Confirm and persist the right scope

Record the independent policies in new project YAML:

```yaml
review_mode: default
approval_mode: approve_for_me
```

Missing fields use these defaults for new actions only; invalid values fail.
Default review means minimal preflight and final sanity, one image and
the verified video stage. Strict review retains detailed checks and three-image
sampling. Retained native bindings require explicit `resolution: "480p"` and boolean `draft: true` on every new generation. Other models follow their verified native, ordinary or optional absent preview profile. Keep unknown controls unresolved.
Do not load strict checklists or request a prompt
review report in default mode unless explicitly requested or required by
applicable rules. Existing approval authority is unchanged: the agent makes
in-scope creative choices under `approve_for_me` and records agent evidence,
not fabricated user quotes. Claims, rights, paid-ad disclosure decisions and
explicit native human review remain separate requirements.

Present the proposed direction with reasons, then identify decisions actually
requiring acceptance: a new concept, a changed lock, or an impactful assumption.
For project work, read `approval_mode` from `project.md`. In `approve_for_me`,
the agent may confirm disclosed creative defaults against the brief and record
their rationale; in `ask_for_approval`, leave them proposed until the user
accepts the displayed set. Do not demand a fixed checklist of confirmations
for prompt-only drafts. Silence and an undisplayed default do not approve a
set. An explicit acceptance of a displayed set confirms that set. Existing task
instructions can already establish an accepted choice; do not request it again.
Voice cloning needs its own scope.

When project-file updates are in scope, record in `project.md`:

```yaml
creative_intent:
  audience: first-time visitors
  reaction: feel welcome
  central_idea: a crowded table makes room for one more place setting
  feeling_lives_in: the space the family makes, not anyone's words
  quality_bar: the user's memory of their grandmother's table
  on_screen_copy: end card with the dinner date, added in post
  source: user_confirmed
directorial_axes:
  energy:
    value: restrained
    rationale: a quiet welcome reads as warmth, not spectacle
    source: proposed
  camera:
    value: overhead start, slow lateral drift as each setting arrives, low-angle hold on the extra place
    rationale: the change in shared space carries the welcome, and the final hold lands it
    source: proposed
  lighting:
    value: warm overhead lamp as the one source; the extra place catches the light last
    rationale: the light moves attention to the new place
    source: proposed
  grade:
    value: ungraded, original model colours
    rationale: the warm lamp already carries this quiet treatment; a post look adds nothing here
    source: defaulted
  audio_mode:
    value: picture_only
    rationale: the user explicitly selected a separate post ambience bed
    source: user_confirmed
    approval_evidence: "User accepted silent picture with a post ambience bed."
locked:
  audio_mode: picture_only
```

`proposed` means recommendation; `defaulted` means a disclosed working assumption;
`agent_confirmed` is a mode-authorized brief decision, and `user_confirmed`
records an explicit user choice. Only confirmed choices enter `locked`, and an
agent cannot replace a `user_confirmed` lock. Preserve prior evidence for unchanged
choices. Scene overrides carry their own value/source/evidence and do not overwrite
project-wide locks. For a one-axis revision, change that axis and identify any
actual downstream dependency; do not reopen the whole brief. In prompt-only or
chat-only work, return the proposal without creating project files.

## Worked repairs and checks

Read [worked repairs](references/worked-repairs.md) for an interview that leads
to two ordered cuts, or when a proposal feels generic,
a hybrid brief produces competing defaults, alternatives differ only in style,
an ad brief leaves its sound and shot structure to the edit, or a cutdown needs
to carry the hero's promise and proof with a different opening.
These are hypothetical teaching cases, not measured generation outcomes.

Before returning a treatment, check that it serves the stated reaction, names a
specific idea, says where the feeling lives, respects constraints, accepted
choices and any source bible, records the audio route and look for moving
images, and omits irrelevant axes. Alternatives address genuinely open premises
or requested exploration and differ in mechanism; settled scoped work does not
need them. Unknowns remain labeled; recommendations remain unapproved until a
mode-authorized decision is recorded. Evaluate the reasoning and usefulness,
not exact headings. For ads, check the creative argument and source count
before accepting technical completeness as readiness.
