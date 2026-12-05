# Videos2: documentary studio

This repository makes documentaries with Claude Code. For any film about real events, such as a
documentary, mini-doc, docuseries episode or video essay, load the `documentary` skill. It runs
the pipeline (brief → research → story → script → look → narration → picture → review → master →
delivery) and routes each step to one of the 78 installed video skills.

## Layout

- `films/<slug>/`: one folder per film, created by `python3 tools/new_film.py <slug> --title "..."`.
  It holds `BRIEF.md`, `SOURCES.md`, `SCRIPT.md`, `RIGHTS.md`, the raw material, `segments/`,
  and `chapters/NN-name/` (one HyperFrames project per chapter).
- `tools/`: `new_film.py`, `transcribe.py` (Whisper), `assemble.py` (chapters → loudness-normalised
  master), `setup.sh` (toolchain).
- `.claude/skills/documentary/`: this repo's own skill, with templates and references.
- `.claude/skills/<other>/`: installed skills, tracked in `skills-lock.json`. Don't edit them:
  `npx skills update` overwrites them. Put documentary-specific rules in the documentary skill.

## Defaults, unless a film's BRIEF.md says otherwise

- 1920×1080, 16:9, 24 fps (or the frame rate of the dominant source footage). Set the chapter
  root's `data-fps` to it.
- 48 kHz stereo. Web master at −14 LUFS and −1 dBTP. Broadcast at EBU −23 or ATSC −24, set by
  `tools/assemble.py --loudness`.
- Scratch narration from local Kokoro TTS (`bm_george`); the final read is the person's own.
- `.srt` sidecar captions on every master. Burn captions in only on vertical cutdowns.
- Free and local tools only. Paid services (HeyGen, HyperFrames Pro templates, ElevenLabs, fal)
  only when the brief allows them.

## Standards

`.claude/skills/documentary/references/standards.md` is binding. In short:

- No claim without a verified source in `SOURCES.md`.
- Quotes are verbatim and never stitched together.
- Reconstructions, illustrations and AI imagery are labelled on screen.
- No synthetic likeness or voice of a real person.
- Every asset is logged in `RIGHTS.md`.
- Fair use is the person's call.

## Tooling

- In a fresh container, run `tools/setup.sh --with-tts` first. It installs Whisper, Manim
  Community, ManimGL, Kokoro and their system libraries, and is safe to re-run.
- The skills write the HyperFrames CLI as `npx hyperframes <command>`. Run it as
  `node <repo>/.claude/skills/hyperframes/scripts/plugin-cli.mjs <command>` from inside the chapter
  folder. `doctor` checks the machine.
- HyperFrames sends usage telemetry, and its skills ask before the first usage note: honour the
  person's answer. `HYPERFRAMES_NO_TELEMETRY=1` turns telemetry off.
- `python3 tools/transcribe.py <media> --model small --language en` writes `.md`, `.srt`,
  `.words.json` (HyperFrames imports it) and `.captions.json` (Remotion's `Caption[]`).
- ManimGL needs a display. On a headless machine run `xvfb-run -a manimgl ...`, and set the frame
  rate in `custom_config.yml`, because its `--fps` flag crashes.

## Git

- Video and audio files under `films/` are git-ignored, as are renders and `node_modules`. Keep
  original media backed up outside the repo, or move it to Git LFS. Scripts, transcripts, ledgers,
  compositions and images are committed.
- Never commit renders, raw interview media, or anything a release restricts.
