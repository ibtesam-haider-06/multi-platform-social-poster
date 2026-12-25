"""Post one caption (+ optional image) to all your social accounts at once.

Usage:
  python post.py "My caption here" --image photo.jpg
  python post.py --caption-file caption.txt --image photo.jpg --only linkedin,x
  python post.py "Test" --image photo.jpg --dry-run
"""
import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import dotenv_values

import platforms

HERE = Path(__file__).parent
LIMITS = {"x": 280, "threads": 500, "instagram": 2200, "linkedin": 3000, "facebook": 63206}


def main():
    ap = argparse.ArgumentParser(description="Post everywhere.")
    ap.add_argument("caption", nargs="?", help="Caption text")
    ap.add_argument("--caption-file", help="Read caption from a text file (UTF-8)")
    ap.add_argument("--image", help="Path to a JPG/PNG image")
    ap.add_argument("--only", help="Comma list: facebook,instagram,threads,x,linkedin")
    ap.add_argument("--skip", help="Comma list of platforms to skip")
    ap.add_argument("--dry-run", action="store_true", help="Check everything, post nothing")
    ap.add_argument("-y", "--yes", action="store_true", help="Don't ask for confirmation")
    a = ap.parse_args()

    caption = Path(a.caption_file).read_text(encoding="utf-8").strip() if a.caption_file else a.caption
    if not caption:
        sys.exit("Give a caption (text or --caption-file).")
    if a.image and not Path(a.image).is_file():
        sys.exit(f"Image not found: {a.image}")

    cfg = {k: v for k, v in dotenv_values(HERE / ".env").items() if v}
    targets = a.only.split(",") if a.only else list(platforms.ALL)
    targets = [t.strip().lower() for t in targets if t.strip().lower() not in (a.skip or "").lower().split(",")]

    ready = []
    for t in targets:
        missing = [k for k in platforms.REQUIRED[t] if k not in cfg]
        if missing:
            print(f"  - {t:10} SKIP (not set up: {', '.join(missing)})")
        elif len(caption) > LIMITS[t]:
            print(f"  - {t:10} SKIP (caption {len(caption)} chars > {LIMITS[t]} limit)")
        elif t == "instagram" and not a.image:
            print(f"  - {t:10} SKIP (Instagram needs an image)")
        else:
            ready.append(t)
            print(f"  + {t:10} ready")

    if not ready:
        sys.exit("Nothing to post to.")
    print(f"\nCaption ({len(caption)} chars):\n{caption}\nImage: {a.image or '(none)'}\n")
    if a.dry_run:
        print("Dry run - nothing posted.")
        return
    if not a.yes and input(f"Post to {', '.join(ready)}? [y/N] ").lower() != "y":
        return

    image_url = None
    if a.image and ({"instagram", "threads"} & set(ready)):
        try:
            image_url = platforms.public_image_url(cfg, a.image)
        except Exception as e:
            print(f"Could not get a public image URL for Instagram/Threads: {e}")

    results = {}
    for t in ready:
        try:
            results[t] = {"ok": True, "id": platforms.ALL[t](cfg, caption, a.image, image_url)}
            print(f"  OK   {t:10} {results[t]['id']}")
        except Exception as e:
            results[t] = {"ok": False, "error": str(e)}
            print(f"  FAIL {t:10} {e}")

    with open(HERE / "post_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"time": datetime.now().isoformat(), "caption": caption,
                            "image": a.image, "results": results}, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
