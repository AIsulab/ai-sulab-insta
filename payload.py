"""Make 시나리오 10279287 "AI SULAB — 멀티채널 게시"의 ig_carousel 입력(JSON)을 만든다.

사용법:
  python3 payload.py posts/<게시물 폴더> <커밋 해시>            # 영상 캐러셀(slides/NN.mp4)
  python3 payload.py posts/<게시물 폴더> <커밋 해시> --images   # 이미지 캐러셀(slides/NN.jpg)
- 파일은 GitHub 원본(raw.githubusercontent.com, 커밋 고정) 주소로 넘긴다.
  2026-12-10 확인: 같은 JPEG 이 jsDelivr 주소로는 인스타가 "Only photo or video can be accepted"(9004)로 거부했고,
  raw.githubusercontent.com 주소로는 바로 게시됐다. 영상 캐러셀의 "error code 0" 도 같은 원인으로 본다.
- thumb_offset=3000: 애니메이션이 끝난 3초 장면을 썸네일로 쓴다
  (0초는 글자가 나오기 전이라 피드에서 까맣게 보인다).
- --images: 영상 캐러셀이 "Media upload has failed with error code 0"으로 실패할 때 쓰는 대체 경로.
  인스타가 영상 여러 개를 한꺼번에 받다 시간 초과로 실패하는 문제로 보이며(영상 규격은 정상),
  사진 캐러셀은 이 오류가 나지 않는다. 인스타 사진은 JPEG만 받으므로 build.py 가 NN.jpg 를 만든다.
"""
import json, sys, pathlib

from engine.publishing import PublishingStopped, require_enabled

REPO = "AIsulab/ai-sulab-insta"

def build(post_dir, commit, images=False):
    require_enabled()
    post = pathlib.Path(post_dir)
    base = f"https://raw.githubusercontent.com/{REPO}/{commit}/{post.as_posix()}/slides"
    if images:
        files = [{"media_type": "IMAGE", "image_url": f"{base}/{p.name}"}
                 for p in sorted((post / "slides").glob("[0-9][0-9].jpg"))]
        if not files:
            raise SystemExit("slides/NN.jpg 가 없어요. python3 build.py 를 다시 돌리거나 build.jpegs 로 만드세요.")
    else:
        files = [{"media_type": "VIDEO", "video_url": f"{base}/{p.name}", "thumb_offset": 3000}
                 for p in sorted((post / "slides").glob("[0-9][0-9].mp4"))]
    caption = (post / "caption.txt").read_text().rstrip()
    return {"channel": "ig_carousel", "files": files, "caption": caption}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    try:
        print(json.dumps(build(args[0], args[1], images="--images" in sys.argv), ensure_ascii=False, indent=2))
    except PublishingStopped as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(3)
