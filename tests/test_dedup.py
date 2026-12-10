"""중복 검사 임계값 근거.

실제 게시물 4건 사이 유사도(2026-12-05 측정):
  claude-projects-new ~ claude-project(같은 '프로젝트' 기능, 다른 각도) 0.091 → related
  나머지 쌍 0.018~0.048 → 무관
그래서 RELATED_THRESHOLD=0.08. 거의 같은 원고(문장 일부만 바꿈)는 0.35 이상 → duplicate.
"""
import copy
import datetime as dt

from conftest import GUIDE_SAMPLE, REPO_POSTS, ROOT
from engine import dedup
from engine.content import load_post


def _repo():
    return [load_post(ROOT / r) for r in REPO_POSTS]


def test_existing_related_pair_detected_not_duplicate():
    posts = _repo()
    a = posts[2]  # claude-projects-new
    hits = dedup.check(a, posts)
    assert [h["level"] for h in hits] == ["related"]
    assert hits[0]["post"].endswith("2026-12-05-claude-project")
    assert "프로젝트" in hits[0]["shared_terms"]


def test_unrelated_existing_posts_not_flagged():
    posts = _repo()
    assert dedup.check(posts[0], posts) == []  # 모두의 AI


def test_near_copy_is_duplicate(make_post):
    a = make_post()
    b_data = copy.deepcopy(GUIDE_SAMPLE)
    b_data["id"] = "2026-12-11-chatgpt-meeting"
    b_data.pop("topic")
    b_data["slides"][0]["title"] = "회의록 3분 컷\n프롬프트 5개"
    b = make_post(b_data)
    hits = dedup.check(b, [a, b, *_repo()])
    assert hits[0]["level"] == "duplicate" and hits[0]["post"] == a.path.as_posix()


def test_same_topic_key_is_duplicate_even_if_text_differs(make_post):
    a = make_post()
    other = load_post(ROOT / "posts/2026-12-03-modu-ai")
    data = copy.deepcopy(other.data)
    data["id"] = "2026-12-09-other"
    data["topic"] = "ChatGPT/meeting-notes "
    b = make_post(data)
    hits = dedup.check(b, [a])
    assert hits and hits[0]["same_topic_key"] and hits[0]["level"] == "duplicate"


def test_window_excludes_old_posts(make_post):
    a = make_post()
    data = copy.deepcopy(GUIDE_SAMPLE)
    old_id = (dt.date(2026, 12, 10) - dt.timedelta(days=30)).isoformat() + "-chatgpt-prompts"
    data["id"] = old_id
    old = make_post(data)
    assert dedup.check(a, [old], window_days=14) == []
    assert dedup.check(a, [old], window_days=60)


def test_tokens_strip_particles_and_predicates():
    assert dedup.tokens("클로드 프로젝트가 완전히 바뀌었어요") == ["클로드", "프로젝트", "완전히"]
