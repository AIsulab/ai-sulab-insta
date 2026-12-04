"""Make 시나리오 "AI SULAB — 인스타 캐러셀 게시"에 넘길 입력(JSON)을 만든다.

사용법: python3 payload.py posts/<게시물 폴더> <커밋 해시>
- 영상은 jsDelivr 공개 주소(커밋 고정)로 넘긴다.
- thumb_offset=3000: 애니메이션이 끝난 3초 장면을 썸네일로 쓴다
  (0초는 글자가 나오기 전이라 피드에서 까맣게 보인다).
"""
import json, sys, pathlib

REPO = "AIsulab/ai-sulab-insta"

def build(post_dir, commit):
    post = pathlib.Path(post_dir)
    base = f"https://cdn.jsdelivr.net/gh/{REPO}@{commit}/{post.as_posix()}/slides"
    files = [{"media_type": "VIDEO", "video_url": f"{base}/{p.name}", "thumb_offset": 3000}
             for p in sorted((post / "slides").glob("[0-9][0-9].mp4"))]
    caption = (post / "caption.txt").read_text().rstrip()
    return {"files": files, "caption": caption}

if __name__ == "__main__":
    print(json.dumps(build(sys.argv[1], sys.argv[2]), ensure_ascii=False, indent=2))
