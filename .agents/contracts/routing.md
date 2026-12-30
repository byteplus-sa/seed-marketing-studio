# Tool and skill routing

Standalone brief writing uses `brief-intake` without provider discovery.

Production intake and media generation require a separate access check.
Apply [Generation access](generation-access.md) before these routes or any
production setup. No usable MCP means prompt handoff unless the user explicitly
selects a usable alternative generation transport. Connection alone never
authorizes generation; older automatic fallback recipes do not apply.

| Intent | Route |
| --- | --- |
| Platform administration, catalog, pricing, billing | Available Ark CLI skills and current CLI help for requested operations |
| Explicit in-agent generation with usable MCP | Record the actual transport (`seed-mcp` or `ark-mcp`) and persist project-local media and request/task evidence |
| User explicitly selects Seed MCP | Record `seed-mcp` as the actual transport; use live schemas and private media handling with the same registration, review, persistence and reconciliation gates. This is not an automatic fallback or a video-preview exception. |
| MCP unavailable or unusable before submission | Prompt handoff in chat; no automatic Ark CLI fallback or production setup |
| User explicitly requests Ark CLI generation | Usable Ark CLI transport with the same authorization, review, registry, persistence and reconciliation gates; otherwise prompt handoff |
| User explicitly requests direct HTTP/curl generation | Use the documented endpoint and exact API contract; resolve credentials from runtime configuration, record `curl` as the transport, and preserve the same review, registry, persistence and reconciliation gates |
| Timeout after possible submission | Reconcile the existing operation; changing transport is not permission to submit twice |
| Brief interview, creative treatment or campaign bible | `brief-intake`; ask about material gaps before drafting, then map each named execution in order. A single still or one-axis revision stays scoped |
| Prompt composition only | Relevant independent prompt skill; no asset-generation or production-lock ceremony for a writing-only task |
| Video character turnaround, animated identity reference or performance-card prompt | `seedance-character-sheet`; prompt-only from selected designs, separate from static `seedream-character-sheet` and portrait management. No generation, asset registration or Studio video canon support; existing execution gates remain unchanged |
| Multi-scene production | `film-production`; declared orchestrators route specialist work |
| Exact static copy, poster, UI, title/end card, product grid, logo/price/CTA layout, or transparent overlay | `html-graphic-render`; keep source and inputs local, render exact-size PNG, and preserve provenance |
| Invented photographic or illustrative still | Appropriate Seedream skill; hybrid work finishes exact copy/layout through `html-graphic-render` after the image is selected |
| Animated exact graphic or timed overlay | `hyperframes` consolidated composition references under its [workspace overlay](../skills/hyperframes/references/workspace-overlay.md); HyperFrames or FFmpeg for final video composition, with existing production ownership and gates |
| Media sourcing or generation: images, icons, voiceover, music, SFX, captions | Generate through `ark-mcp` (Seedream, Seed Audio, `speech_to_text`); acquire authorized real assets per [Element identification](element-identification.md); finish, including grades and LUTs, with FFmpeg or HyperFrames. The upstream `media-use` skill is not installed; its sourcing pointers resolve here. Authorized audio edits use `hyperframes` [mixing guidance](../skills/hyperframes/references/mixing.md) and selectively retained local helpers, never an automatic processing pass |
| Production stage review | HyperFrames Studio project through `studio_project.py` (`sync`, `stage complete` with its `status` and `check`) at every stage; pre-Studio canvas projects with `showcase.json` keep the `showcase-html` canvas |
| Interactive editing, assembly and final render of a production | HyperFrames Studio; `studio_project.py render` is the only authority for final files and writes the hash-bound render record; post work made elsewhere is placed in Studio and rendered. Skills stay local; no `hyperframes skills` installs; `publish`, `cloud`, `lambda`, `cloudrun` and other account commands only on explicit request |
| Ad-hoc media comparison, also an optional look at a Studio project's elements, audio or candidate takes (never a gate) | `showcase-html --quick`; `media-review` only for an explicitly requested OS player or unavailable browser |
| Mermaid system/process diagram | `design-doc-mermaid` when available; cinematic blocking requests use `blocking-map` |
| Reference-led video adaptation or remake | `template-factory` uses direct source-video reference by default and storyboard on explicit request; verify the complete input combination before supporting assets. Inspiration-only footage stays on the inspection path |
| Single-character source-video swap | `seed-genjutsu` owns default-on [Seedream 5.5 scene preparation](../skills/seed-genjutsu/references/scene-image.md), fixed character order, explicit opt-out, two-stage prompt handoff or authorized image QA/selection then rebound video |
| Same-content restyle or mapped motion transfer | `seed-genjutsu` owns default-on frame-first [visual preparation](../skills/seed-genjutsu/references/visual-reference.md), optional supplied roles, selected still appended downstream, explicit off/words-only/no-image-generation precedence; missing supplied image is not off. Other swap classes/VFX unchanged |
| Reference soundtrack analysis | Native audio input or capable local audio model first; available audio-understanding tools such as `ark-mcp` `seed_audio_understand`, or documented human listening, when needed. MCP or local ASR/separation may assist; neither is mandatory or a substitute for soundscape perception. Honor explicit offline constraints; record tool provenance and leave only unsupported claims unresolved |

Deterministic HTML/CSS/SVG is a production route, not a provider fallback. In
this workspace, that shorthand means one HTML entrypoint with project-local CSS
and SVG dependencies; standalone CSS or SVG is not a renderer entrypoint.
Choose it when exact copy, alignment, repeated brand assets, safe areas, or
transparent geometry are the primary fidelity risk. It does not create a model
prompt or provider operation. A hybrid retains normal generation evidence for
its synthesized image layer and a separate deterministic render record for its
exact graphic layer.

## Ad creative ownership

Choose the ad's primary communication job before adding a visual treatment.
Formats can combine; one specialist owns the sequence and the others supply
scoped direction. Prompt-only requests stop at the requested writing artifact.
Production requests retain the existing project, registry and review policy.

| Requested job | Creative owner | Boundary |
| --- | --- | --- |
| Creator-led UGC, unboxing, casual try-on, hook or named motion preset | `seedance-ugc-ads` | One consolidated mode and motion library; preserve preset IDs and only load the requested recipe |
| Show a product mechanism solving a problem | `seedance-product-demo-ads` | Demonstration is not proof of unsupported efficacy; exact software UI belongs to motion graphics |
| Short drama, micro-drama or story ad with a hook, twist and reveal | `seedance-drama-ads` | Product-linked narrative; visual medium is a separate treatment, pure jingles stay musical, and general screenplay structure remains scene craft |
| Explain through exact graphics, UI or data | `ad-motion-graphics` | Declared orchestrator for agent-authored HyperFrames, optional Seedance plates and hypermotion inserts; `seedance-motion-design` remains the prompt-layer specialist |
| Present a real customer's authorized experience | `seedance-testimonial-ads` | Source testimony owns facts; a synthetic presenter cannot invent customer history |
| Sell through song or product sounds | `seedance-musical-ads` | Ad message owns the sequence; a song-led artist video remains `seedance-music-video` |
| Link scenes by shape, action or transformation | `seedance-match-cut-ads` | Own matched endpoints and edit handoff; general pacing remains an axis |
| Editorial garment-led fashion film | `seedance-fashion-ads` | Campaign coverage, not a single outfit-reference change |
| First-person embodied product experience | `seedance-pov-ads` | Own viewpoint continuity, not just a POV camera preset |
| Understated comedy or fictional mockumentary | `seedance-deadpan-ads` | Own documentary grammar and reaction timing; no fabricated real interviews |
| Tactile stop-motion-look advertising | `seedance-handcrafted-ads` | Own the ad concept and product treatment; `seedance-animation-styles` remains the medium vocabulary |
| Viewpoint-dependent practical-looking trick | `seedance-practical-illusion-ads` | Own sightline and geometry; impossible world changes belong to CGI/VFX |

Kinetic energy and CGI treatment can accompany these formats without replacing
the message owner. None of these routes is a performance ranking. Do not load
every ad skill for a generic request. If the communication job is unclear and
not delegated, use `brief-intake` to ask first; offer distinct treatments when
the user wants to explore ways to do that job.

## Capability evidence

Resolve the actual tool schema/model binding before selecting operation, resolution, duration, reference roles/counts, or optional flags. A capability record contains model, source, verified_at, operations, parameter JSON Schemas, required_parameters, reference_roles, max_references, and supports_first_frame_with_reference_images. Recheck when the tool, binding, or operation changes; cached evidence is historical, not a live guarantee.

Every new generation on exact legacy native bindings listed in
[Seedance execution profiles](seedance-execution-profiles.md) uses explicit `resolution: "480p"` and
boolean `draft: true` in both review modes. If the tool schema disagrees,
resolve the binding/schema or use an equivalent supported transport before
submission; never omit the flag or fall back silently to non-draft 2.5.
Resolve endpoint aliases to the exact model identity before request preparation.
Other models use their verified operation profile for preview mechanics, not inferred
480p or native Draft controls. Optional verified absent preview is distinct from
unsupported execution. Required ordinary preview selection remains hash-bound
to a separately registered final intent; no native task-ID promotion applies.
Delivery resolution
alone is not a skip-draft override.

Saved defaults remain unchanged; an explicit selected model wins. Resolution,
native promotion and provider exposure require the exact current destination
profile in [Seedance execution profiles](seedance-execution-profiles.md).
Historical 2.0/2.5/Premium tables are compatibility evidence, not current
family limits. Imported regular 2.5 ordinary 4K is not 4K native promotion.
A capability gap remains unresolved; other models/transports are unselected
alternatives, never automatic switches. Check face fidelity during QA. Chaining does not override unsupported mixed-reference roles.

For enabled character scene preparation, verify the pinned Seedream image
operation and the full original-video plus identity/scene/additional-image
combination before dependent assets. Preserve explicit image pin conflicts for
resolution. Announce necessary still preparation within existing authorization;
explicit no-image limits remain authoritative. Source-ratio opaque 2K-scale
intent uses only verified tool settings, never copied raw API flags.
Unavailable support does not downgrade the model, omit the scene or select off.

For enabled restyle/motion transfer, precheck actual full-frame plus optional
supplied refs, including frame-only image synthesis, and original video plus
supplied refs plus selected still before dependent assets. Image1 is the actual
source frame; supplied Image2+ have declared style/identity/scene roles.
Downstream supplied refs Image1..N precede generated ImageN+1 (Image1 if none),
with no raw frame. Original video owns motion/camera/timing. Preserve image/
video pins, reconcile conflicts and keep unknown support pending. Reuse the
mode-bound immutable selection lifecycle, not mutable self-manifest hashes.

Credential names are BYTEPLUS_MODELARK_API_KEY and BYTEPLUS_SEED_AUDIO_API_KEY. A transport may document compatibility aliases. Resolve secrets, region, and base URL at runtime; never serialize credentials into requests, fixtures, snapshots, or logs.

## Operation names

New requests set `operation` to the short verb, not the provider tool name: `generate` (the dominant value in existing registries), `edit`, `extend`, `generate_variations`, `text_video_to_audio`, `enhance`, or the legacy hyphenated `erase-subtitles`. `validate_request.py` checks `operation` against the `operations` list in the capability evidence, so a value must appear there. The provider tool is identified by `model` and `transport`. For Seed MCP discover with `ark_list_models` and use the advertised foreground provider tools such as `seedance_create_task` and `gen_task_get` on the same connection. Use `ark_job_submit` only when a legacy transport advertises it. Existing records that carry a tool name such as `seedance_2_5_create_task` are read as-is; constrain the schema to an enum only after the legacy-registry migration preview.

## Directorial axes

Read [seedance-reference.md](seedance-reference.md) when composing a generation-bound shot.
Use `seedance-prompt` directly for ordinary shots. For character performance, orchestrators coordinate `acting-direction` before
any necessary specialist coverage, then `seedance-acting-console` for concise cue encoding.
Follow [performance direction](performance-direction.md) for source locks,
applicability and actual-take acceptance. Use `scene-craft` for an explicitly
selected scene framework and `blocking-map` for geometry. Load only installed
skills needed for requested axes or in-scope delegated proposals;
anamorphic requests use the conditional reference in the lens skill.
A held camera is valid;
do not add moves or cuts merely to meet a quota.

Compose compatible source-motivated lighting, camera paths and custom looks
within the same interval; ordered palette, light or camera changes name their
scope and endpoints. Preserve approved continuity and explicit locks.
One or two camera moves is a simplicity heuristic, not a cap on requested or
delegated choreography. Clarify genuine simultaneous contradictions, not mere
differences between scoped treatments. Source-preserving edits and conform
change only authorized `may_change` axes, including any palette changes.
Delegation supplies no generation approval or verified
capabilities.
