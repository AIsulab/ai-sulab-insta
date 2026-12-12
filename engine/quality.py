"""콘텐츠 품질 게이트 (규칙 기반 1차 평가).

6개 축을 0~5점으로 매긴다: 최신성·정확성(근거)·희소성·실용성·독창성(훅)·가독성.
여기 점수는 원고 텍스트로 '자동으로 잴 수 있는 것'만 잰다. 출처 페이지를 실제로 열어 대조했는지,
릴스 첫 1초 화면 같은 항목은 자동 판정하지 않고 manual 로 남긴다(완료로 표시하지 않는다).
모델 평가(LLM-as-judge)는 providers 계층이 붙으면 같은 축 이름으로 합산한다(Phase 2).

판정
  PASS  : 차단 사유 없음 + 총점 ≥ min_total + 모든 축 ≥ min_axis  (manual 항목은 별도 확인 필요)
  HOLD  : 위 조건 중 하나라도 실패 → 게시하지 않고 원고만 커밋 (AUTOMATION.md 5장)
"""
import re

from . import dedup as dedup_mod
from . import proofread
from .content import strip_marks, validate

AXES = ("freshness", "accuracy", "rarity", "practicality", "originality", "readability")
AXIS_KO = {"freshness": "최신성", "accuracy": "정확성(근거)", "rarity": "희소성", "practicality": "실용성",
           "originality": "독창성(훅)", "readability": "가독성"}
OFFICIAL = ("anthropic", "openai", "google", "gemini", "deepmind", "meta", "microsoft", "apple", "nvidia",
            "naver", "kakao", "네이버", "카카오", "과학기술정보통신부", "과기정통부", "정책브리핑", "도움말", "공식",
            "release notes", "릴리스 노트", "blog", "블로그", "support.", "claude.com")
TITLE_FORMULAS = {
    "숫자 목록": r"\d+\s*(가지|개|단계|초|분|배|%|명|원)",
    "무료·공짜": r"무료|공짜|0원|free",
    "뉴스·변화": r"바뀌었|바뀐|나왔|들어왔|온다|출시|공개|새로|업데이트|생겼",
    "의문형 반전": r"\?|근데|진짜",
    "전후 수치": r"\d.*(→|->).*\d",
    "그만·하는 법": r"그만|하는 법|만드는 법|쓰는 법|방법",
}
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_RE = re.compile(r"01[016789][-\s.]?\d{3,4}[-\s.]?\d{4}")
HANDLE_OK = re.compile(r"@ai\.sulab|@aisulab")
# LEARNINGS.md 1장 '구체 사실' = 개수·날짜·금액·배수·기능 이름. 기능·메뉴 이름은 따옴표나 메뉴 경로(›)로 쓴다.
CONCRETE_RE = re.compile(r"\d|['‘\"“][^'’\"”\n]{2,30}['’\"”]|›")
# 영어로 쓴 실제 제품·요금제·메뉴 이름(Plus, Activity, Customize …)도 구체 사실로 본다. 'AI' 같은 일반어는 제외.
NAME_RE = re.compile(r"\b(?!AI\b|SULAB\b)[A-Z][A-Za-z]+\b")


def has_concrete(s):
    text = s.get("title", "") + "\n" + s.get("body", "")
    return bool(CONCRETE_RE.search(text) or NAME_RE.search(text))


def _clamp(x):
    return max(0, min(5, round(x, 1)))


def _all_lines(post):
    for s in post.body_slides:
        for line in s.get("body", "").split("\n"):
            if line.strip():
                yield strip_marks(line)


def score_freshness(post):
    ds = [d for d in post.source_dates if not post.date or d <= post.date]
    evergreen = post.pillar in ("GUIDE", "PROMPT")
    if not ds or not post.date:
        return (3 if evergreen else 1), "출처에 날짜가 없음" + (" (가이드형이라 감점 작음)" if evergreen else "")
    age = (post.date - max(ds)).days
    steps = [(2, 5), (4, 4), (7, 3), (14, 2)] if not evergreen else [(30, 5), (90, 4), (180, 3), (365, 2)]
    for limit, pts in steps:
        if age <= limit:
            return pts, f"가장 최근 출처 날짜와 {age}일 차이"
    return 1, f"가장 최근 출처 날짜와 {age}일 차이"


def score_accuracy(post):
    srcs, pts, why = post.sources, 0, []
    if srcs:
        pts += 2; why.append("출처 표기 있음")
    if post.source_dates:
        pts += 1; why.append("출처 날짜 있음")
    blob = " ".join(srcs).lower()
    if any(o in blob for o in OFFICIAL):
        pts += 1; why.append("공식 출처 기관·문서")
    if "source" in post.data.get("caption_footer", "").lower() or any(s.get("source") for s in post.slides):
        pts += 1; why.append("캡션/슬라이드 출처 이중 표기")
    return _clamp(pts), ", ".join(why) or "출처 없음"


def score_rarity(hits):
    if any(h["level"] == "duplicate" for h in hits):
        return 0, "중복 의심: " + hits[0]["post"]
    if hits:
        return _clamp(4 - hits[0]["similarity"] * 10), f"관련 주제 {len(hits)}건 (최대 {hits[0]['similarity']})"
    return 5, "최근 14일 안에 겹치는 주제 없음"


def score_practicality(post):
    cap, pts, why = post.caption_ko, 0.0, []
    if "📋" in cap:
        pts += 1.5; why.append("복사용/시작법 있음")
    if "⚠️" in cap:
        pts += 1; why.append("주의사항 있음")
    if any(s.get("visual") in ("prompt", "steps") for s in post.slides) or "→" in cap:
        pts += 1; why.append("따라 하는 단계")
    bodies = post.body_slides
    if bodies:
        ratio = sum(has_concrete(s) for s in bodies) / len(bodies)
        pts += 1.5 * ratio; why.append(f"숫자·기능 이름 있는 본문 장 {ratio:.0%}")
    elif re.search(r"\d", cap):
        pts += 1; why.append("캡션에 구체 숫자")
    return _clamp(pts), ", ".join(why) or "실천 정보 부족"


def title_formulas(title):
    return [k for k, rx in TITLE_FORMULAS.items() if re.search(rx, title, re.I)]


def score_originality(post, banned):
    title, pts, why = post.cover_title, 0.0, []
    f = title_formulas(title)
    if f:
        pts += 2; why.append("제목 공식: " + "/".join(f))
    first = post.caption_ko.strip().split("\n")[0] if post.caption_ko.strip() else ""
    if first and len(first) <= 45:
        pts += 1; why.append("한 줄 훅")
    hit = [b for b in banned if b.strip() and b.strip() in post.text_blob()]
    if not hit:
        pts += 1; why.append("금지 표현 없음")
    else:
        why.append("금지 표현: " + ", ".join(hit))
    if re.search(r"\d", title):
        pts += 1; why.append("제목에 숫자")
    return _clamp(pts), ", ".join(why)


def score_readability(post, q):
    pts, why = 5.0, []
    lines = list(_all_lines(post))
    if lines:
        long_ = [l for l in lines if len(l) > 36]
        if long_:
            pts -= min(2, len(long_) * 0.5); why.append(f"36자 넘는 줄 {len(long_)}개")
        for s in post.body_slides:
            n = len([l for l in s.get("body", "").split("\n") if l.strip()])
            if n < 2 or n > 5:
                pts -= 0.5; why.append(f"{s.get('num')}번 본문 {n}줄")
    for s in post.slides:
        if s.get("type") in ("cover", "body") and s.get("title", "").count("\n") > 1:
            pts -= 1; why.append("3줄 이상 제목")
    n_tags = len(post.hashtags)
    if not q["hashtags_min"] <= n_tags <= q["hashtags_max"]:
        pts -= 1; why.append(f"해시태그 {n_tags}개")
    if not 5 <= len(post.slides) <= 8:
        pts -= 1; why.append(f"슬라이드 {len(post.slides)}장")
    if not lines and post.theme == "recorded":
        why.append("녹화 테마: 슬라이드 글은 영상 안에 있어 자동 검사 불가")
    return _clamp(pts), ", ".join(why) or "기준 충족"


def checklist(post, hits, banned):
    """references/LEARNINGS.md 4장 품질 점검표. status = pass | fail | manual."""
    title = post.cover_title
    bodies = post.body_slides
    blob = post.text_blob()

    def item(n, label, status, note=""):
        return {"no": n, "item": label, "status": status, "note": note}

    out = [item(1, "표지 제목 공식 + 숫자/결과", "pass" if title_formulas(title) else "fail", "/".join(title_formulas(title)))]
    if bodies:
        miss = [s.get("num") for s in bodies if not has_concrete(s)]
        out.append(item(2, "본문 장마다 숫자·구체 사실", "fail" if miss else "pass",
                        f"숫자·기능 이름 없는 장: {miss}" if miss else ""))
    else:
        out.append(item(2, "본문 장마다 숫자·구체 사실", "manual", "녹화 테마: 영상 확인 필요"))
    if post.theme == "recorded":
        out.append(item(3, "실제 녹화 또는 '설명용 연출' 표시", "pass", "실제 화면 녹화"))
    elif post.theme == "guide":
        out.append(item(3, "실제 녹화 또는 '설명용 연출' 표시", "pass", "guide.py 가 자동 표시"))
    else:
        out.append(item(3, "실제 녹화 또는 '설명용 연출' 표시", "pass", "render.py 가 '예시 이미지' 자동 표시"))
    out.append(item(4, "출처를 직접 열어 숫자 대조", "manual", f"출처 {len(post.sources)}건 — 자동 확인 불가"))
    out.append(item(5, "릴스 첫 1초 글자·훅", "manual", "reel.mp4 프레임 확인 필요"))
    out.append(item(6, "릴스 자막 1.5초 이상 정지 없음", "manual", "reel.mp4 확인 필요"))
    has_dm = bool(post.data.get("dm_keyword"))
    out.append(item(7, "보상 있는 댓글 유도 또는 공유 부탁", "fail" if has_dm else "pass",
                    "DM 자동 발송 도구 없이 dm_keyword 사용" if has_dm else ""))
    cap = post.caption_ko
    out.append(item(8, "캡션만 읽어도 핵심(⚠️ + 📋)", "pass" if ("⚠️" in cap and "📋" in cap) else "fail"))
    pii = [m for m in EMAIL_RE.findall(blob) if not HANDLE_OK.search(m)] + PHONE_RE.findall(blob)
    out.append(item(9, "개인정보 노출 없음(텍스트)", "fail" if pii else "pass",
                    f"의심 {len(pii)}건" if pii else "화면 속 개인정보는 별도 확인"))
    out.append(item(10, "다른 계정 문장·디자인 베끼지 않음", "manual", "사람/모델 검수"))
    bad = proofread.typos(post)
    out.append(item(11, "맞춤법·오타(자동 사전)", "fail" if bad else "pass",
                    "; ".join(bad[:5]) if bad else "사전 밖 오타는 4장 최종 검수에서 확인"))
    out.append(item(12, "최종 검수: 완성 슬라이드·릴스를 직접 읽음", "manual", "AUTOMATION.md 4장 → review.md"))
    return out


def evaluate(post, others=(), brand=None):
    q = (brand or {}).get("quality") or {"min_total": 18, "min_axis": 2, "banned_phrases": [], "hashtags_min": 3, "hashtags_max": 8}
    window = (brand or {}).get("dedup_window_days", 14)
    errors, warnings = validate(post)
    hits = dedup_mod.check(post, others, window)
    scores = {}
    for axis, (pts, why) in {
        "freshness": score_freshness(post),
        "accuracy": score_accuracy(post),
        "rarity": score_rarity(hits),
        "practicality": score_practicality(post),
        "originality": score_originality(post, q["banned_phrases"]),
        "readability": score_readability(post, q),
    }.items():
        scores[axis] = {"score": pts, "why": why}
    total = round(sum(v["score"] for v in scores.values()), 1)
    cl = checklist(post, hits, q["banned_phrases"])

    blockers = [f"스키마: {e}" for e in errors]
    blockers += [f"중복 의심: {h['post']} ({h['similarity']})" for h in hits if h["level"] == "duplicate"]
    blockers += [f"점검표 {c['no']}번 실패: {c['item']} {c['note']}".strip() for c in cl if c["status"] == "fail"]
    if not post.sources:
        blockers.append("출처 없음")
    if total < q["min_total"]:
        blockers.append(f"총점 {total} < 기준 {q['min_total']}")
    low = [AXIS_KO[a] for a in AXES if scores[a]["score"] < q["min_axis"]]
    if low:
        blockers.append(f"기준 미달 축({q['min_axis']}점 미만): {', '.join(low)}")
    manual = [c for c in cl if c["status"] == "manual"]
    return {
        "post": post.path.as_posix(),
        "decision": "HOLD" if blockers else "PASS",
        "total": total,
        "max_total": 5 * len(AXES),
        "scores": scores,
        "blockers": blockers,
        "warnings": warnings + proofread.warnings(post) + [f"관련 주제: {h['post']} ({h['similarity']}, 공통어 {h['shared_terms']})"
                                for h in hits if h["level"] == "related"],
        "manual_checks": [f"{c['no']}. {c['item']} — {c['note']}" for c in manual],
        "checklist": cl,
        "dedup": hits,
        "method": "rule-based-v1",
    }
