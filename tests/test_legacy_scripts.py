"""기존 1.x 스크립트 회귀 테스트: 2.0 작업이 기존 게시 흐름(payload.py·blog.py·build.caption)을 깨지 않는지."""
import json
import pytest

import blog
import build
import payload

pytestmark = pytest.mark.usefixtures("publishing_allowed")

COMMIT = "3e2f2a4"


def test_payload_matches_make_input(repo_post):
    p = repo_post("posts/2026-12-04-claude-watch-pm")
    out = payload.build(p.path, COMMIT)
    assert len(out["files"]) == 7
    assert out["files"][0] == {"media_type": "VIDEO", "thumb_offset": 3000,
                               "video_url": f"https://raw.githubusercontent.com/AIsulab/ai-sulab-insta/{COMMIT}/{p.path.as_posix()}/slides/01.mp4"}
    assert out["caption"].startswith("이제 손목에서 클로드랑")


def test_build_caption_regenerates_identically(repo_post):
    p = repo_post("posts/2026-12-04-claude-watch-pm")
    before = (p.path / "caption.txt").read_text()
    build.caption(p.path)
    assert (p.path / "caption.txt").read_text() == before


def test_blog_for_guide_theme(repo_post):
    p = repo_post("drafts/2026-12-05-claude-project")
    title, body = blog.build(p.path, COMMIT)
    assert title == "클로드에 나만의 전용 AI 만드는 법"  # B-4 수정: 강조 표시 제거
    assert body.count("<h2>") == 5 and "==" not in body


def test_blog_for_recorded_theme(repo_post):
    """B-2 수정: recorded 테마는 최상위 title + 슬라이드 role/title/body 로 블로그를 만든다."""
    p = repo_post("posts/2026-12-05-claude-projects-new")
    title, body = blog.build(p.path, COMMIT)
    assert title == "클로드 프로젝트가 완전히 바뀌었어요"
    assert body.count("<h2>") == 5 and "==" not in body
    assert "<h2>2. 한 번 말했더니 스레드 3개가 동시에</h2>" in body
    assert "/slides/03.png" in body


def test_blog_recorded_without_slide_text_has_no_sections(make_post):
    """슬라이드 글이 없는 옛 녹화 원고도 멈추지 않고 표지·요약만 만든다."""
    data = {"id": "2026-12-10-rec", "theme": "recorded", "title": "녹화 ==제목==", "category": "AI NEWS",
            "source": "출처 · X(2026.12.09)", "caption_ko": "훅\n\n요약", "hashtags": "#a",
            "slides": [{"type": "video", "file": "slides/01.mp4"}, {"type": "video", "file": "slides/02.mp4"}]}
    title, body = blog.build(make_post(data).path, COMMIT)
    assert title == "녹화 제목" and "<h2>" not in body


def test_content_json_ids_match_folders(repo_post):
    for rel in ("posts/2026-12-03-modu-ai", "posts/2026-12-04-claude-watch-pm"):
        p = repo_post(rel)
        assert json.loads((p.path / "content.json").read_text())["id"] == p.path.name


def test_payload_images_fallback(repo_post, tmp_path):
    """영상 캐러셀 실패 시 대체 경로: slides/NN.jpg 로 IMAGE 캐러셀 입력을 만든다."""
    import shutil
    src = repo_post("posts/2026-12-04-claude-watch-pm").path
    dst = tmp_path / "post"
    (dst / "slides").mkdir(parents=True)
    shutil.copy(src / "caption.txt", dst / "caption.txt")
    from conftest import ROOT
    real = ROOT / "posts/2026-12-04-claude-watch-pm/slides"
    for png in sorted(real.glob("0[12].png")):
        shutil.copy(png, dst / "slides" / png.name)
    build.jpegs(dst)
    out = payload.build(dst, COMMIT, images=True)
    assert out["channel"] == "ig_carousel"
    assert [f["media_type"] for f in out["files"]] == ["IMAGE", "IMAGE"]
    assert out["files"][0]["image_url"].endswith("/slides/01.jpg")
    from PIL import Image
    assert Image.open(dst / "slides" / "01.jpg").format == "JPEG"
