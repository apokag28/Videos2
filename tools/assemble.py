#!/usr/bin/env python3
"""Assemble chapter renders into one documentary master.

Chapters are joined in file-name order (01-cold-open.mp4, 02-..., ...) from
<film>/renders/chapters/, or in the order given with --inputs. Every chapter is
conformed to one size, frame rate and audio format (a chapter with no audio gets
silence), then the programme's sound is mastered: one gain to the loudness target
and a 4x-oversampled lookahead true-peak limiter, LIMIT_MARGIN dB under the
target's true peak so the AAC encode stays inside it. The gain is refined until
the integrated loudness lands within 0.1 LU of the target. (ffmpeg's loudnorm is
not used: when a mix needs its peaks held to reach the target, it falls back to
dynamic mode and rides the gain of the whole programme.)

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
LIMIT_MARGIN = 0.5  # dB of headroom under the target true peak, for the codec's overshoot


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


def loudness(path):
    """Integrated loudness (LUFS) and true peak (dBTP) of a file's audio, measured with ebur128."""
    log = run(["ffmpeg", "-v", "info", "-nostats", "-i", path, "-map", "0:a",
               "-af", "ebur128=peak=true", "-f", "null", "-"], capture=True)
    summary = log[log.rfind("Summary:"):]
    li = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summary)
    tp = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary)
    return (float(li.group(1)) if li else float("-inf")), (float(tp.group(1)) if tp else float("-inf"))


def master_audio(src, out_wav, target_i, target_tp):
    """Gain to target_i, then a true-peak limiter at target_tp - LIMIT_MARGIN (4x oversampled, lookahead,
    delay compensated). Limiting takes a little loudness off, so the gain is refined until it lands."""
    i0, tp0 = loudness(src)
    if i0 < -70:
        return None
    ceiling = 10 ** ((target_tp - LIMIT_MARGIN) / 20)
    gain = target_i - i0
    for _ in range(4):
        chain = (f"volume={gain:.3f}dB,aresample=192000,"
                 f"alimiter=limit={ceiling:.5f}:attack=2:release=80:asc=1:level=0:latency=1,aresample=48000")
        run(["ffmpeg", "-y", "-v", "error", "-i", src, "-map", "0:a", "-af", chain, "-c:a", "pcm_s24le", out_wav])
        i1, tp1 = loudness(out_wav)
        if abs(i1 - target_i) <= 0.1:
            break
        gain += target_i - i1
    return {"input_i": i0, "input_tp": tp0, "gain": gain, "i": i1, "tp": tp1}


def video_format(path):
    """The first video stream's coding parameters, and its frame count."""
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
               "stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,time_base,nb_read_packets",
               "-of", "json", path])
    return json.loads(out)["streams"][0]


def can_copy(fmts, w, h, fps):
    """Chapters can be joined without re-encoding when every one already has the master's picture format and
    all were coded alike (same codec, profile, pixel format, frame rate and time base)."""
    keys = ("codec_name", "profile", "width", "height", "pix_fmt", "r_frame_rate", "time_base")
    first = fmts[0]
    return (all(all(f.get(k) == first.get(k) for k in keys) for f in fmts)
            and first.get("codec_name") == "h264" and first.get("pix_fmt") == "yuv420p"
            and (first.get("width"), first.get("height")) == (int(w), int(h))
            and first.get("r_frame_rate") in (f"{fps}/1", str(fps)))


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
    p.add_argument("--copy-join", action="store_true",
                   help="join matching chapters without re-encoding the picture (untested on a full film)")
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
    fmts = [video_format(path) for path in inputs]
    copy = args.copy_join and not args.prores and can_copy(fmts, w, h, args.fps)
    durations = []
    for i, path in enumerate(inputs):
        duration, has_audio = probe(path)
        if copy:  # frame-exact: the joined picture is the chapters' frames end to end
            duration = int(fmts[i]["nb_read_packets"]) / float(args.fps)
        durations.append(duration)
        cmd += ["-i", path]
        chapters.append((t, chapter_title(path)))
        t += duration
        if copy:
            concat_in.append(f"[a{i}]")
        else:
            concat_in.append(f"[v{i}][a{i}]")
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

    joined = os.path.join(renders, f".{slug}_joined.mkv")
    if copy:  # picture copied through the concat demuxer, sound decoded and joined sample-exact
        listfile = os.path.join(renders, f".{slug}_chapters.txt")
        with open(listfile, "w", encoding="utf-8") as f:
            f.write("ffconcat version 1.0\n")
            for path, d in zip(inputs, durations):
                f.write("file '" + os.path.abspath(path).replace("'", "'\\''") + f"'\nduration {d:.6f}\n")
        filters.append(f"{''.join(concat_in)}concat=n={len(inputs)}:v=0:a=1[a]")
        cmd += ["-f", "concat", "-safe", "0", "-i", listfile, "-filter_complex", ";".join(filters),
                "-map", f"{len(inputs)}:v", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_s24le", joined]
        print(f"Joining {len(inputs)} chapters ({yt_time(t)}), picture copied without re-encoding ...")
        run(cmd)
        os.remove(listfile)
    else:
        filters.append(f"{''.join(concat_in)}concat=n={len(inputs)}:v=1:a=1[v][a]")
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

    sound = []
    if args.loudness != "none":
        target_i, target_tp = TARGETS[args.loudness]
        mastered = os.path.join(renders, f".{slug}_sound.wav")
        print(f"Mastering the sound (target {target_i} LUFS, {target_tp} dBTP, limiter at {target_tp - LIMIT_MARGIN} dBTP) ...")
        m = master_audio(joined, mastered, target_i, target_tp)
        if m is None:
            print("!! The programme is silent or nearly so: loudness left as it is.")
            args.loudness = "none"
        else:
            print(f"  mix {m['input_i']:.1f} LUFS / {m['input_tp']:.1f} dBTP; gain {m['gain']:+.2f} dB "
                  f"-> {m['i']:.1f} LUFS / {m['tp']:.1f} dBTP before encoding")
            sound = ["-i", mastered, "-map", "0:v", "-map", "1:a"]
    run(["ffmpeg", "-y", "-v", "error", "-i", joined, *sound, *vcodec, *acodec, "-ar", "48000", master])
    os.remove(joined)
    if sound:
        os.remove(mastered)

    if args.loudness != "none":
        li, tp = loudness(master)
        print(f"Master loudness: {li:.1f} LUFS integrated, {tp:.1f} dBTP true peak (measured, not listened to)"
              + ("" if tp <= target_tp else f"  !! over the {target_tp} dBTP target: raise LIMIT_MARGIN"))

    with open(os.path.join(renders, "youtube-chapters.txt"), "w", encoding="utf-8") as f:
        for start, title in chapters:
            f.write(f"{yt_time(start)} {title}\n")
    short = [c for c, (s, _) in enumerate(chapters)
             if (chapters[c + 1][0] if c + 1 < len(chapters) else t) - s < 10]
    note = "" if len(chapters) >= 3 and not short else " (YouTube needs 3+ chapters of 10 s or more)"
    print(f"Wrote {master}\nWrote {os.path.join(renders, 'youtube-chapters.txt')}{note}")


if __name__ == "__main__":
    main()
