# When Fiction Becomes Reality: production plan

Made 2026-12-05 from the production script (v1, 21 pp.). The script is finished: a 19:00 film in seven
parts, 31 narration blocks (1,756 words, 11,620 characters, about 13½ minutes of speech at 130 wpm), eight court
opinions, seven photographs, two clips and six families of motion graphics. This plan turns it into a master in
this repo's pipeline, and estimates what it costs in ElevenLabs credits and in Claude usage.

Files made so far: `BRIEF.md`, `NARRATION.md` (the 31 blocks with counts and pace), `SOURCES.md` (the source
register and 44 claims to check), `RIGHTS.md` (the asset register with licenses).

## Decisions needed before work starts

| # | Decision | Recommendation |
|---|---|---|
| 1 | Narration voice | Audition 3–4 ElevenLabs library voices on blocks 00.2–00.3, pick one by ear. First candidate: *Robert – Measured Thriller Narrator*; alternatives *Marcus K*, *Jason Abadi*, *Simone* (female). |
| 2 | ElevenLabs budget | The Standard scenario below, about 34,000 credits of the 64,698 left. |
| 3 | MG06 "photorealistic 3D" screens, projector, controller, city | Stylised 3D in Three.js inside HyperFrames (free, renders here). Photoreal needs Blender on a GPU, which this container does not have. |
| 4 | Music | You pick 5–7 tracks by ear from YouTube Audio Library or Freesound (CC0 / CC BY); I cut and mix them. Ambience and effects from Freesound. No generated music. |
| 5 | Where the files live | The repo is **public**, and this container is wiped after inactivity. Make the repo private (or keep the film folder out of git), and keep narration takes in Git LFS or your Drive. Public assets re-download from a manifest. |
| 6 | Getting the master out | At 20 Mbps the master is about 2.9 GB. Simplest is to run the final render and assembly on your own computer; otherwise I send a smaller review copy from here. |

## Facts to settle first

The full list is `SOURCES.md`. These change narration or graphics, so they go before any voice is recorded:

- **"Benjamin Darrus"** (block 05.2): usually spelled **Darras**. Use whatever D07/D08 print.
- **Draper's conspiracy conviction** "overturned" in 2011 (01.4): confirm what D02 did with that count.
- **Adamcik substitute opinion, January 2012** (01.4): confirm the date.
- **Byers 2002, "upheld the dismissal"** (05.4): the ruling may affirm a summary judgment; reword if so.
- **"GTA: San Andreas / released 2004"** on screen (03.1): confirm D05 names that edition.
- **The Town: four excerpts, three shown, 67 seconds; one judge's harmless-error concurrence** (04.3–04.4): confirm in D06.
- **APA 2020** (06.2): the statement is about video games; the next sentence about "entertainment" is the film's own framing. Fine, but keep it framed that way.
- Release years of *Scream*, *Dexter*, *The Town* and *Natural Born Killers* need a reference source; the script's register has none.

Only one block is tight: 00.3, the central question (19 words in 8 s, 142 wpm). Every other block runs short of
its slot at 125–135 wpm, which leaves the holds the script asks for. Let the picture breathe there; don't slow the voice.

## Phases

★ = I stop for your approval.

| Phase | What happens | Who | Tools and skills | Output |
|---|---|---|---|---|
| 0. Set-up | Install the toolchain; write a download manifest that fetches D01, D03, D05, D06, P01–P07, V01, V02 and Natural Earth with their license pages; you download D02, D04, D07, D08 in a browser (Cloudflare blocks them from here) or I try the courts' own sites | me, you for 4 PDFs | `tools/setup.sh --with-tts`, curl, Commons API | `research/`, `archive/`, manifest |
| 1. Fact check ★ | Read the eight opinions against the 44 claims; correct NARRATION.md; choose exact page crops and passages to light (Q1–Q4); mask violent detail | me, you approve corrections | pdftotext, pdftoppm | `SOURCES.md` verified, narration v2 |
| 2. Script and look ★ | Convert the PDF into `SCRIPT.md` beat by beat (about 70 beats with source IDs and labels); write `SPEC.md`: palette (obsidian #090c0e, charcoal #282d2f, old paper #e4e0d7, muted red #a9544d), Inter, IBM Plex Mono, Playfair Display, grain, camera easing, labels, captions | me | documentary, hyperframes spec, motion-art-direction, kinetic-typography | `SCRIPT.md`, `SPEC.md` |
| 3. Scratch narration | Kokoro `bm_george` reads all 31 blocks free and locally; Whisper gives word timings; this timing drives the picture while the real read is chosen | me | hyperframes tts, `tools/transcribe.py` | scratch track, `.words.json` |
| 4. Voice ★ | Auditions (decision 1), a test line with the hard names (Adamcik, Monsalvatge, Ponchatoula, Pocatello, Stoddart, Byam, Dunkley), then 31 blocks, 2 takes each. You choose the takes by ear; I check each against the text with Whisper and report wording errors, pace and length | me, you listen | ElevenLabs (core speech tool), Whisper | final narration, timings |
| 5. Building blocks | One component each, reused across chapters: chapter card (MG05, 9 s, five motifs) and main title; court-page camera with lit passages (MG02); Natural Earth maps for five places (MG01); dated timelines (MG03); claim/proof panels (MG04); stylised screens, projector, controller and isometric city (MG06); location labels, depiction labels, credits roll | me | hyperframes, hyperframes-registry, map-animation, diagram-animation, threejs-animation, kinetic-typography, lower-thirds | `chapters/_shared/` |
| 6. Chapters ★ | Seven HyperFrames projects, one session each: 00 Prologue, 01 Scream, 02 Dexter, 03 GTA, 04 The Town, 05 NBK, 06 Epilogue and credits. Each: import timings, build beats, `check`, contact-sheet review, preview link | me, you review each | hyperframes work loop | `chapters/NN-*/` |
| 7. Sound | Ambience and effects per section (projector, paper, analog static, one low impact per card, water and wind), your music picks under the voice at −15 to −22 dB | me, you pick music | soundtrack, media-use | mixed chapter audio |
| 8. Review | Every name, date, court and crop on screen against `SOURCES.md`; labels visible for as long as their image; title-safe; no flashing | me | documentary step 9 | `REVIEW.md` per chapter |
| 9. Master and delivery | Render chapters at delivery quality, assemble at −14 LUFS / −1 dBTP, corrected `.srt` from the final read and the script text, YouTube chapters, description with sources and credits, thumbnail | me | `tools/assemble.py`, video-delivery-specs | master, `.srt`, description |

Order matters at two points. Facts before voice, so no block is paid for twice. Scratch timing before picture, so
the chapters don't wait on the voice choice.

## ElevenLabs usage

Measured on this account with price estimates (no generation run): speech costs about **1 credit per character
per take**, the same on eleven_v4, multilingual_v2 and flash_v2_5. The default is 2 takes per generation. One
sound effect costs 55 credits; one music generation costs 1,650.

Account (checked 2026-12-05): Creator plan, 66,302 of 131,000 credits used, **64,698 left**, renews
2026-12-17 19:25 UTC.

| Scenario | How | Credits | Share of what's left |
|---|---|---:|---:|
| Lean | 1 take per block (you'd ask for it), 3 short auditions, 20 % of blocks redone, 10 % changed after the fact check | ≈ 17,000 | 26 % |
| **Standard (recommended)** | 2 takes per block: 23,240 for the read, 3,500 for 4 auditions, 500 for the name test, 4,650 for retakes of ~20 % of blocks, 2,300 for fact-check edits | **≈ 34,000** | **53 %** |
| Heavy | Standard plus re-reading two chapters after late edits, or changing voice after chapter 1 | ≈ 50,000 | 77 % |

Optional, and not recommended because the free route fits the script's own direction:

| Item | Credits |
|---|---:|
| Sound effects, about 30 generated instead of Freesound | ≈ 1,650–3,300 |
| Music, 7 generated cues (one per section) | ≈ 11,500 or more (cue length unconfirmed) |

At the plan's own rate (the estimate priced 4,200 credits at $0.76), Standard is about $6 of your allowance.
Nothing is generated until you approve the voice and the scenario.

## Claude usage

Claude Code's cost is driven by the number of steps times the size of the conversation, because each step
re-reads the context (mostly from cache). Building pictures and reviewing frames is the bulk of it.

| Phase | Sessions | Steps (model calls) | Output tokens (incl. thinking) |
|---|---:|---:|---:|
| 0–1 Set-up and fact check | 2 | 180–250 | 80–120 k |
| 2 Script and look | 1 | 80–120 | 90–130 k |
| 3–4 Narration | 1 | 120–180 | 30–50 k |
| 5 Building blocks | 1–2 | 200–280 | 180–260 k |
| 6 Chapters (7) | 7 | 1,100–1,300 | 650–1,000 k |
| 7–9 Sound, review, master, delivery | 2 | 220–300 | 100–150 k |
| **Total** | **14–15** | **≈ 1,900–2,400** | **≈ 1.1–1.7 M** |

Input processed: about 170–340 million tokens, roughly 95 % of it cache reads at a typical 90–140 k context.

What that comes to:

- **On a Claude subscription**, this is about 14–15 working sessions, 15–25 hours of active work, plus 2–4 hours of
  render time when I am mostly waiting. I can't see your plan's allowance; the figures above are what to compare
  against it (claude.ai → Settings → Usage).
- **At API rates on Opus 5.5** ($4 input, $20 output, $0.20 cache read, $8 one-hour cache write per million
  tokens): about **$120–220**. On Sonnet 5.5, roughly half that.

How to bring it down:

- One session per chapter keeps the context small. This is already in the plan, and it's the biggest saving.
- Review frames as contact sheets (12 frames in one image), not one by one.
- Build each graphic once and parameterise it: one chapter card, one court-page camera, one map.
- Approve the look on the first chapter, so the other six repeat it with no new design rounds.
- Mechanical sessions (downloads, renders, captions) can run on Sonnet 5.5 if you switch the model for them.

## Schedule

The narration is in this ElevenLabs period (before 2026-12-17) if the fact check and the voice choice happen in
the first three sessions. Picture can run in parallel off the scratch track.

| Session | Work |
|---|---|
| 1 | Set-up, downloads, fact check part 1 |
| 2 | Fact check part 2, narration v2, voice auditions ★ |
| 3 | Final read; `SCRIPT.md` and `SPEC.md` ★ |
| 4 | Shared building blocks |
| 5–11 | One chapter each ★ |
| 12 | Sound and music mix |
| 13–14 | Review, render, master, captions, delivery |
