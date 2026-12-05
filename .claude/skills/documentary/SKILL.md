---
name: documentary
description: 'Plan, research, script, build and deliver a documentary, mini-doc, docuseries episode or video essay in this repo, and route each stage to the right installed skill (HyperFrames, Remotion, Manim, maps, charts, archive photos, interviews, captions, sound, delivery). Use for "make a documentary", "a doc about ...", "a mini-documentary", "a documentary episode", "a video essay", "a historical / true crime / science / nature / biography documentary", "turn my research or interviews into a film", or any film about real events that must stand up to a fact check.'
---

# Documentary

A documentary makes claims about the real world, so it has two jobs: hold the viewer, and be right.
The craft skills decide how things look and move. This skill decides what goes in, in what order,
from which source, and which skill builds it. Read `references/standards.md` before writing any
script: it is binding on every film here.

## Where a film lives

`python3 tools/new_film.py <slug> --title "..."` creates `films/<slug>/`:

| Path | Holds |
|---|---|
| `BRIEF.md` | logline, question, audience, runtime, voice, materials, paid services, spec |
| `SOURCES.md` | every claim, quote and number with its source and status |
| `SCRIPT.md` | the film beat by beat: picture, sound, on-screen text, time, source IDs |
| `RIGHTS.md` | every asset's license, every person's release, the credits |
| `STORYLINES.md`, `SPEC.md` | the three storylines and the look-and-sound bible (HyperFrames' story and spec steps) |
| `research/`, `interviews/`, `archive/`, `audio/` | raw material; transcripts sit beside their recordings |
| `segments/<engine>-<name>/` | sequences made outside HyperFrames (Manim, Remotion, a canvas renderer) |
| `chapters/NN-name/` | one HyperFrames project per chapter |
| `renders/` | chapter renders and the master (git-ignored) |

## The pipeline

★ marks a stop for the person's approval. If they asked for no stops, take your own
recommendation at each ★, keep going, and list what you decided at the end.

1. **Brief.** Scaffold the film and fill `BRIEF.md` from what the person said. Ask, in one message,
   only what only they can answer: the topic and angle, the runtime, the platform, who narrates,
   what material they already have, and which paid services they allow (default: none). State
   everything else as assumptions using the defaults in `CLAUDE.md`.
2. **Research.** Build `SOURCES.md` as you read: primary sources first, two independent sources for
   anything surprising or contested, dates and units on every number. Write down what is unknown.
   A gap becomes honest narration ("the records stop here"), never an invented fact.
3. **Material.** Transcribe every recording:
   `python3 tools/transcribe.py films/<slug>/interviews/<file> --model small --language en --speaker "Name" --prompt "names, places, jargon"`.
   Read the `.md` transcripts and pull candidate bites with timecodes into `SCRIPT.md` as a paper
   edit. Check each bite against the audio: low-confidence words are flagged in the header.
   Log archive and footage in `RIGHTS.md` as they come in.
4. **Story ★.** Run the story step of `/hyperframes` (`references/story.md`) at film scale: three
   storylines with different devices and forms, recommendation first, saved as `STORYLINES.md`.
   Documentary devices and the visual grammar of each subgenre are in `references/forms.md`.
5. **Script ★.** Write `SCRIPT.md` beat by beat in the template's format. Chapter targets add up to
   the runtime, and narration stays inside its word budget. Then run the fact pass: every claim,
   number and quote cites a verified row in `SOURCES.md`, every asset has a row in `RIGHTS.md`, and
   every reconstruction, illustration or generated image of real people or events has its label.
   The approved script is the contract for the picture.
6. **Look and sound.** Write one `SPEC.md` for the whole film, following `/hyperframes`
   `references/spec.md`, with `/motion-art-direction`, `/color-motion`, `/shot-composition` and
   `/kinetic-typography`. Every chapter shares it: palette, type, grade, title and chapter cards,
   lower-third style (`/lower-thirds`), depiction labels, caption style (registry block
   `caption-editorial-emphasis` is the documentary default) and music direction.
7. **Narration.** Make a scratch track first, because its timing drives the picture. From the
   chapter folder, run
   `npx hyperframes tts --text-file <chapter-narration.txt> -v bm_george -o ../../audio/narration/NN-scratch.wav`.
   It is free and local (needs `tools/setup.sh --with-tts`), and `--list` shows the voices. Copy
   the track into the chapter's `assets/` as an `<audio>` clip, and transcribe it with
   `tools/transcribe.py` to get its word timings. The final
   read, the person's own or a voice they are authorised to use, replaces the scratch at the same
   cue points. Then transcribe it again for captions.
8. **Picture ★, chapter by chapter.** Create each chapter with the HyperFrames launcher, following
   that skill's rules for running the CLI:
   `npx hyperframes init films/<slug>/chapters/NN-name --skip-skills --skill=hyperframes --non-interactive --resolution landscape`.
   Set the root `data-fps` to the film's frame rate. Import the narration timings with
   `npx hyperframes transcribe <narration>.words.json -d <chapter>`, then build the scenes from
   `SCRIPT.md`, choosing skills from `references/skill-map.md`. Build inside the chapter whenever
   HyperFrames can host it. Make a segment only for Manim, Remotion or a skill with its own
   renderer, render it at the film's size and frame rate, and place it as a `<video>` clip
   (`references/long-form.md`). Then follow the HyperFrames work loop: `check`,
   `snapshot --review`, `REVIEW.md`, and a preview link for the person.
9. **Review.** After HyperFrames' own review, check each chapter's picture against `SOURCES.md`:
   every name, date and number on screen matches, each label is visible for as long as its image,
   map tiles are credited, nothing flashes more than three times a second, and text sits inside
   title-safe. Look at decoded frames at every beat boundary.
10. **Mix and master.** Render each chapter from its folder:
    `npx hyperframes render --quality delivery -o ../../renders/chapters/NN-name.mp4`. Then
    assemble: `python3 tools/assemble.py films/<slug> --loudness web` (`ebu` or `atsc` for
    broadcast, plus `--prores` for a mezzanine file). This joins the chapters, normalises loudness
    in two passes, and writes `youtube-chapters.txt`. Build the `.srt` from the final narration and
    interview transcripts, and proofread every name in it against `SOURCES.md`.
11. **Deliver.** Follow `/video-delivery-specs`: the master, `.srt` captions, and a description
    with a summary, the chapters, the sources from `SOURCES.md` and the credits from `RIGHTS.md`.
    Add a thumbnail, a trailer (`/launch-video` grammar), vertical cutdowns
    (`/short-form-video`) and a premiere countdown (`/countdown-video`) if `BRIEF.md` asks for them.

## Say it plainly

- Report renders, loudness and caption sync as measured, not watched or heard.
- Tell the person every assumption that touches the truth of the film: an uncertain date, a
  disputed figure, a source you could not reach, an asset whose rights are `pending`.
- Paid steps (HeyGen voices, avatars or music, HyperFrames Pro style templates, ElevenLabs, fal) run
  only if `BRIEF.md` allows them. Offer the free route alongside.
