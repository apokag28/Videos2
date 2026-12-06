# When Fiction Becomes Reality: production plan

Made 2026-12-05 from the production script (v1, 21 pp.). The script is finished: a 19:00 film in seven
parts, 31 narration blocks (1,756 words, 11,620 characters, about 13½ minutes of speech at 130 wpm), eight court
opinions, seven photographs, two clips and six families of motion graphics. This plan turns it into a master in
this repo's pipeline, and estimates what it costs in ElevenLabs credits and in Claude usage.

Files made so far: `BRIEF.md`, `NARRATION.md` (the 31 blocks with counts and pace), `SOURCES.md` (the source
register and 44 claims to check), `RIGHTS.md` (the asset register with licenses).

## Status (2026-12-05, end of session 1)

Chosen: the **Standard** ElevenLabs scenario (2 takes per block, about 34,000 credits) and the **lean build**
(shot lists and templates, below). Account after the auditions: 69,846 of 131,000 credits used, **61,154 left**.

| Step | State |
|---|---|
| Tools and downloads | Done: D01–D04, D06 (PDF), D07, D08 (Caselaw Access Project), Natural Earth, P07. P01–P06, V01, V02 throttled by Wikimedia (HTTP 429); `tools/fetch_assets.py` retries them. |
| Fact check | 36 of 44 claims verified, no narration change. R01 checked against the APA resolution you supplied (S40 verified). Open: D05 *People v. Henning* (S21–S26, S43, and block 00.2), Draper's conviction year (S42). |
| Voice auditions ★ | Robert, Michael, Magnus, Simone, 2 takes each on 00.2 + 00.3 (3,544 credits). You chose **Ryan – American Documentary Narrator** instead. |
| Final read | All 31 blocks recorded with Ryan, 2 takes each (plus a slower pair for 00.3). 00.2 and Chapter III recorded 2026-12-06 after you supplied D05. |
| Shot lists and templates (2026-12-06) | Done: `shots/NN-*.json` for all seven parts (100 shots), `SPEC.md`, `build/templates.py` (all templates), `tools/build_chapter.py`. Chapter I built and checked (`hyperframes check` ok); draft render for the sample-sequence approval ★. Shots on missing photos and clips show a labelled placeholder until the files arrive. |
| Review round 1 (2026-12-06) | You asked for music, subtitles, photos and new graphics. Music: six CC BY 3.0 tracks (M01–M06), mixed under the voice. Photos: Library of Congress and Openverse replacements (P08–P13) for the Commons files that were blocked. Graphics: three style-frame directions; you chose **A · Evidence Room**, burned-in subtitles and louder music (about 12 dB under the voice). Chapter I rebuilt in that look. |
| All chapters (2026-12-06) | Prologue, II, III, IV, V and Epilogue built in the Evidence Room template, like Chapter I, with narration, music, burned-in subtitles and labelled sources; every chapter passes `hyperframes check` with no errors. *People v. Henning* (D05, your PDF) verified Chapter III and block 00.2 with no narration change. V01 and V02 (Commons refused them) are replaced by the 1958 Library of Congress projection-booth photo (P14) and generated static (V02G). Draft renders, the assembled master at −14 LUFS, the film `.srt` (`delivery/`) and `DESCRIPTION.md` follow. Still open: Draper's conviction year (S42), the SILOTT logo (text for now). |
| People and key art (2026-12-06) | Your photos and posters placed at each name in Chapters I–V: Cassie Jo Stoddart, Andrew and Conner Conley, Patsy Byers, Sarah Edmondson and Benjamin Darrus, the NYPD still of the masked 2012 robber with court-record callouts, and the five works' key art. Victims in natural colour, fiction in the darker cinematic grade, no background removal. Held: the Chapter I defendants' photos, until you say which is Draper and which is Adamcik. |
| Cold open (2026-12-06) | A 14-second hook before the narration: Brian Draper's recorded line "We're gonna be just like Scream except real life terms." written on word by word, then "…wanted to be just like [Dexter]." from the Conley record, a hard-cut montage of the five works' key art with each case's place and year, and FIVE REAL CASES. ONE QUESTION. Quotes are text only: no voice reads a real person's words. Ryan narrates one new line over the montage and the card, "Five real cases where fiction ended up in court. And one question." (block 00.0, 2 takes, 148 credits). Block 00.1 moves from 00:12 to 00:16; nothing after 00:38 moves. Photos recorded as found via Google image search (Chrome), fair use your decision. |

## Decisions

| # | Decision | State |
|---|---|---|
| 1 | Narration voice | **Ryan – American Documentary Narrator** (your pick). |
| 2 | ElevenLabs budget | **Standard**, about 34,000 credits. |
| 3 | MG06 screens, projector, controller, city | Layered 2.5D graphics plus 1958 projection-booth photos (P08, P14; V01 could not be downloaded), not full 3D. |
| 4 | Music | You pick 5–7 tracks (YouTube Audio Library, Freesound CC0 / CC BY); I cut and mix. No generated music. |
| 5 | Where the files live | Repo is **public**. Court text (PD), ledgers and committed photos are fine there; narration audio is git-ignored, so keep the chosen takes in your Drive or Git LFS. Natural Earth re-downloads from `assets.json`. |
| 6 | Getting the master out | Final render and assembly on your computer, or a smaller review copy from here. |

## Build method (lean)

About 8 parameterised templates: chapter card (MG05), court page with lit passages (MG02), map zoom (MG01),
timeline (MG03), claim/proof panel (MG04), labelled photo, footage in a TV or projector frame, titles and credits.
Each chapter is a shot list in `shots/NN-name.json` (shot, template, parameters, source IDs, cue word);
`python3 tools/build_chapter.py films/when-fiction-becomes-reality NN --check` turns it into the chapter's
HyperFrames project and re-times it whenever a take, the text or the list changes. Cues are words in the
chosen take ("01.3@A transcript"), found through its Whisper word timings, so cuts land on the words. Scripts check every
on-screen name and date against `SOURCES.md`, title-safe margins and loudness; I review one contact sheet per
chapter. Four approvals: facts, voice, a sample sequence, the final cut.

## Facts: what the check found

The full register is `SOURCES.md`. Settled in session 1:

- **"Benjamin Darrus"** (05.2): the Louisiana courts print *Darrus*; the narration keeps it (press often writes *Darras*).
- **Draper's conspiracy conviction overturned in 2011** and **Adamcik substitute opinion, January 2012** (01.4): confirmed in D02 and D01.
- **Byers 2002** (05.4): confirmed in D08, with the writ denied by the Louisiana Supreme Court in October 2002.
- **The Town: three of four excerpts, 67 seconds; one judge's concurrence** (04.3–04.4): confirmed in D06.

Still open, and the blocks that wait for them:

- **D05 *People v. Henning*** (00.2's California sentence, 03.1–03.5, the "San Andreas, 2004" caption).
- **Draper's conviction year** (S42, the "2007 convictions" card): a source, or the card reads "2007: Adamcik convicted".

Only one block is tight: 00.3, the central question (19 words in 8 s, 142 wpm).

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

With the lean build chosen (above): about 900–1,100 steps, 55–100 M input and 0.5–0.7 M output tokens,
about **$40–70** at Opus 5.5 API rates, in 6 sessions and 8–10 hours of my working time.

How to bring it down:

- One session per chapter keeps the context small. This is already in the plan, and it's the biggest saving.
- Review frames as contact sheets (12 frames in one image), not one by one.
- Build each graphic once and parameterise it: one chapter card, one court-page camera, one map.
- Approve the look on the first chapter, so the other six repeat it with no new design rounds.
- Mechanical sessions (downloads, renders, captions) can run on Sonnet 5.5 if you switch the model for them.

## Schedule (lean)

| Session | Work |
|---|---|
| 1 | Set-up, downloads, fact check, auditions ★ (done) |
| 2 | Name test, final read (31 blocks × 2 takes), Whisper check, shot lists |
| 3 | Templates and the sample sequence ★ |
| 4 | All seven chapters, draft render, previews ★ |
| 5 | Fixes and the sound mix with your music |
| 6 | Final render, master, captions, YouTube description ★ |

Blocks 00.2 and 03.1–03.5 wait for D05; record them before the credits renew on 2026-12-17.
