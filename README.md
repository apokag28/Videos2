# Videos2

Video and motion-graphics workspace for Claude Code. Agent skills are installed
at project level in `.claude/skills/` and load automatically when Claude Code
runs in this repository.

## Installed skills (78)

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
agent skills. To install them in a new cloud session or on a Linux machine:

```bash
apt-get install -y libpango1.0-dev libcairo2-dev pkg-config ffmpeg libegl1 xvfb
pip install --index-url https://download.pytorch.org/whl/cpu torch   # CPU-only PyTorch for Whisper
pip install openai-whisper manim manimgl
```

- `whisper audio.wav --model small --language en`: transcription. Model
  weights download on first use from `openaipublic.azureedge.net`.
- `manimgl scene.py Scene -w`: 3Blue1Brown's ManimGL (`from manimlib import *`).
  ManimGL needs a display, so on a headless machine wrap the command in `xvfb-run -a`.
- `manim -qh scene.py Scene`: Manim Community (`from manim import *`). This is
  the version the `manim` skill uses.
