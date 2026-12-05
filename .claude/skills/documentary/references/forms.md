# Documentary forms

Use this with `/hyperframes` `references/story.md` when writing the three storylines. That file
gives the general method: a world, a device and a form for each storyline. This one gives the
documentary devices and the visual grammar of each subgenre.

## Story devices

| Device | How it runs | Suits |
|---|---|---|
| In medias res | Open on the most charged moment, then go back to how it came to this | investigative, true crime, disaster |
| The question | Ask one concrete question in the first 20 s, answer it in the last minute, and complicate it in between | explainer, essay, science |
| Follow the inquiry | The viewer follows the search: each source opens the next door | investigative, history mysteries |
| Ticking clock | Count down to an event the viewer knows is coming | disaster, launch, election, trial |
| One object through time | A building, a river, a document, a photograph carries the story across decades | archival, place |
| Parallel lives | Two people or places cut together until they meet | biography, true crime |
| The withheld fact | Hold back one true fact that changes the meaning; reveal it at the turn | profile, true crime |
| Thesis and turn | Argue a position, meet the best counter-evidence, then land where the evidence points | essay, data |

Structure at film scale: cold open (0:30–1:30) → title → setup → complication → turn → resolution
→ reflection. Each chapter ends on an open question or a new fact, so the next one is needed.

## Subgenres

### Archival and historical
- Picture: photos with a slow push or pan (`/photo-slideshow`: from 1.0 to about 1.08 over the
  shot), documents with highlighted lines (`/kinetic-typography`, `/svg-animation`), period film,
  maps of then and now (`/map-animation`), and timelines (`/diagram-animation`, `/chart-animation`).
- Supers: place and year on first appearance of each archive item.
- Grade: match archive within a scene (`/color-motion`, `/media-use` grading). Colourising is
  labelled.
- Sound: period ambience, restrained score, narration-led.

### Investigative and true crime
- Picture: evidence boards and document close-ups, timelines, maps of locations, message threads
  (`/text-message-animation`, labelled "Recreated from ..."), reconstructions (`/threejs-animation`,
  `/generative-illustration`, or the `3d-true-crime` style template in `/style-sampling`, which needs
  HyperFrames Pro), all labelled.
- People: interviews with `/lower-thirds`, anonymised witnesses (blur, voice withheld, never cloned).
- Rules: attribution, right of reply and the dignity rules in `standards.md`.
- Sound: low drones, room tone, silence before reveals.

### Science and explainer
- Picture: fully drawn worlds (`/hyperframes` explainer type; the `animated-science-explainer` style
  template), maths (`/manim`), processes (`/diagram-animation`, `/isometric-animation`), physical
  phenomena (`/particle-system`, `/shader-glsl`, `/threejs-animation`) and hand-drawn passages
  (`/whiteboard-animation`).
- Rule: one concrete example worked through, and analogies marked as analogies. Units on every number.
- Sound: brighter score, sound on every visible action (`/hyperframes` `references/sound.md`).

### Place and nature
- Picture: real imagery of the place. Use footage and baked satellite moves (`/map-animation`,
  `/hyperframes` `references/film.md` → Maps and real places), not vector outlines standing in for
  the place. Slow pacing, few words.
- Sound: ambience carries the film. Narration leaves room for it.

### Profile and biography
- Picture: interviews (`/talking-head-b-roll` for graphics drawn from what is said), personal
  archive (`/photo-slideshow`), quote cards (`/kinetic-typography`; the quote layout in
  `/testimonial-video`), chapters by life stage.
- Rule: the subject's own words over the narrator's wherever possible.

### Essay and data
- Picture: charts (`/chart-animation`), infographics (`/animated-infographic`), kinetic thesis
  lines (`/kinetic-typography`), and collage (the `collage-explainer` style template, or your own
  from `/media-use` cutouts and `/generative-illustration`).
- Rule: show the data's source and date on every chart, and argue only what the data supports.

## Pacing reference

- Narration: about 140 words a minute read by a person, about 130 by local TTS (2.2 words a second).
  A scene of about 19 words runs about 9 s.
- Hold an archive photo 4–8 s, a document 1 s for each 3 words the viewer must read, and a chart
  until its point has been said plus one beat.
- An interview bite runs 5–25 s. Longer than 25 s needs a cutaway.
- Breathe: a 2–4 s pause with music or ambience after each turn in the story.
