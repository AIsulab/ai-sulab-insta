import json
import pytest

from engine import ledger

pytestmark = pytest.mark.usefixtures("publishing_allowed")


def test_legacy_published_json_is_read(repo_post):
    p = repo_post("posts/2026-12-05-claude-projects-new")
    st = ledger.load(p.path)
    assert st["instagram_reel"]["status"] == "success"
    assert st["youtube_short"]["url"].startswith("https://youtube.com/shorts/")
    assert "instagram_carousel" not in st  # 빈 문자열("")은 성공이 아니다
    ok, why = ledger.can_publish(p.path, "instagram_reel")
    assert not ok and "이미 게시됨" in why
    assert ledger.can_publish(p.path, "x")[0]


def test_pending_blocks_retry_until_checked(make_post):
    p = make_post()
    ledger.record(p.path, "instagram_carousel", "pending", run_id="exec-1")
    ok, why = ledger.can_publish(p.path, "instagram_carousel")
    assert not ok and "실행 기록" in why
    e = ledger.record(p.path, "instagram_carousel", "failed", error="Media upload has failed with error code 0")
    assert e["attempts"] == 1  # pending → failed 는 같은 시도
    assert ledger.can_publish(p.path, "instagram_carousel")[0]


def test_failed_attempts_limit(make_post):
    p = make_post()
    for _ in range(ledger.MAX_ATTEMPTS):
        ledger.record(p.path, "x", "failed", error="upload")
    ok, why = ledger.can_publish(p.path, "x")
    assert not ok and "사람 확인" in why


def test_success_creates_legacy_only_for_instagram(make_post):
    p = make_post()
    ledger.record(p.path, "youtube_short", "success", url="https://youtube.com/shorts/abc")
    assert not (p.path / "published.json").exists()  # Aside 가 먼저 움직이지 않게
    ledger.record(p.path, "instagram_reel", "success", url="https://www.instagram.com/reel/xyz/")
    legacy = json.loads((p.path / "published.json").read_text())
    assert legacy["reel"] == "https://www.instagram.com/reel/xyz/" and "published_at" in legacy
    ledger.record(p.path, "facebook_reel", "success", url="https://www.facebook.com/reel/1/")
    assert json.loads((p.path / "published.json").read_text())["facebook"].endswith("/reel/1/")


def test_failure_does_not_override_legacy_success(repo_post):
    p = repo_post("posts/2026-12-05-claude-projects-new")
    ledger.record(p.path, "instagram_reel", "failed", error="late failure")
    assert ledger.load(p.path)["instagram_reel"]["status"] == "success"


def test_history_kept(make_post):
    p = make_post()
    for s in ("planned", "pending", "success"):
        ledger.record(p.path, "threads", s, url="https://threads.net/x" if s == "success" else None)
    st = json.loads((p.path / ledger.STATE_FILE).read_text())["channels"]["threads"]
    assert [h["status"] for h in st["history"]] == ["planned", "pending", "success"]
    assert st["attempts"] == 1


def test_summary(make_post):
    p = make_post()
    ledger.record(p.path, "x", "success", url="https://x.com/aisulab/status/1")
    rows = ledger.summary([p.path], ["x", "threads"])
    assert rows == [{"post": p.path.name, "x": "success", "threads": "-"}]
