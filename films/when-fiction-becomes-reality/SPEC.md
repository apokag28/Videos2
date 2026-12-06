# When Fiction Becomes Reality: look and sound

One spec for all seven chapters. The templates in `build/templates.py` implement it; change a value here and in
`build/templates.py` (`STYLE`) together. Source: the production script's design system (p. 3), made measurable.

## Frame

- 1920×1080, 24 fps, Rec.709 SDR. Title-safe 80 % (192 px left and right, 108 px top and bottom): all type sits
  inside it. Action-safe 90 % for everything else that matters.
- Ground: obsidian `#090c0e`, never pure black except the cold open and the last two seconds.
- A soft vignette on every graphic shot (edges −18 % luminance). Film grain on top of everything at 5 % opacity,
  re-seeded 12 times a second. Footage gets its grade and grain through `media-treatment`, never CSS filters.

## Palette

| Token | Value | Use |
|---|---|---|
| `--obsidian` | `#090c0e` | ground |
| `--charcoal` | `#282d2f` | panels, document shadows. Masks are `#15191b`: opaque where they isolate a passage (pages with violent detail: nothing else on the page may be legible at full resolution), 58 % where they only dim |
| `--paper` | `#e4e0d7` | type, documents, lines |
| `--paper-2` | paper at 62 % | secondary type, labels |
| `--paper-3` | paper at 18 % | rules, grid lines, inactive timeline marks |
| `--red` | `#a9544d` | one accent per shot: the lit passage's rule, the active marker, the map pin |

No other hues. No gradients beyond the vignette and document lighting.

## Type

| Role | Face | Size / weight | Case and tracking |
|---|---|---|---|
| Main title, chapter titles | Playfair Display | 96–132 px / 400 | as written; −0.01 em |
| Names in memoriam | Playfair Display | 84 px / 400 | as written |
| Headings, panel words | Inter | 44–64 px / 700 | uppercase; 0.14 em |
| Body, descriptions | Inter | 30–34 px / 400 | sentence case |
| Dates, case numbers, labels, sources | IBM Plex Mono | 28–32 px / 400 (credits 18 px) | uppercase; 0.06–0.1 em |
| Chapter number (background) | Inter | 620 px / 900 | at 12 % opacity |

At most two faces in one shot. Never set type over a document's text unless the document sits behind a mask.

## Motion

- Camera: one slow move per shot, `sine.inOut`. Documents push 4–8 % over the shot; photos 2–3 %; maps zoom as
  the narration names the place. No shake, no whip pans, no zoom faster than 10 % a second.
- Type in: 0.9 s, `power3.out`, opacity 0→1 with 24 px rise or a horizontal mask wipe for titles. Type out: 0.6 s
  fade. Staggers 0.12 s per line.
- Passage light: the mask darkens the page over 0.8 s, then a muted-red rule draws under the lit lines over 0.6 s.
- Cuts land on the first word the shot illustrates (cue minus 0.4 s). Dissolves of 0.5 s between shots; hard cuts
  only where the script asks (cold open → D06).
- Nothing flashes more than 3 times a second.

## Labels (always visible while their image is)

IBM Plex Mono 28 px (the phone-readable floor), `--paper-2`, bottom left at x 192, baseline y 950. Photo and map
credits 18 px bottom right, above the label: they are attribution, repeated in the end credits and description.

- Location photos: `LOCATION · POCATELLO, IDAHO · JANUARY 2009 — NOT THE SCENE`
- Court pages: `COURT RECORD · STATE v. ADAMCIK · IDAHO SUPREME COURT · 2012 · P. 6`
- Illustrations: `ILLUSTRATION — RECORDINGS REFERENCED IN COURT` (wording from the script per shot)
- Footage: `ARCHIVE FOOTAGE · HOW A FILM PROJECTOR WORKS · ENGINEERGUY (CC BY 3.0)`
- Generated or stylised screens and cities: `ILLUSTRATION`

## Chapter cards (MG05), 9 s, no narration

0–1.5 s previous scene to charcoal; 1.5–3 s number at 12 %; 3–4 s `CHAPTER I` letter-spaced 0.6 em; 4–5.5 s
title through a horizontal mask; 5.5–7.5 s subtitle, place and year, camera push 3 %; 7.5–9 s all out. Motifs:
I film-strip edges moving vertically; II translucent court-page layers; III a pixel grid that becomes a document
outline; IV a street grid; V abstract newspaper columns and TV frames (no readable headlines).

## Sound

Narration: Ryan (ElevenLabs), centred, light compression, sentence gaps of at least 0.65 s, peaks −6 dBFS before
mastering. Music 15–22 dB under the voice, ducked by the voice. One low impact per chapter card; paper and
projector textures; no horror stings, heartbeats or screams. Master −14 LUFS integrated, −1 dBTP.

## Banned

Fake headlines, invented evidence, victim portraits, actor likenesses, official logos and key art, game
interfaces, blood, red flashes, glitch transitions, typewriter sound on every word, drop shadows on type.
