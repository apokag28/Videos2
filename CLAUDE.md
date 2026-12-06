# Videos2

Video projects. Installed tools:
- Remotion (`npx remotion`), compositions in `src/Root.tsx`.
- HyperFrames CLI (`npx hyperframes`).
- ManimGL, 3Blue1Brown's Manim (`manimgl`, `from manimlib import *`).
- Manim Community Edition (`manim`, `from manim import *`). The `manim` skill targets this one.
- OpenAI Whisper (`whisper`), CPU only: prefer the `tiny`, `base` or `small` models.

Notes:
- ManimGL needs a display. Run it as `xvfb-run -a manimgl scene.py SceneName -w`.
- LaTeX is not installed, so `Tex`/`MathTex` will fail until texlive is added.
- In a fresh container where these tools are missing, run `scripts/setup-tools.sh`.
- Skills live in `.claude/skills/` (Remotion, HyperFrames and iart-ai motion-skills packs).
  `tiktok-lower-thirds` is the tiktok-video-skills `lower-thirds` skill, renamed to avoid a clash.
