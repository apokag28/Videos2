# Videos2

A documentary studio for Claude Code. Ask Claude for a documentary, mini-doc,
docuseries episode or video essay, and the project's `documentary` skill runs the
whole pipeline. It writes the brief, builds a fact-checked sources ledger, transcribes
interviews, works out the story, writes the script, sets the look and sound, makes
scratch narration, builds each chapter, reviews it, masters the film and prepares
delivery. Each step uses one of the 78 installed video skills.

## Quick start

```bash
tools/setup.sh --with-tts                                   # Whisper, Manim, ManimGL, Kokoro TTS
python3 tools/new_film.py the-dam --title "The Dam"         # scaffold films/the-dam/
```

Then ask Claude: *"Make a 10-minute documentary about the building of the Hoover Dam."*

| Path | What it is |
|---|---|
| `CLAUDE.md` | Studio defaults (1080p24, −14 LUFS web master, free tools first) and standing rules |
| `.claude/skills/documentary/` | The pipeline skill: `SKILL.md`, standards, forms, long-form workflow, skill map, templates |
| `films/<slug>/` | One film: `BRIEF.md`, `SOURCES.md`, `SCRIPT.md`, `RIGHTS.md`, raw material, `chapters/`, `segments/`, `renders/` |
| `tools/new_film.py` | Create a film folder from the templates |
| `tools/transcribe.py` | Whisper → timecoded `.md`, `.srt`, HyperFrames `.words.json`, Remotion `.captions.json` |
| `tools/assemble.py` | Chapter renders → one master: conformed, loudness-normalised (web/EBU/ATSC), YouTube chapter list |
| `tools/setup.sh` | Install the Python toolchain and system libraries (safe to re-run) |

Each chapter is a HyperFrames project. Manim, ManimGL and Remotion sequences are
rendered as segments and placed into chapters. Video and audio under `films/` are
git-ignored, so keep originals backed up elsewhere.

## Installed skills (78 + `documentary`)

| Source | Skills |
|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`, `figma`, `remotion-to-hyperframes`, `slideshow` |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) (published as `remotion-dev/skills`) | `remotion-best-practices`, `remotion-captions`, `remotion-create`, `remotion-docs`, `remotion-elements`, `remotion-interactivity`, `remotion-license`, `remotion-maps`, `remotion-markup`, `remotion-multimedia`, `remotion-render`, `remotion-saas`, `remotion-studio`, `remotion-upgrade` |
| [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills): all 19 `iart-ai/*` packs it indexes | `tiktok-video-skills`, `text-message-video-skills`, `youtube-video-skills`, `ecommerce-video-skills`, `ad-video-skills`, `data-animation-skills`, `explainer-video-skills`, `map-animation-skills`, `web-animation-skills`, `motion-design-skills`, `kinetic-typography-skills`, `freelance-motion-skills`, `webgl-animation-skills`, `manim-skills`, `generative-illustration-skills`, `javascript-animation-skills`, `lower-thirds-skills`, `b-roll-skills`, `talking-head-skills` (55 skills) |

Each skill's source repository and commit are recorded in `skills-lock.json`.

Notes:

- `lower-thirds` exists in both `tiktok-video-skills` and `lower-thirds-skills`.
  The version from `lower-thirds-skills` is installed because it is the more complete one.
- `product-demo-video` (from `ecommerce-video-skills`) was copied in by hand.
  The upstream frontmatter is invalid YAML because of an unquoted `: ` in the
  description, so the `skills` CLI skips it. The only change is that its
  `description` is quoted. Because it is not in `skills-lock.json`,
  `skills update` will not update it.

### Updating

```bash
npx skills update -p -y     # refresh everything recorded in skills-lock.json
npx skills list             # see what is installed
```

## Tools without skills

[openai/whisper](https://github.com/openai/whisper) and
[3b1b/manim](https://github.com/3b1b/manim) are Python libraries and contain no
agent skills. `tools/setup.sh` installs them together with Manim Community, which is
the version the `manim` skill uses, and their system libraries.

- `python3 tools/transcribe.py interview.mp4 --model small --language en`: transcription.
  Model weights download on first use from `openaipublic.azureedge.net`.
- `xvfb-run -a manimgl scene.py Scene -w --hd`: 3Blue1Brown's ManimGL
  (`from manimlib import *`). It needs a display, and `xvfb-run` provides one on a
  headless machine. Set the frame rate in `custom_config.yml` (`camera:` / `fps: 24`),
  because the `--fps` flag crashes in 1.7.2.
- `manim -qh --fps 24 scene.py Scene`: Manim Community (`from manim import *`).
