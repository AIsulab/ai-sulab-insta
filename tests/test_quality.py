import copy

from conftest import GUIDE_SAMPLE, REPO_POSTS, ROOT
from engine import quality
from engine.content import load_post


def test_good_sample_passes(make_post, brand):
    r = quality.evaluate(make_post(), [], brand)
    assert r["decision"] == "PASS", r["blockers"]
    assert r["total"] >= brand["quality"]["min_total"]
    assert set(r["scores"]) == set(quality.AXES)
    # 자동으로 확인할 수 없는 항목은 통과로 표시하지 않는다
    statuses = {c["no"]: c["status"] for c in r["checklist"]}
    assert statuses[4] == statuses[5] == statuses[6] == statuses[10] == "manual"
    assert r["manual_checks"]


def test_existing_post_decisions_regression(brand):
    """2026-12-05 기준 판정. 기준을 바꾸면 이 표도 근거와 함께 고친다."""
    posts = [load_post(ROOT / r) for r in REPO_POSTS]
    got = {p.path.name: quality.evaluate(p, posts, brand)["decision"] for p in posts}
    assert got == {
        "2026-12-03-modu-ai": "HOLD",            # LEARNINGS 도입 전 원고: ⚠️/📋 없음, 본문 숫자 부족
        "2026-12-04-claude-watch-pm": "HOLD",    # 본문 3·4번 장에 숫자 없음
        "2026-12-05-claude-projects-new": "PASS",
        "2026-12-05-claude-project": "HOLD",     # 4번 장에 숫자 없음
    }


def test_banned_phrase_lowers_originality(make_post, brand):
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["caption_ko"] = data["caption_ko"].replace("이제 3분이면 돼요", "역대급 기능, 이제 3분이면 돼요")
    r = quality.evaluate(make_post(data), [], brand)
    assert "금지 표현: 역대급" in r["scores"]["originality"]["why"]


def test_dm_keyword_without_tool_fails_item7(make_post, brand):
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["dm_keyword"] = "회의"
    r = quality.evaluate(make_post(data), [], brand)
    assert r["decision"] == "HOLD"
    assert any("점검표 7번" in b for b in r["blockers"])


def test_missing_source_holds(make_post, brand):
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["source"] = ""
    data["caption_footer"] = ""
    r = quality.evaluate(make_post(data), [], brand)
    assert r["decision"] == "HOLD"
    assert "출처 없음" in r["blockers"]
    assert r["scores"]["accuracy"]["score"] == 0


def test_pii_detected(make_post, brand):
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["slides"][1]["body"] += "\n문의 someone@example.com 010-1234-5678"
    r = quality.evaluate(make_post(data), [], brand)
    item9 = [c for c in r["checklist"] if c["no"] == 9][0]
    assert item9["status"] == "fail" and "2건" in item9["note"]


def test_own_handle_is_not_pii(make_post, brand):
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["caption_ko"] += "\n팔로우 @ai.sulab"
    r = quality.evaluate(make_post(data), [], brand)
    assert [c for c in r["checklist"] if c["no"] == 9][0]["status"] == "pass"


def test_stale_news_freshness_low(make_post, brand):
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["pillar"] = "NEWS"
    data["source"] = "출처 · OpenAI(2026.10.01)"
    data["caption_footer"] = ""
    r = quality.evaluate(make_post(data), [], brand)
    assert r["scores"]["freshness"]["score"] == 1
    assert any("최신성" in b for b in r["blockers"])


def test_duplicate_blocks(make_post, brand):
    a = make_post()
    data = copy.deepcopy(GUIDE_SAMPLE)
    data["id"] = "2026-12-11-chatgpt-again"
    b = make_post(data)
    r = quality.evaluate(b, [a], brand)
    assert r["decision"] == "HOLD" and r["scores"]["rarity"]["score"] == 0


def test_title_formulas():
    assert quality.title_formulas("이번 주 AI 소식 5가지") == ["숫자 목록"]
    assert "무료·공짜" in quality.title_formulas("무료로 쓰는 법")
    assert quality.title_formulas("평범한 제목") == []


def test_feature_names_count_as_concrete():
    """LEARNINGS 1장: 기능 이름도 구체 사실. 따옴표·메뉴 경로로 쓴 이름을 인정한다."""
    assert quality.has_concrete({"title": "지침은 한 번만", "body": "설정 › 메모리에 적어 두면 돼요"})
    assert quality.has_concrete({"title": "x", "body": "'클래식 프로젝트'가 돼요"})
    assert not quality.has_concrete({"title": "손목에서 말로 대화", "body": "음성으로 바로 시작해요"})


def test_english_product_names_count_as_concrete():
    from engine.quality import has_concrete
    assert has_concrete({"body": "Plus·Pro·Business 플랜에서 써요."})
    assert has_concrete({"body": "하는 일은 Activity 화면에서 볼 수 있어요."})
    assert not has_concrete({"body": "AI가 알아서 정리해 줘요.\n편하게 써 보세요."})


def test_typo_blocks_publish(make_post, brand):
    """2026-12-12: Muse 시험 게시물 표지 '앱을 껵는데' 같은 오타는 게시 전에 막는다."""
    post = make_post()
    post.slides[0]["title"] = "앱을 껵는데, 일이 끝나 있을까요?"
    r = quality.evaluate(post, [], brand)
    item11 = [c for c in r["checklist"] if c["no"] == 11][0]
    assert item11["status"] == "fail" and "껐" in item11["note"]
    assert r["decision"] == "HOLD"


def test_proofread_no_false_positive_on_common_words():
    from engine import proofread
    ok = "선생님께 드려요. 쓰지 않되 조심해요. 안 돼요. 됐어요. ㅋㅋ 좋아요ㅠㅠ 할게요."
    assert proofread.check_text(ok) == []
    bad = proofread.check_text("되요 할께 몇일 됬다 ㄱ")
    assert [w for w, _ in bad] == ["됬", "되요", "할께", "몇일", "ㄱ"]


def test_final_review_is_manual_not_pass(make_post, brand):
    r = quality.evaluate(make_post(), [], brand)
    assert [c for c in r["checklist"] if c["no"] == 12][0]["status"] == "manual"
