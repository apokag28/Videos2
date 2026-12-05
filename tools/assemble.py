#!/usr/bin/env python3
"""Assemble chapter renders into one documentary master.

Chapters are joined in file-name order (01-cold-open.mp4, 02-..., ...) from
<film>/renders/chapters/, or in the order given with --inputs. Every chapter is
conformed to one size, frame rate and audio format (a chapter with no audio gets
silence), then the whole programme is loudness-normalised in two passes.

Writes:
  <film>/renders/<slug>_master.mp4   (or .mov with --prores)
  <film>/renders/youtube-chapters.txt   "00:00 Cold open" lines for the description

Usage:
  tools/assemble.py films/<slug> [--loudness web|ebu|atsc|none]
                    [--size 1920x1080] [--fps 24] [--prores] [--inputs a.mp4 b.mp4 ...]

Loudness targets (integrated / true peak):
  web  -14 LUFS / -1 dBTP   YouTube, Vimeo, social (default)
  ebu  -23 LUFS / -1 dBTP   EBU R128 broadcast
  atsc -24 LKFS / -2 dBTP   US broadcast (ATSC A/85)
"""

import argparse
import glob
import json
import os
import re
import subprocess
import sys

TARGETS = {"web": (-14, -1), "ebu": (-23, -1), "atsc": (-24, -2)}


def run(cmd, capture=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-4000:])
        sys.exit(f"Command failed: {' '.join(cmd[:6])} ...")
    return r.stderr if capture else r.stdout


def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
               "-of", "json", path])
    info = json.loads(out)
    has_audio = any(s.get("codec_type") == "audio" for s in info.get("streams", []))
    return float(info["format"]["duration"]), has_audio


def chapter_title(path):
    name = os.path.splitext(os.path.basename(path))[0]
    name = re.sub(r"^\d+[-_ .]*", "", name).replace("-", " ").replace("_", " ").strip()
    return name[:1].upper() + name[1:] if name else os.path.basename(path)


def yt_time(seconds):
    s = int(seconds)
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film", help="film folder, e.g. films/the-dam")
    p.add_argument("--loudness", choices=["web", "ebu", "atsc", "none"], default="web")
    p.add_argument("--size", default="1920x1080")
    p.add_argument("--fps", default="24")
    p.add_argument("--prores", action="store_true", help="ProRes 422 HQ .mov mezzanine instead of H.264")
    p.add_argument("--inputs", nargs="+", help="chapter files in order (default: renders/chapters/*.mp4|mov)")
    args = p.parse_args()

    film = args.film.rstrip("/")
    slug = os.path.basename(os.path.abspath(film))
    renders = os.path.join(film, "renders")
    inputs = args.inputs or sorted(
        glob.glob(os.path.join(renders, "chapters", "*.mp4")) + glob.glob(os.path.join(renders, "chapters", "*.mov"))
    )
    if not inputs:
        sys.exit(f"No chapter renders found in {renders}/chapters/. Render each chapter there first.")
    w, h = args.size.lower().split("x")
    os.makedirs(renders, exist_ok=True)

    cmd = ["ffmpeg", "-y", "-v", "error"]
    filters, concat_in, chapters, t = [], [], [], 0.0
    for i, path in enumerate(inputs):
        duration, has_audio = probe(path)
        cmd += ["-i", path]
        chapters.append((t, chapter_title(path)))
        t += duration
        filters.append(
            f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black,"
            f"setsar=1,fps={args.fps},format=yuv420p,trim=duration={duration:.3f},setpts=PTS-STARTPTS[v{i}]"
        )
        if has_audio:
            filters.append(
                f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
                f"apad,atrim=duration={duration:.3f},asetpts=PTS-STARTPTS[a{i}]"
            )
        else:
            filters.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={duration:.3f}[a{i}]")
        concat_in.append(f"[v{i}][a{i}]")
    filters.append(f"{''.join(concat_in)}concat=n={len(inputs)}:v=1:a=1[v][a]")

    joined = os.path.join(renders, f".{slug}_joined.mkv")
    cmd += ["-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p",
            "-c:a", "pcm_s24le", joined]
    print(f"Joining {len(inputs)} chapters ({yt_time(t)}) ...")
    run(cmd)

    ext = "mov" if args.prores else "mp4"
    master = os.path.join(renders, f"{slug}_master.{ext}")
    vcodec = (["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"] if args.prores
              else ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
    acodec = ["-c:a", "pcm_s24le"] if args.prores else ["-c:a", "aac", "-b:a", "320k"]

    if args.loudness == "none":
        afilter = []
    else:
        target_i, target_tp = TARGETS[args.loudness]
        base = f"loudnorm=I={target_i}:TP={target_tp}:LRA=20"
        print(f"Measuring loudness (target {target_i} LUFS, {target_tp} dBTP) ...")
        log = run(["ffmpeg", "-v", "info", "-nostats", "-i", joined, "-map", "0:a",
                   "-af", base + ":print_format=json", "-f", "null", "-"], capture=True)
        m = json.loads(log[log.rindex("{"): log.rindex("}") + 1])
        if float(m["input_i"]) < -70:  # '-inf' parses too: a silent programme
            print("!! The programme is silent or nearly so: loudness left as it is.")
            args.loudness, afilter = "none", []
        else:
            afilter = ["-af", f"{base}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
                              f"offset={m['target_offset']}:linear=true,aresample=48000"]
    run(["ffmpeg", "-y", "-v", "error", "-i", joined, *vcodec, *afilter, *acodec, "-ar", "48000", master])
    os.remove(joined)

    if args.loudness != "none":
        log = run(["ffmpeg", "-v", "info", "-nostats", "-i", master, "-map", "0:a",
                   "-af", "ebur128=peak=true", "-f", "null", "-"], capture=True)
        summary = log[log.rfind("Summary:"):]
        li = re.search(r"I:\s+(-?[\d.]+) LUFS", summary)
        tp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)
        print(f"Master loudness: {li.group(1) if li else '?'} LUFS integrated, "
              f"{tp.group(1) if tp else '?'} dBTP true peak (measured, not listened to)")

    with open(os.path.join(renders, "youtube-chapters.txt"), "w", encoding="utf-8") as f:
        for start, title in chapters:
            f.write(f"{yt_time(start)} {title}\n")
    short = [c for c, (s, _) in enumerate(chapters)
             if (chapters[c + 1][0] if c + 1 < len(chapters) else t) - s < 10]
    note = "" if len(chapters) >= 3 and not short else " (YouTube needs 3+ chapters of 10 s or more)"
    print(f"Wrote {master}\nWrote {os.path.join(renders, 'youtube-chapters.txt')}{note}")


if __name__ == "__main__":
    main()
