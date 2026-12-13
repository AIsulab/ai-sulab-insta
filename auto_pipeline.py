"""AI SULAB v2 올인원 무인 자동화 파이프라인.

순서:
  1. 최신 AI 트렌드 수집 & content.json / caption.txt 생성 (generate_post.py)
  2. 1080x1350 캐러셀 PNG + 움직이는 MP4 렌더링 (render.py --video)
  3. 9:16 릴스 영상 + 커버 렌더링 (reel2.py)
  4. 블로그 HTML 생성 (blog.py)
  5. (--dry-run이 아닐 때) Git 커밋 & 푸시
  6. Make 웹훅 환경변수가 있으면 인스타 캐러셀 / 릴스 / 유튜브 쇼츠 자동 게시 트리거

사용법:
  python auto_pipeline.py                # 전체 무인 실행
  python auto_pipeline.py --dry-run      # 로컬 생성·렌더만 (푸시·게시 안 함)
  python auto_pipeline.py --no-video     # 빠른 테스트 (PNG만 렌더, 릴스 생략)
  python auto_pipeline.py --topic "주제"  # 원하는 주제로 생성
"""
import argparse
import json
import os
import pathlib
import subprocess
import urllib.request

import blog
import generate_post
import payload
import reel2
import render

ROOT = pathlib.Path(__file__).resolve().parent


def post_webhook(url, data, label):
    if not url:
        print(f"[skip] {label}: webhook URL not set")
        return False
    req = urllib.request.Request(
        url,
        data=json.dumps(data, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(f"[ok] {label} webhook -> HTTP {resp.status}")
        return True


def git_commit_and_push(post_dir):
    rel = normalize_post_dir(post_dir).relative_to(ROOT).as_posix()
    subprocess.run(["git", "add", rel, "posts/history.json"], cwd=ROOT, check=True)
    msg = f"auto: {post_dir.name}"
    subprocess.run(["git", "commit", "-m", msg], cwd=ROOT, check=True)
    subprocess.run(["git", "push"], cwd=ROOT, check=True)
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    print(f"[ok] pushed commit {sha[:7]}")
    return sha


def normalize_post_dir(post_dir):
    path = pathlib.Path(post_dir).expanduser()
    path = (ROOT / path).resolve() if not path.is_absolute() else path.resolve()
    path.relative_to(ROOT)  # Reject paths outside the repository before rendering or staging.
    return path


def run(topic=None, post_dir=None, dry_run=False, skip_video=False):
    generate_post.load_dotenv()

    if post_dir:
        pdir = pathlib.Path(post_dir)
    else:
        pdir = generate_post.create_post(topic=topic)

    pdir = normalize_post_dir(pdir)

    print(f"[step 2] rendering carousel ({'PNG only' if skip_video else 'PNG + MP4'})...")
    render.main(pdir, video=not skip_video)

    if not skip_video:
        print("[step 3] rendering 9:16 reel...")
        reel2.main(pdir)

    print("[step 4] building blog.html...")
    blog.build(pdir, commit="main")

    if dry_run:
        print(f"[dry-run] done! output: {pdir}")
        return pdir

    print("[step 5] committing & pushing to GitHub...")
    sha = git_commit_and_push(pdir)

    print("[step 6] triggering Make webhooks (if configured)...")
    rel_dir = pdir.relative_to(ROOT)
    carousel_payload = payload.build(rel_dir, commit=sha, mode="carousel")
    reel_payload = payload.build(rel_dir, commit=sha, mode="reel")

    post_webhook(os.environ.get("MAKE_IG_CAROUSEL_WEBHOOK_URL", "").strip(), carousel_payload, "IG Carousel")
    if not skip_video:
        post_webhook(os.environ.get("MAKE_IG_REEL_WEBHOOK_URL", "").strip(), reel_payload, "IG Reel")
        post_webhook(os.environ.get("MAKE_YT_SHORTS_WEBHOOK_URL", "").strip(), reel_payload, "YT Shorts")

    print(f"[done] pipeline complete: {rel_dir} @ {sha[:7]}")
    return pdir


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", help="직접 주제 지정")
    ap.add_argument("--post-dir", help="이미 생성된 posts/<id> 폴더로 렌더/게시만 실행")
    ap.add_argument("--dry-run", action="store_true", help="Git 푸시·웹훅 전송 생략")
    ap.add_argument("--no-video", action="store_true", help="영상(MP4/릴스) 렌더링 생략")
    args = ap.parse_args()
    run(topic=args.topic, post_dir=args.post_dir, dry_run=args.dry_run, skip_video=args.no_video)
