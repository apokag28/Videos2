#!/usr/bin/env bash
# Installs the system and Python tools this repo uses (Whisper, ManimGL, Manim Community)
# plus the npm packages. Safe to re-run. Run from the repo root or its parent.
set -euo pipefail
cd "$(dirname "$0")/.."

apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libpango1.0-dev pkg-config xvfb

# CPU-only PyTorch keeps Whisper's install small
pip install -q torch --index-url https://download.pytorch.org/whl/cpu
pip install -q openai-whisper manimgl manim audioop-lts

npm ci
npx remotion browser ensure
