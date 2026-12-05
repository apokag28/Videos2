#!/usr/bin/env python3
"""Scaffold a new documentary under films/<slug>/.

  tools/new_film.py <slug> --title "The Dam"

Creates BRIEF.md, SCRIPT.md, SOURCES.md and RIGHTS.md from the documentary
skill's templates, plus the working folders. Chapters (HyperFrames projects)
are created later, once the script's chapter list is settled.
"""

import argparse
import datetime
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES = os.path.join(ROOT, ".claude", "skills", "documentary", "templates")
FOLDERS = {
    "research": "Notes, documents and downloads gathered while researching.",
    "interviews": "Interview recordings (git-ignored) and their transcripts from tools/transcribe.py (committed).",
    "archive": "Archival photos, film and documents. Log each one in RIGHTS.md before use.",
    "audio/narration": "Narration takes: scratch TTS first, then the final read.",
    "audio/music": "Score and library music. Log each track in RIGHTS.md.",
    "audio/sfx": "Sound effects and ambience.",
    "segments": "Sequences made in another engine (manim/, remotion/, canvas/, three/), rendered to video for the chapters.",
    "chapters": "One HyperFrames project per chapter: NN-name/ (index.html, compositions/, assets/).",
    "renders/chapters": "Chapter renders, NN-name.mp4, joined by tools/assemble.py (git-ignored).",
}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("slug", help="lowercase-with-dashes folder name")
    p.add_argument("--title", help="working title (default: from the slug)")
    args = p.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", args.slug):
        sys.exit("Slug must be lowercase letters, digits and single dashes, e.g. the-dam")
    film = os.path.join(ROOT, "films", args.slug)
    if os.path.exists(film):
        sys.exit(f"{os.path.relpath(film, ROOT)} already exists")

    title = args.title or args.slug.replace("-", " ").title()
    values = {"{{TITLE}}": title, "{{SLUG}}": args.slug, "{{DATE}}": datetime.date.today().isoformat()}

    for folder, purpose in FOLDERS.items():
        path = os.path.join(film, folder)
        os.makedirs(path)
        with open(os.path.join(path, "README.md"), "w", encoding="utf-8") as f:
            f.write(purpose + "\n")

    for name in sorted(os.listdir(TEMPLATES)):
        with open(os.path.join(TEMPLATES, name), encoding="utf-8") as f:
            text = f.read()
        for key, value in values.items():
            text = text.replace(key, value)
        with open(os.path.join(film, name), "w", encoding="utf-8") as f:
            f.write(text)

    print(f"Created {os.path.relpath(film, ROOT)}/ for '{title}'. Next: fill in BRIEF.md.")


if __name__ == "__main__":
    main()
