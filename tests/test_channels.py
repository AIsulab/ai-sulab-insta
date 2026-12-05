import copy

import pytest

from conftest import GUIDE_SAMPLE
from engine import channels
from engine.brand import BrandError, cdn_url

COMMIT = "3e2f2a414639e49d296b8f6439b7ed6b6f437bdf"


def test_x_length_weights():
    assert channels.x_length("abc") == 3
    assert channels.x_length("가나다") == 6
    assert channels.x_length("see https://example.com/very/long/path") == 4 + 23
    assert channels.x_length("🗂️") == 2  # 이모지 2, 변형 선택자는 Mn 아님 → 한도 계산은 보수적으로


def test_fit_never_cuts_mid_line():
    paras = ["첫 문단", "둘째 문단 첫 줄\n둘째 문단 둘째 줄이 아주 길어요"]
    out = channels.fit(paras, len("첫 문단\n\n둘째 문단 첫 줄") + 3)
    assert out == "첫 문단\n\n둘째 문단 첫 줄"


def test_all_channels_plan(make_post, brand):
    post = make_post(media=True)
    plans = {p["channel"]: p for p in channels.plan_all(post, brand, COMMIT)}
    assert set(plans) == set(brand["channels"])
    for name, p in plans.items():
        if "text" in p and channels.SPECS[name].get("text_limit"):
            assert p["text_length"] <= channels.SPECS[name]["text_limit"], name
    x = plans["x"]
    assert channels.x_length(x["text"]) <= 280 and "@ai.sulab" not in x["text"]
    assert len(x["media"]) == 4 and x["thread"] and len(x["thread"][0]["media"]) == 2
    assert all(m["url"].startswith(f"https://cdn.jsdelivr.net/gh/AIsulab/ai-sulab-insta@{COMMIT}/") for m in x["media"])
    assert plans["youtube_short"]["title"].endswith(" #shorts") and len(plans["youtube_short"]["title"]) <= 100
    assert plans["tiktok"]["text"].split("\n\n")[-1].startswith("#AI #인공지능 #AI뉴스")
    assert plans["instagram_reel"]["options"]["share_to_feed"] is False
    assert plans["naver_blog"]["title"].endswith("— 핵심 정리") and len(plans["naver_blog"]["tags"]) <= 10
    assert any("blog.html" in i for i in plans["naver_blog"]["issues"])
    assert plans["wordpress"]["enabled"] is False and plans["wordpress"]["issues"]


def test_x_replaces_instagram_handle(make_post, brand):
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["caption_ko"] = "인스타 @ai.sulab 에서 매일 봐요 📝\n\n" + data["caption_ko"]
    plan = channels.adapt(make_post(data, media=True), "x", brand, COMMIT)
    assert "@ai.sulab" not in plan["text"] and "인스타 ai.sulab" in plan["text"]


def test_long_korean_caption_fits_x(make_post, brand):
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["caption_ko"] = "훅 문장이에요 📝\n\n" + "\n".join(["가나다라마바사아자차카타파하 " * 2] * 10)
    plan = channels.adapt(make_post(data, media=True), "x", brand, COMMIT)
    assert channels.x_length(plan["text"]) <= 280
    assert plan["text"].startswith("훅 문장이에요")


def test_missing_media_is_an_issue(make_post, brand):
    plan = channels.adapt(make_post(), "instagram_carousel", brand)
    assert any("캐러셀 영상 0개" in i for i in plan["issues"])


def test_unknown_channel(make_post, brand):
    with pytest.raises(KeyError):
        channels.plan_all(make_post(), brand, None, ["myspace"])


def test_cdn_url_requires_commit(brand):
    with pytest.raises(BrandError):
        cdn_url(brand, "main", "posts/x/reel.mp4")
    assert cdn_url(brand, COMMIT[:7], "posts/x/reel.mp4").endswith("@3e2f2a4/posts/x/reel.mp4")


def test_without_commit_no_urls(make_post, brand):
    plan = channels.adapt(make_post(media=True), "threads", brand)
    assert plan["media"] and all("url" not in m for m in plan["media"])
