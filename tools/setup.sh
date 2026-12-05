#!/usr/bin/env bash
# Install the documentary toolchain that the skills cannot install themselves:
#   OpenAI Whisper (transcription), Manim Community (`manim`), ManimGL (`manimgl`),
#   system libraries for them, and optionally Kokoro for free local scratch narration.
# Safe to re-run. Node 22.19+ is needed separately for HyperFrames and Remotion.
#
#   tools/setup.sh              # Whisper + Manim CE + ManimGL
#   tools/setup.sh --with-tts   # also Kokoro TTS (used by `hyperframes tts`)
set -euo pipefail

WITH_TTS=0
for arg in "$@"; do
  case "$arg" in
    --with-tts) WITH_TTS=1 ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done

SUDO=""
[ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null && SUDO="sudo"

if command -v apt-get >/dev/null; then
  echo "==> System libraries (ffmpeg, cairo, pango, EGL, Xvfb)"
  $SUDO apt-get update -qq
  DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq \
    ffmpeg libcairo2-dev libpango1.0-dev pkg-config libegl1 xvfb >/dev/null
elif command -v brew >/dev/null; then
  echo "==> System libraries via Homebrew"
  brew install ffmpeg cairo pango pkg-config
else
  echo "!! Install ffmpeg, cairo, pango and pkg-config with your package manager, then re-run." >&2
fi

PIP=(python3 -m pip install -q)
if ! python3 -c "import torch" 2>/dev/null; then
  if command -v nvidia-smi >/dev/null || [ "$(uname)" = "Darwin" ]; then
    echo "==> PyTorch"
    "${PIP[@]}" torch
  else
    echo "==> PyTorch (CPU build, much smaller than the CUDA one)"
    "${PIP[@]}" --index-url https://download.pytorch.org/whl/cpu torch
  fi
fi

echo "==> Whisper, Manim Community, ManimGL"
"${PIP[@]}" openai-whisper manim manimgl

if [ "$WITH_TTS" = 1 ]; then
  echo "==> Kokoro TTS"
  "${PIP[@]}" kokoro-onnx soundfile
fi

echo "==> Check"
for cmd in ffmpeg ffprobe whisper manim manimgl node; do
  if command -v "$cmd" >/dev/null; then printf '  ok       %s\n' "$cmd"; else printf '  MISSING  %s\n' "$cmd"; fi
done
command -v xvfb-run >/dev/null && echo "  ok       xvfb-run (headless ManimGL: xvfb-run -a manimgl ...)"
node -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||(a===22&&b>=19)?0:1)' 2>/dev/null \
  || echo "  !! Node 22.19 or newer is needed for HyperFrames"
