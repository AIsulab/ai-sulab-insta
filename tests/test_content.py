import copy

import pytest

from conftest import GUIDE_SAMPLE, REPO_POSTS, ROOT
from engine.content import load_post, parse_dates, strip_marks, validate


@pytest.mark.parametrize("rel", REPO_POSTS)
def test_existing_posts_have_no_schema_errors(rel):
    errors, _ = validate(load_post(ROOT / rel))
    assert errors == []


def test_cover_title_for_each_theme():
    assert load_post(ROOT / "posts/2026-12-05-claude-projects-new").cover_title == "클로드 프로젝트가 완전히 바뀌었어요"
    assert load_post(ROOT / "drafts/2026-12-05-claude-project").cover_title == "클로드에 나만의 전용 AI 만드는 법"


def test_strip_marks_and_dates():
    assert strip_marks("무료도 ==5개==까지\n둘째") == "무료도 5개까지 둘째"
    assert [d.isoformat() for d in parse_dates("Anthropic(2026.11.30), MacRumors(2026.12.1)")] == ["2026-11-30", "2026-12-01"]
    assert parse_dates("2026.13.40") == []


def test_sample_is_valid(make_post):
    errors, warnings = validate(make_post())
    assert errors == [] and warnings == []


@pytest.mark.parametrize("mutate, expect", [
    (lambda c: c.update(theme="fancy"), "알 수 없는 theme"),
    (lambda c: c.update(pillar="ADS"), "알 수 없는 pillar"),
    (lambda c: c.update(source=""), "필수 항목이 비어 있어요: source"),
    (lambda c: c["slides"].pop(0), "첫 슬라이드는 cover"),
    (lambda c: c["slides"][1].update(visual="tv"), "쓸 수 없는 visual"),
    (lambda c: c["slides"][1].pop("prompt"), "'prompt' 값이 필요"),
    (lambda c: c["slides"][2].pop("body"), "body 가 없어요"),
    (lambda c: c.update(slides=c["slides"] * 2), "10장 이하"),
])
def test_schema_errors(make_post, mutate, expect):
    data = copy.deepcopy(GUIDE_SAMPLE)
    mutate(data)
    errors, _ = validate(make_post(data))
    assert any(expect in e for e in errors), errors


def test_bad_folder_name(make_post):
    errors, _ = validate(make_post(name="Today Post"))
    assert any("YYYY-MM-DD" in e for e in errors)


def test_recorded_theme_requires_title_and_video(make_post):
    data = {"id": "2026-12-10-rec", "theme": "recorded", "pillar": "NEWS", "category": "AI NEWS", "source": "출처 · X(2026.12.09)",
            "caption_ko": "a", "hashtags": "#a", "slides": [{"type": "body", "title": "x"}]}
    errors, _ = validate(make_post(data))
    assert any("최상위 title" in e for e in errors)
    assert any("type=video" in e for e in errors)


def test_dm_keyword_warns(make_post):
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["dm_keyword"] = "가이드"
    _, warnings = validate(make_post(data))
    assert any("DM 자동 발송" in w for w in warnings)
