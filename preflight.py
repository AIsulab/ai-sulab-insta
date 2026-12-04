"""Read-only local checks before preparing an Instagram carousel. Never publishes."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit


def check(post_dir):
    post = Path(post_dir)
    errors = []
    try:
        content = json.loads((post / "content.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"content.json: {exc}"]
    if not isinstance(content, dict):
        return ["content.json must contain an object"]
    for language in ("ko", "en"):
        value = content.get(f"caption_{language}")
        if not isinstance(value, str) or not value.strip():
            errors.append(f"caption_{language}: complete caption required")
    slides = content.get("slides")
    if not isinstance(slides, list) or not 2 <= len(slides) <= 10:
        errors.append("slides must contain 2–10 items for the existing Make integration")
        slides = []
    for i, slide in enumerate(slides, 1):
        if not isinstance(slide, dict) or not isinstance(slide.get("title"), str) or not slide["title"].strip():
            errors.append(f"slide {i}: title required")
        for ext in ("png", "mp4"):
            asset = post / "slides" / f"{i:02d}.{ext}"
            if not asset.is_file() or asset.stat().st_size == 0:
                errors.append(f"missing or empty asset: {asset.name}")
    sources = content.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sources: verified URLs and checked_at timestamps required")
    else:
        for i, source in enumerate(sources, 1):
            if not isinstance(source, dict):
                errors.append(f"source {i}: object required")
                continue
            url = urlsplit(str(source.get("url", "")))
            if url.scheme != "https" or not url.hostname:
                errors.append(f"source {i}: HTTPS URL required")
            try:
                timestamp = datetime.fromisoformat(str(source.get("checked_at", "")))
                if timestamp.tzinfo is None:
                    raise ValueError("timezone required")
            except ValueError:
                errors.append(f"source {i}: ISO timestamp with timezone required")
    try:
        caption = (post / "caption.txt").read_text(encoding="utf-8").strip()
        if not caption or len(caption) > 2200:
            errors.append("caption must contain 1–2200 characters")
        for language in ("ko", "en"):
            value = content.get(f"caption_{language}")
            if isinstance(value, str) and value.strip() and value.strip() not in caption:
                errors.append(f"caption.txt missing full {language} caption")
    except OSError:
        errors.append("caption.txt missing")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("post_dir")
    args = parser.parse_args()
    failures = check(args.post_dir)
    print(json.dumps({"ok": not failures, "errors": failures,
                      "note": "Local structure check only; not fact, visual, CDN or publishing verification."},
                     ensure_ascii=False, indent=2))
    raise SystemExit(1 if failures else 0)
