"""주제 중복 검사.

기준(AUTOMATION.md 2장): 같은 주제를 최근 14일 안에 올렸으면 고르지 않는다.

판정 순서
1. 명시적 주제 키: content.json 의 "topic"(예: "claude/projects")이 같으면 → duplicate
2. 본문 TF-IDF 코사인 유사도(조사를 떼어 낸 낱말 기준, 비교 대상 전체를 말뭉치로 사용)
   - DUP_THRESHOLD 이상 → duplicate (거의 같은 원고)
   - RELATED_THRESHOLD 이상 → related (같은 기능을 다른 각도로 다룸: 경고, 사람이 판단)

한계: 표현이 전혀 다른 같은 주제는 놓칠 수 있다. 그래서 새 원고에는 "topic" 키를 꼭 넣고,
Phase 2 에서 모델 공급자 계층의 임베딩 비교로 보강한다. 임계값 근거는 tests/test_dedup.py.
"""
import collections
import math
import re

DUP_THRESHOLD = 0.35
RELATED_THRESHOLD = 0.08
_PARTICLES = ("에서는", "으로", "에서", "에게", "까지", "부터", "처럼", "이나", "이랑", "랑",
              "가", "이", "는", "은", "를", "을", "에", "로", "도", "만", "의", "와", "과")


def tokens(text):
    out = []
    for w in re.findall(r"[0-9a-z가-힣]+", (text or "").lower()):
        if re.search(r"[가-힣]", w) and re.search(r"(요|다|죠|까)$", w):
            continue  # 서술어(…해요, …된다)는 주제를 나타내지 않는다
        for p in _PARTICLES:
            if w.endswith(p) and len(w) - len(p) >= 2:
                w = w[: -len(p)]
                break
        if len(w) >= 2 and not w.isdigit():
            out.append(w)
    return out


def _vectors(posts):
    docs = [collections.Counter(tokens(p.text_blob())) for p in posts]
    n = len(docs)
    df = collections.Counter(t for d in docs for t in d)
    return [{t: (1 + math.log(c)) * math.log((n + 1) / (df[t] + 0.5)) for t, c in d.items()} for d in docs]


def _cos(a, b):
    num = sum(v * b.get(t, 0.0) for t, v in a.items())
    den = math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()))
    return num / den if den else 0.0


def topic_key(post):
    t = post.data.get("topic")
    return t.strip().lower() if isinstance(t, str) and t.strip() else None


def check(post, others, window_days=14):
    """post 와 기간 안의 다른 게시물을 비교. 결과는 유사도 높은 순 목록."""
    pool = [o for o in others if o.path.resolve() != post.path.resolve()
            and not (post.date and o.date and abs((post.date - o.date).days) > window_days)]
    if not pool:
        return []
    vecs = _vectors([post, *pool])
    me, hits = vecs[0], []
    key = topic_key(post)
    for o, v in zip(pool, vecs[1:]):
        s = _cos(me, v)
        same_key = key is not None and key == topic_key(o)
        if same_key or s >= RELATED_THRESHOLD:
            shared = sorted(set(me) & set(v), key=lambda t: -me[t] * v[t])[:5]
            level = "duplicate" if same_key or s >= DUP_THRESHOLD else "related"
            hits.append({"post": o.path.as_posix(), "similarity": round(s, 3), "level": level,
                         "same_topic_key": same_key, "shared_terms": shared})
    return sorted(hits, key=lambda h: (h["level"] != "duplicate", -h["similarity"]))
