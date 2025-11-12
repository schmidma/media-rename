#!/usr/bin/env python3

import argparse
import re
import readline
import shutil
from pathlib import Path

VIDEO_EXTS = {".mkv", ".mp4", ".avi", ".mov", ".wmv"}


def find_related_files(directory: Path, base_name: str) -> list[Path]:
    prefix = base_name + "."
    return [p for p in directory.iterdir() if p.name.startswith(prefix)]


def input_with_prefill(prompt_text: str, prefill: str) -> str:
    readline.set_startup_hook(lambda: readline.insert_text(prefill))
    try:
        return input(prompt_text)
    finally:
        readline.set_startup_hook(None)


def suggest_title(filename: str) -> str:
    name = filename
    match = re.search(r"(\d{4})", name)
    if not match:
        # Fallback: just replace dots with spaces
        return name.replace(".", " ").strip()

    year = match.group(1)
    title_part = name[: match.start()].rstrip(".")
    title = title_part.replace(".", " ").strip()
    return f"{title} ({year})"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview actions without making changes.",
    )
    args = parser.parse_args()

    base = Path.cwd()
    print(f"Scanning directory: {base}\n")

    video_files = [f for f in base.iterdir() if f.suffix.lower() in VIDEO_EXTS]

    if not video_files:
        print("No video files found.")
        return

    for vid in sorted(video_files):
        print(f"Found: {vid.name}")
        suggestion = suggest_title(vid.name)
        new_name = input_with_prefill(
            "Enter new title (empty to skip): ",
            suggestion,
        ).strip()

        if not new_name:
            print("⏭️  Skipping.\n")
            continue

        folder = base / new_name
        if not folder.exists():
            print(f"📁 Creating: {folder}")
            if not args.dry_run:
                folder.mkdir(exist_ok=True)
        else:
            print(f"📁 Folder '{new_name}' already exists.")

        base_name = vid.stem

        related = find_related_files(base, base_name)
        for f in sorted(related):
            suffix = f.name.removeprefix(base_name)
            new_file = folder / f"{new_name}{suffix}"
            print(f"→ Renaming: {f.name} → {new_file.name}")
            if not args.dry_run:
                _ = shutil.move(f, new_file)

        print()


if __name__ == "__main__":
    main()
