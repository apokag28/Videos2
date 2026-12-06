# Videos2

Videos made with [Remotion](https://www.remotion.dev/).

## Commands

```bash
npm install                                   # install dependencies
npm run studio                                # open the Remotion Studio preview
npx remotion render HelloWorld out/hello.mp4  # render a video to out/
```

Compositions are registered in `src/Root.tsx`.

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
