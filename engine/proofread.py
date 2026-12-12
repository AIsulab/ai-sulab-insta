"""맞춤법·오타 자동 검사 (규칙 기반, 표준 라이브러리만).

대표 지시(2026-12-12): "오타를 확인한 뒤 최종검수를 마친 뒤 업로드".
여기서는 '틀린 게 확실한' 표기만 잡는다(오탐을 줄이려고 사전을 좁게 유지).
사전에 없는 오타·띄어쓰기·어색한 문장은 잡지 못한다 → AUTOMATION.md 4장 '최종 검수'에서 사람/모델이 슬라이드를 직접 읽는다.

typos()   : 확실한 오타 → 품질 점검표 11번 실패(게시 차단)
warnings(): 확인이 필요한 것(같은 낱말 반복, 따옴표 짝, 이중 공백) → 경고만
"""
import re

# (틀린 표기 정규식, 바른 표기). 항상 틀리는 것만 넣는다.
TYPO_RULES = [
    (r"껵", "껐 (예: 껐는데)"),
    (r"됬", "됐"),
    (r"됀", "된"),
    (r"되요", "돼요"),
    (r"되서(?=[\s,.!?]|$)", "돼서"),
    (r"않\s?(돼|됨)", "안 돼/안 됨"),
    (r"[할줄볼갈올될드릴]께(?=[\s,.!?요]|$)", "-ㄹ게 (예: 할게)"),
    (r"몇일", "며칠"),
    (r"어떻해", "어떡해"),
    (r"금새", "금세"),
    (r"역활", "역할"),
    (r"희안", "희한"),
    (r"왠만", "웬만"),
    (r"웬지", "왠지"),
    (r"뵈요", "봬요"),
    (r"설레임", "설렘"),
    (r"오랫만", "오랜만"),
    (r"일일히", "일일이"),
    (r"깨끗히", "깨끗이"),
    (r"곰곰히", "곰곰이"),
    (r"틈틈히", "틈틈이"),
    (r"있슴", "있음"),
    (r"없슴", "없음"),
    (r"바껴", "바뀌어"),
    (r"어의없", "어이없"),
    (r"구지(?=\s|$)", "굳이"),
]
# 홀로 남은 자모(ㄱ, ㅏ …)는 입력 깨짐. ㅋ·ㅎ·ㅠ·ㅜ 는 의도된 표현으로 본다.
JAMO_RE = re.compile(r"[ㄱ-ㅊㅌㅍㅏ-ㅛㅝ-ㅟㅡ-ㅣ]")
REPEAT_RE = re.compile(r"(?<![\w])([가-힣A-Za-z]{2,})\s+\1(?![\w])")
PAIRS = (("‘", "’"), ("“", "”"), ("(", ")"), ("[", "]"))


def _texts(post):
    """(어디, 글) 목록: 슬라이드 제목·본문, 캡션."""
    from .content import strip_marks
    out = []
    for s in post.slides:
        n = s.get("num", "?")
        for key in ("title", "body"):
            t = strip_marks(s.get(key, "") or "")
            if t.strip():
                out.append((f"{n}번 장 {'제목' if key == 'title' else '본문'}", t))
    if post.caption_ko.strip():
        out.append(("캡션", post.caption_ko))
    return out


def check_text(text):
    found = []
    for rx, right in TYPO_RULES:
        for m in re.finditer(rx, text):
            found.append((m.group(0), right))
    for m in JAMO_RE.finditer(text):
        found.append((m.group(0), "홀로 남은 자모 — 입력 깨짐"))
    return found


def typos(post):
    out = []
    for where, text in _texts(post):
        for wrong, right in check_text(text):
            out.append(f"{where}: '{wrong}' → {right}")
    return out


def warnings(post):
    out = []
    for where, text in _texts(post):
        for m in REPEAT_RE.finditer(text):
            out.append(f"{where}: 같은 낱말 반복 '{m.group(0)}'")
        for a, b in PAIRS:
            if text.count(a) != text.count(b):
                out.append(f"{where}: 짝이 안 맞는 {a}{b}")
        if text.count('"') % 2:
            out.append(f"{where}: 짝이 안 맞는 \"")
        if re.search(r"[^\s] {2,}[^\s]", text):
            out.append(f"{where}: 띄어쓰기 두 칸")
    return out
