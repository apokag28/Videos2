# Videos2

Videos made with [Remotion](https://www.remotion.dev/).

## SILOTT WORLD production system

`CLAUDE.md` holds the production rules (visual language, accuracy, workflow).

- `episodes/<episode-id>/`: brief, script, scenes.json, storyboard, claims, assets and edit list. Copy `episodes/_template/` to start one.
- `src/components/`: theme tokens, fonts and reusable components.
- `src/episodes/<episode-id>/`: episode compositions, registered in `src/Root.tsx`.
- `public/assets/<episode-id>/`: verified media and audio. `public/fonts/`: bundled fonts.
- `renders/previews/` and `renders/final/`: outputs (not committed to git).

## Commands

```bash
npm install                                          # install dependencies
npm run studio                                       # open the Remotion Studio preview
scripts/render-scene.sh <episode> <scene> preview    # 960x540 review render
scripts/render-scene.sh <episode> <scene> stills     # start, middle and end frames
scripts/render-scene.sh <episode> <scene> final      # final export, never overwrites
```

## Other tools

- **HyperFrames**: `npx hyperframes` (HTML-to-video)
- **ManimGL** (3Blue1Brown): `xvfb-run -a manimgl scene.py SceneName -w`
- **Manim Community**: `manim -qh scene.py SceneName`
- **Whisper**: `whisper audio.mp3 --model small`

The Python tools are not saved in the repo. In a fresh environment, install them with
`scripts/setup-tools.sh`.

## Skills

`.claude/skills/` holds 79 Claude Code skills from
[Remotion](https://github.com/remotion-dev/remotion/tree/main/packages/skills),
[HyperFrames](https://github.com/heygen-com/hyperframes/tree/main/skills) (v0.10.15) and the
19 [iart-ai motion-skills](https://github.com/iart-ai/motion-skills) packs.
