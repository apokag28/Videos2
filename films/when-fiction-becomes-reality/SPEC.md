# When Fiction Becomes Reality: look and sound

One spec for all seven chapters. The templates in `build/templates.py` implement it; change a value here and in
`build/templates.py` together. Look: **A · Evidence Room** (chosen 2026-12-06 from three style-frame directions in
`look/styleframes/`): court papers under a desk lamp, amber highlighter, condensed headlines.

## Frame

- 1920×1080, 24 fps, Rec.709 SDR. Title-safe 80 % for narration-critical type; labels sit at the top left
  (x 96, y 64), inside action-safe.
- Ground: obsidian `#08090a`, never pure black except the cold open and the last two seconds.
- A vignette on every shot and film grain over everything at 10 % opacity. Photos are graded in Python (PIL) when
  the chapter is built, never with CSS filters.
- Documents lie on a desk: tilted (`perspective 2600px, rotateX 7°, rotateZ −1.6°`), lit by a warm lamp pool.

## Palette

| Token | Value | Use |
|---|---|---|
| `OBS` | `#08090a` | ground |
| `CHAR` | `#161718` | panels, desk, shadows |
| `PAPER` | `#ece6da` | type, documents, lines |
| `P2` | paper at 64 % | secondary type |
| `P3` | paper at 20 % | rules, grid lines, inactive marks |
| `AMBER` | `#e2a948` | label kicks, highlighter, map outline and pin, the active node |
| `RED` | `#b0463a` | one rule per chapter card; REC dot only |

No other hues except the faded ones inside archive photos and the viewfinder's meters.

## Type

Fonts are bundled in `build/fonts/` (woff2, SIL OFL) and copied into each chapter's `assets/fonts/`, so renders never
fall back to system faces.

| Role | Face | Size / weight | Case and tracking |
|---|---|---|---|
| Chapter titles | Oswald | up to 300 px / 700 | uppercase |
| Headings, label titles, names | Oswald | 42 px (labels), 84 px (big labels) / 500–600 | uppercase; 0.02–0.06 em |
| Label kicks, dates, case numbers | IBM Plex Mono | 28 px / 400–500 (credits 18 px) | uppercase; 0.12–0.26 em |
| Body, subtitles | Inter | 30–46 px / 400–600 | sentence case |

28 px is the floor for anything a viewer must read; only photo and map credits go smaller (18 px, repeated in the
end credits and the description). Type never sits on a document's text: document scenes carry a deep top scrim
under their label.

## Masking court pages

Pages with violent detail are isolated: everything outside the quoted passage is replaced by an anisotropic smear
(the page squeezed to 1/64 width and back), so the lines read as grey bars and no word is recoverable at full
resolution. The quoted passage stays whole and verbatim, then takes the amber highlighter.

## Motion

- Camera: one slow move per shot, `sine.inOut`. Documents push 4–8 % over the shot; photos 2–3 %; maps zoom as
  the narration names the place. No shake, no whip pans, no zoom faster than 10 % a second.
- Type in: 0.9 s, `power3.out`, opacity 0→1 with 24 px rise or a horizontal mask wipe for titles. Type out: 0.6 s
  fade. Staggers 0.12 s per line.
- Passage light: the lamp narrows onto the passage, then the amber highlighter sweeps across it (scaleX) at the
  narration cue.
- Cuts land on the first word the shot illustrates (cue minus 0.4 s). Dissolves of 0.5 s between shots; hard cuts
  only where the script asks (cold open → D06).
- Nothing flashes more than 3 times a second.

## Labels (always visible while their image is)

Top left: an amber IBM Plex Mono kick (`COURT RECORD`, `LOCATION`, `ARCHIVE PHOTO`, `MAP`, `ILLUSTRATION`), an Oswald
title, then a Plex Mono detail line. Credits 18 px bottom right.

- Location photos: `LOCATION` · `NEAR POCATELLO, IDAHO` · `2022 — NOT THE SCENE`
- Court pages: `COURT RECORD` · `STATE V. ADAMCIK` · `IDAHO SUPREME COURT · 2012 · P. 6`
- Archive photos: `ARCHIVE PHOTO` · `A PROJECTION BOOTH` · `1958`
- Illustrations: `ILLUSTRATION` · `RECORDINGS REFERENCED IN COURT` (wording from the script per shot)
- Maps: `MAP` · place; credit `Made with Natural Earth`

## Subtitles

Burned into the picture (the person's choice, 2026-12-06), and an `.srt` sidecar is still written for every
chapter and the master. Inter 600, 44 px, white on a dark plate (`#08090a` at 72 %), centred, 60 px from the
bottom. At most two lines of 42 characters, 1.2–6.5 s each, split at sentences first, then at punctuation, the
narrator's pauses and conjunctions, never inside a name.

## Chapter cards (MG05), 9 s, no narration

Evidence-room card: amber `CHAPTER I` kick with a red rule, the title in Oswald through a horizontal wipe, the
subtitle and place in Plex Mono, a large outline numeral behind, a slow lamp beam. One low impact under the title.

## Sound

Narration: Ryan (ElevenLabs), centred, sentence gaps of at least 0.65 s. Music (CC BY tracks, `RIGHTS.md` M01–M06)
sits about 12 dB under the voice, measured per narration block and ducked with 0.8 s attack and 2 s release; in
holds without narration it comes up to −25 LUFS. One low impact per chapter card; no horror stings, heartbeats or
screams. Master −14 LUFS integrated, −1 dBTP: one gain to −14 LUFS and a 4×-oversampled lookahead
true-peak limiter at −1.5 dBTP (`tools/assemble.py`), so the AAC encode stays under −1 dBTP. No dynamic
loudness riding. Music cues start at their first note (no leading silence), and the film's last cue fades over 8 s. The cold open is the one denser passage: an impact on each quotation
and on the closing card, a short hit (`hit`) on each poster cut, and a noise riser (`riser`) into the montage and
into the card.

## Cold open (Prologue 00:00–00:14, added 2026-12-06)

Before the first word of narration: (1) Q1 as text, word by word, *Scream* in amber, dated and attributed under a
rule; (2) hard cut to the inner quotation of Q2, *[Dexter]* in amber; (3) hard-cut montage of the five works' key
art (0.79 s each, under two cuts a second) in the cinematic grade, each with the real case's place in paper and year
in amber; (4) FIVE REAL CASES. / ONE QUESTION. Ryan (block 00.0) speaks over (3) and (4): "Five real cases where fiction
ended up in court. And one question." The montage cuts in on "Five", the card on "And", ONE QUESTION. is written on
with "one question", then a silent beat and a hard cut to the cinema illustration as block 00.1 begins. Quotations
are text only: no voice, synthetic or otherwise, reads a real person's words. `hook` template (quote, montage, card).

## People and key art (added 2026-12-06)

- `person` template: the photograph whole, as a print with a 12 px paper border, over its own enlargement blurred
  into the room; the name written on (left-to-right wipe and slide, amber rule, one mono detail line) on the word
  the narration says it. Victims (look N): natural colour, a softer name in Oswald 400 with a pale rule; memorial
  reprise at each chapter's reflection. Defendants and investigative stills (look A): the film's grade. Two
  people's photographs never dissolve into each other: hard cut, and the second print mirrored (`layout: left`).
- Evidence stills: callouts in mono with amber leader lines, wording only from the court record.
- `poster` template: posters and key art in the darker cinematic grade (look C), as a print at right with title,
  year and maker at left; landscape game artwork full frame, anchored at the top so the logo is never cropped.
  Credit line bottom right (`KEY ART © …`).

## Banned

Fake headlines, invented evidence, game
interfaces, blood, red flashes, glitch transitions, typewriter sound on every word, heavy drop shadows on type.
