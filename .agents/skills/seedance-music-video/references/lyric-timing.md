# Lyric timing and performance checks

## Timestamped lyric timeline (for performance videos with lip-sync)

When complete lyric coverage and timed performance are requested, per-line cues
can make the intended timing explicit. Use verified intervals from the current
audio, or label an untimed draft. This hypothetical format example is not a
measured performance or a guarantee against dropped lyrics:

```
[2-4 seconds] { We fold the daylight into gold, }
[5-7 seconds] { and let the quiet story unfold. }
[7-8 seconds] { The morning starts again. }
```

Add an explicit mandate:

```
The performer performs every line below in full, in order, at its timestamp.
No line may be skipped, shortened, mumbled, or reordered.
```

**When to use this technique:**
- Rap or fast-paced vocal delivery where individual phrases need timing cues
- Any performance video where complete lyric coverage is a hard requirement
- When the audio reference has dense, continuous vocals with no long pauses

**When NOT needed:**
- Ballads with long pauses between lines
- Videos where the visual story matters more than lyric accuracy
- Native audio where the model has space to breathe

**How to get the timestamps (ASR-to-timeline procedure):**

1. Run speech recognition (ASR) on the audio master
2. Extract word-level `start_time_ms` and `end_time_ms` from the result
3. Group words into lyric lines at natural phrase boundaries (commas, periods,
   bar changes)
4. For each line, take the first word's start time and the last word's end
   time
5. Preserve the raw word/line timings as evidence without rounding. Check ASR
   against listening; uncertain words or boundaries remain marked uncertain.
6. If simpler prompt windows help, derive a separate display interval that contains
   the verified phrase (for example floor the start and ceil the end). Do not
   snap offbeat vocals to a grid or replace evidence with rounded timings.
7. Use verified exact intervals or the separately labeled simplified windows as
   `[X-Ys] { line }` slots. Untimed drafts may use ordered lyric cues; do not invent
   measured timings without the audio.

Hypothetical ASR-to-timeline conversion:

```
# ASR returns word-level timestamps:
"we" start=17170ms  "carry" start=17530ms  "the" start=17810ms
"morning" start=18170ms  "home" start=18890ms end=19730ms

# Verified phrase interval: 17.170–19.730s; retain as evidence.
# Separate simplified prompt window:
[17-20 seconds] { we carry the morning home, }
```

## Post-generation lyric verification (for audio-first / native audio)

The caller verifies actual audio and visible performance after generation:

1. Inspect returned streams; extract audio when present (`ffmpeg -vn`). A
   requested silent output has no generated lyric track to transcribe.
2. Use ASR as a transcript aid and compare it against approved lyrics.
3. Listen to verify the words, delivery and musical continuity. ASR alone
   cannot certify these or lip-sync.
4. Review visible mouth timing against the intended master during every
   designated performance phrase, including the end.
5. If lyrics or timing fail, record the affected phrase and propose a scoped
   repair. Master muxing restores soundtrack fidelity only; a mouth mismatch
   needs timing repair or a reviewed retake within authorization.

This step is especially important for:
- Rap and fast vocal delivery
- Long verses
- Native audio generation

## Rap and fast vocal delivery

Dense delivery can make missing words or timing drift harder to notice. Review
the actual phrases; do not rank risk or prescribe repairs from genre alone.

Specific guidance for rap:
- Use per-line timing when complete timed coverage is requested and audio evidence
  exists; otherwise supply ordered lyric cues and mark timing unresolved
- Set the "no line may be skipped, shortened, mumbled, or reordered" mandate
- Compare ASR with listening and visual mouth timing to verify coverage
- Split a verse only when its measured duration, performance or a reviewed
  failure calls for separate clips; preserve an approved continuous take
- Include a delivery cue: "jaw opening fully on vowels, lips stay in frame
  throughout"
