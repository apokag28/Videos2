#!/usr/bin/env python3
"""Transcribe interviews, narration or archive audio with OpenAI Whisper.

For each input MEDIA file this writes, next to it (or into --out):

  <name>.md            timecoded transcript for reading and paper edits
  <name>.srt           subtitle sidecar, one cue per Whisper segment
  <name>.words.json    [{text, start, end}] in seconds; HyperFrames imports it:
                       hyperframes transcribe <name>.words.json -d <chapter>
  <name>.captions.json Remotion Caption[] (startMs, endMs, ...)
  <name>.whisper.json  the raw Whisper result

Usage:
  tools/transcribe.py MEDIA [MEDIA ...] [--model small] [--language en]
                      [--speaker "Jane Doe"] [--prompt "Names, jargon"] [--out DIR]

Model guide: tiny/base for drafts, small for most interviews, medium or
large-v3 for hard audio and non-English. Pass --language whenever it is known;
use a multilingual model (not *.en) for anything that is not English.
"""

import argparse
import json
import os
import sys


def timecode(seconds, srt=False):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    if srt:
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    return f"{h:02d}:{m:02d}:{s:02d}"


def write_outputs(result, media, out_dir, args):
    base = os.path.splitext(os.path.basename(media))[0]
    stem = os.path.join(out_dir, base)
    segments = result.get("segments", [])
    words = [w for seg in segments for w in seg.get("words", [])]

    with open(stem + ".whisper.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    with open(stem + ".words.json", "w", encoding="utf-8") as f:
        json.dump(
            [
                {"text": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
                for w in words
                if w["word"].strip()
            ],
            f,
            ensure_ascii=False,
            indent=1,
        )

    # Remotion's Caption type keeps the leading space on each word.
    with open(stem + ".captions.json", "w", encoding="utf-8") as f:
        json.dump(
            [
                {
                    "text": w["word"],
                    "startMs": int(round(w["start"] * 1000)),
                    "endMs": int(round(w["end"] * 1000)),
                    "timestampMs": int(round((w["start"] + w["end"]) * 500)),
                    "confidence": round(w.get("probability", 0.0), 4),
                }
                for w in words
            ],
            f,
            ensure_ascii=False,
            indent=1,
        )

    with open(stem + ".srt", "w", encoding="utf-8") as f:
        n = 0
        for seg in segments:
            text = seg["text"].strip()
            if not text:
                continue
            n += 1
            f.write(f"{n}\n{timecode(seg['start'], True)} --> {timecode(seg['end'], True)}\n{text}\n\n")

    duration = segments[-1]["end"] if segments else 0.0
    low = [w for w in words if w.get("probability", 1.0) < 0.5]
    with open(stem + ".md", "w", encoding="utf-8") as f:
        f.write(f"# Transcript: {os.path.basename(media)}\n\n")
        f.write(f"- Speaker: {args.speaker or 'unlabelled'}\n")
        f.write(f"- Duration: {timecode(duration)}\n")
        f.write(f"- Whisper model: {args.model}, language: {result.get('language', '?')}\n")
        f.write(f"- Low-confidence words (< 0.5): {len(low)}. Check names, numbers and these before quoting.\n\n")
        f.write("Machine transcript. Verify every quote against the audio before it goes in the script.\n\n")
        for seg in segments:
            text = seg["text"].strip()
            if text:
                f.write(f"**[{timecode(seg['start'])}]** {text}\n\n")

    return stem, duration, len(words), len(low)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("media", nargs="+")
    p.add_argument("--model", default="small")
    p.add_argument("--language", default=None, help="e.g. en, es, fr; omit to auto-detect")
    p.add_argument("--speaker", default=None, help="label written into the .md header")
    p.add_argument("--prompt", default=None, help="spellings of names and jargon to bias Whisper")
    p.add_argument("--out", default=None, help="output folder (default: next to each file)")
    args = p.parse_args()

    try:
        import torch
        import whisper
    except ImportError:
        sys.exit("Whisper is not installed. Run tools/setup.sh first.")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = whisper.load_model(args.model, device=device)
    for media in args.media:
        if not os.path.isfile(media):
            sys.exit(f"Not a file: {media}")
        out_dir = args.out or os.path.dirname(os.path.abspath(media))
        os.makedirs(out_dir, exist_ok=True)
        result = model.transcribe(
            media,
            language=args.language,
            initial_prompt=args.prompt,
            word_timestamps=True,
            fp16=(device == "cuda"),
            verbose=None,
        )
        stem, duration, n_words, n_low = write_outputs(result, media, out_dir, args)
        print(f"{media} -> {stem}.{{md,srt,words.json,captions.json,whisper.json}} "
              f"({timecode(duration)}, {n_words} words, {n_low} low-confidence)")


if __name__ == "__main__":
    main()
