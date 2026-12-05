# Long-form production

A HyperFrames film is built for about 15–90 s at a time. A documentary runs minutes to an hour,
so it is built as chapters: separate HyperFrames projects that share one `SPEC.md`, render
independently, and are joined by `tools/assemble.py`.

## Chapters

- 1–4 minutes each, named `NN-short-name` (`01-cold-open`, `02-the-flood`). The number sets the
  order in the master. The name becomes the YouTube chapter title.
- Inside a chapter, one sub-composition per scene (`/hyperframes` "Keep it editable"). Scene
  boundaries follow the beats in `SCRIPT.md`.
- Building a chapter with more than about six scenes: give each worker two or three scenes and
  start them together (`/hyperframes` `references/film.md` → Script and pacing).
- Shared look: copy the palette, fonts and title/label/lower-third components from the first
  finished chapter into the next, rather than redrawing them. Fonts go in each chapter's
  `assets/fonts/`.
- Copy the media a chapter uses into that chapter's `assets/`. Or ingest it with
  `npx hyperframes media-use resolve --type <type> --from <file> --project <chapter>`, which also
  records it in the chapter's media ledger. Rendering never fetches from outside the chapter folder.
  Asset paths are `assets/...` (no leading `/`).

## Segments from other engines

Prefer building inside the chapter: one timeline, one review loop. HyperFrames hosts GSAP, SVG,
Lottie, canvas, Three.js and shaders (`/hyperframes` `references/runtimes.md`). Make a segment in
`films/<slug>/segments/<engine>-<name>/` only when the work needs its own engine. Render it at the
film's size and frame rate, then place the result as a `<video>` clip with `data-start` and
`data-duration`.

| Engine | Render | Notes |
|---|---|---|
| Manim Community (`/manim`) | `manim -qh --fps 24 scene.py Name` → `media/videos/scene/1080p24/Name.mp4` | `-t` renders a transparent `.mov` (qtrle) for overlays |
| ManimGL (3b1b) | `xvfb-run -a manimgl scene.py Name -w --hd` → `videos/Name.mp4` | Set the frame rate in `custom_config.yml` (`camera:` / `fps: 24`): the `--fps` flag crashes in 1.7.2. Drop `xvfb-run` on a desktop |
| Remotion (`/remotion-best-practices`) | `npx remotion render <CompositionId> out.mp4` | Scaffold with `/remotion-create`. `/remotion-to-hyperframes` ports a composition into a chapter instead |
| Canvas films (`/javascript-animation`, `/generative-illustration`, `/talking-head-b-roll`) | each skill's own render script | Self-contained HTML can often go straight into a chapter scene instead |
| Lower thirds (`/lower-thirds`) | WebM with alpha, or ProRes 4444 `.mov` | Lay over interview footage. Or build them in the chapter as a reusable scene |

Name the rendered file after the beat it fills (`02.04-flow-equation.mp4`). Log generated or
third-party content in `RIGHTS.md`.

## Sound

- Narration and interview bites are separate `<audio>` elements with `id`s. A `<video>` keeps its
  own sound only with `data-has-audio="true"`.
- Music sits around 0.14 volume under a voice (`/hyperframes` `references/sound.md`). Duck it
  further under interview bites, and let it come up in the pauses after a turn.
- Lay room tone under interview cuts so the background never drops out. Use J and L cuts (sound
  leads or trails the picture) between interview and narration (`/beat-sync-editing`).
- Music across a chapter boundary: end each chapter's bed on a phrase with a 1.5 s fade, or score
  the boundary so the next chapter's bed starts on the cut. `/soundtrack` checks that cuts land and
  that loudness does not jump.
- `tools/assemble.py` normalises the whole programme: web −14 LUFS, EBU −23, ATSC −24, all with a
  true-peak ceiling. Mix the chapters to sound right relative to each other, and let the
  assembler set the absolute level.

## Rendering

- While iterating: `npx hyperframes render --quality draft`, or `--start` / `--end` for one beat.
- Delivery: `--quality delivery`, one chapter at a time, written to
  `films/<slug>/renders/chapters/NN-name.mp4`.
- A chapter longer than the tool timeout renders detached (`/hyperframes-cli` → Render where).
- Before assembling, check that each chapter file is non-empty, has the film's size and frame
  rate in `ffprobe`, and has the expected duration. Look at frames at its start, middle and end.

## Assembly

```bash
python3 tools/assemble.py films/<slug>                         # web master, -14 LUFS
python3 tools/assemble.py films/<slug> --loudness ebu --prores  # broadcast mezzanine
python3 tools/assemble.py films/<slug> --inputs a.mp4 b.mp4    # explicit order
```

The assembler conforms every chapter to one size, frame rate and 48 kHz stereo (adding silence to
a chapter that has none), measures loudness and applies it linearly, then reports the measured
result. It writes `renders/<slug>_master.mp4` (or `.mov`) and `renders/youtube-chapters.txt`.
YouTube needs at least three chapters of 10 s or more, the first at 00:00.

## Captions

- Build the master `.srt` from the final narration and interview transcripts
  (`tools/transcribe.py` writes `.srt` beside each file), offset to each chapter's start in the
  master, or by transcribing the master itself.
- Proofread every name, place and number in the `.srt` against `SOURCES.md`. Whisper guesses
  spellings, so `--prompt "names"` helps.
- Ship a sidecar `.srt` for the long form. Burn captions in only on vertical cutdowns
  (`/caption-animation`).
