"""기존 1.x 스크립트 회귀 테스트: 2.0 작업이 기존 게시 흐름(payload.py·blog.py·build.caption)을 깨지 않는지."""
import json

import pytest

import blog
import build
import payload

COMMIT = "3e2f2a4"


def test_payload_matches_make_input(repo_post):
    p = repo_post("posts/2026-12-04-claude-watch-pm")
    out = payload.build(p.path, COMMIT)
    assert len(out["files"]) == 7
    assert out["files"][0] == {"media_type": "VIDEO", "thumb_offset": 3000,
                               "video_url": f"https://cdn.jsdelivr.net/gh/AIsulab/ai-sulab-insta@{COMMIT}/{p.path.as_posix()}/slides/01.mp4"}
    assert out["caption"].startswith("이제 손목에서 클로드랑")


def test_build_caption_regenerates_identically(repo_post):
    p = repo_post("posts/2026-12-04-claude-watch-pm")
    before = (p.path / "caption.txt").read_text()
    build.caption(p.path)
    assert (p.path / "caption.txt").read_text() == before


def test_blog_for_guide_theme(repo_post):
    p = repo_post("drafts/2026-12-05-claude-project")
    title, body = blog.build(p.path, COMMIT)
    assert title == "클로드에 나만의 ==전용 AI== 만드는 법"  # 기존 동작: 강조 표시가 제목에 남음 (TASKS.md B-4)
    assert body.count("<h2>") == 5


def test_blog_crashes_for_recorded_theme(repo_post):
    """알려진 버그(TASKS.md B-2): recorded 테마는 표지 슬라이드에 title 이 없어 blog.py 가 KeyError 로 멈춘다.
    그래서 posts/2026-12-05-claude-projects-new 에는 blog.html 이 없고 네이버 블로그 게시가 막힌다.
    고치면 이 테스트를 '섹션이 만들어진다'로 바꾼다."""
    p = repo_post("posts/2026-12-05-claude-projects-new")
    with pytest.raises(KeyError):
        blog.build(p.path, COMMIT)


def test_content_json_ids_match_folders(repo_post):
    for rel in ("posts/2026-12-03-modu-ai", "posts/2026-12-04-claude-watch-pm"):
        p = repo_post(rel)
        assert json.loads((p.path / "content.json").read_text())["id"] == p.path.name
