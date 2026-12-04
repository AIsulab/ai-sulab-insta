"""Make 시나리오(인스타 캐러셀 · 릴스 · 유튜브 쇼츠)에 넘길 JSON 페이로드를 만든다.

사용법:
  python payload.py posts/<게시물 폴더> <커밋 해시>
  python payload.py posts/<게시물 폴더> <커밋 해시> --mode reel
"""
import json
import pathlib
import sys

REPO = "AIsulab/ai-sulab-insta"


def build(post_dir, commit="main", mode="carousel"):
    post = pathlib.Path(post_dir)
    rel = post.as_posix().lstrip("./")
    base = f"https://cdn.jsdelivr.net/gh/{REPO}@{commit}/{rel}"
    caption = (post / "caption.txt").read_text(encoding="utf-8").rstrip()
    meta = json.loads((post / "content.json").read_text(encoding="utf-8"))
    title = meta["slides"][0]["title"].replace("\n", " ")

    if mode == "reel":
        return {
            "title": title,
            "video_url": f"{base}/reel.mp4",
            "cover_url": f"{base}/reel_cover.jpg",
            "caption": caption,
            "dm_keyword": meta.get("dm_keyword"),
            "hashtags": meta.get("hashtags", []),
        }

    slides_dir = post / "slides"
    mp4s = sorted(slides_dir.glob("[0-9][0-9].mp4"))
    if mp4s:
        files = [
            {"media_type": "VIDEO", "video_url": f"{base}/slides/{p.name}", "thumb_offset": 3000}
            for p in mp4s
        ]
    else:
        pngs = sorted(slides_dir.glob("[0-9][0-9].png"))
        files = [
            {"media_type": "IMAGE", "image_url": f"{base}/slides/{p.name}"}
            for p in pngs
        ]
    return {
        "title": title,
        "files": files,
        "caption": caption,
        "dm_keyword": meta.get("dm_keyword"),
    }


if __name__ == "__main__":
    mode = "reel" if "--mode" in sys.argv and "reel" in sys.argv else "carousel"
    commit = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "main"
    print(json.dumps(build(sys.argv[1], commit, mode=mode), ensure_ascii=False, indent=2))
