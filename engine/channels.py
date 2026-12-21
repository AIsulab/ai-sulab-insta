"""채널별 규격과 원고 → 채널 게시안 변환(dry-run).

원칙
- 원고(content.json·caption.txt)에 없는 사실은 만들지 않는다. 줄이기·순서 바꾸기·표기 바꾸기만 한다.
- 길이를 맞출 때는 문장(줄) 단위로 자른다. 문장 중간을 자르지 않는다.
- 여기서는 게시안(plan)만 만든다. 실제 게시는 publishers(Make·Aside·API)가 하고, 승인 없이 실행하지 않는다.

규격 값은 각 플랫폼 공개 문서 기준이며, 바뀔 수 있어 "verify" 표시가 있는 값은 리서치(GEMINI.md) 과제로 확인한다.
"""
import re
import unicodedata

from .brand import cdn_url
from . import publishing

SPECS = {
    "instagram_carousel": {"label": "인스타 캐러셀", "text_limit": 2200, "media": "slides/NN.mp4 (2~10개)", "max_media": 10},
    "instagram_reel":     {"label": "인스타 릴스", "text_limit": 2200, "media": "reel.mp4 (9:16)"},
    "facebook_reel":      {"label": "페이스북 릴스", "text_limit": 2200, "media": "reel.mp4"},
    "youtube_short":      {"label": "유튜브 쇼츠", "title_limit": 100, "text_limit": 5000, "media": "reel.mp4 (Make 파일 크기 제한 시 reel_small.mp4)"},
    "x":                  {"label": "X", "text_limit": 280, "weighted": True, "max_media": 4, "media": "slides/01~04 + 답글 05~08"},
    "threads":            {"label": "스레드", "text_limit": 500, "max_media": 10, "media": "slides/NN.mp4"},
    "tiktok":             {"label": "틱톡", "text_limit": 2200, "media": "reel.mp4", "verify": "설명 글자 한도"},
    "naver_blog":         {"label": "네이버 블로그", "title_limit": 100, "max_tags": 10, "media": "slides/NN.png 업로드", "verify": "태그 개수 한도"},
    "wordpress":          {"label": "워드프레스", "media": "blog.html"},
}
TIKTOK_REQUIRED_TAGS = ["#AI", "#인공지능", "#AI뉴스"]


def x_length(text):
    """X(트위터) 가중 글자 수: 라틴·기본 문장부호 1, 한글·한자·이모지 등 2, 링크는 23."""
    text = re.sub(r"https?://\S+", "x" * 23, text)
    n = 0
    for ch in text:
        cp = ord(ch)
        light = cp <= 0x10FF or 0x2000 <= cp <= 0x200D or 0x2010 <= cp <= 0x201F or 0x2032 <= cp <= 0x2037
        if unicodedata.category(ch) == "Mn":
            continue
        n += 1 if light else 2
    return n


def _len(text, spec):
    return x_length(text) if spec.get("weighted") else len(text)


def fit(paragraphs, limit, measure=len, sep="\n\n"):
    """문단(또는 줄)을 앞에서부터 한도 안에서 채운다. 마지막 문단은 줄 단위로까지 잘라 본다."""
    out = []
    for p in paragraphs:
        cand = sep.join(out + [p])
        if measure(cand) <= limit:
            out.append(p)
            continue
        lines, keep = p.split("\n"), []
        for ln in lines:
            if measure(sep.join(out + ["\n".join(keep + [ln])])) <= limit:
                keep.append(ln)
            else:
                break
        if keep:
            out.append("\n".join(keep))
        break
    return sep.join(out)


def _paras(caption):
    return [p.strip() for p in caption.split("\n\n") if p.strip()]


def _media(post, brand, commit, pattern):
    files = sorted(p.relative_to(post.path).as_posix() for p in post.path.glob(pattern))
    if not commit:
        return [{"file": f} for f in files]
    return [{"file": f, "url": cdn_url(brand, commit, f"{post.path.as_posix()}/{f}")} for f in files]


def _x_safe(text):
    # X 에서 '@ai.sulab' 은 '@ai' 라는 다른 사람 계정을 부른다(prompts/aside-operator.md).
    return re.sub(r"@ai\.sulab", "인스타 ai.sulab", text)


def _full_caption(post):
    cap = post.path / "caption.txt"
    return cap.read_text(encoding="utf-8").rstrip() if cap.exists() else post.caption_ko.rstrip()


def adapt(post, channel, brand, commit=None):
    """채널 하나의 게시안. issues 가 비어 있지 않으면 게시 전 사람이 확인해야 한다."""
    spec = SPECS[channel]
    cfg = brand["channels"].get(channel, {})
    paras = _paras(post.caption_ko)
    tags = post.hashtags
    plan = {"channel": channel, "label": spec["label"], "delivery": cfg.get("delivery", "none"),
            "enabled": bool(cfg.get("enabled")), "issues": []}
    stopped = publishing.block_reason()
    if stopped:
        plan.update(enabled=False, delivery="none")
        plan["issues"].append(stopped)
        return plan
    if not cfg.get("enabled"):
        plan["issues"].append(cfg.get("disabled_reason", "브랜드 설정에서 꺼져 있음"))
        return plan

    if channel == "instagram_carousel":
        plan["text"] = _full_caption(post)
        plan["media"] = _media(post, brand, commit, "slides/[0-9][0-9].mp4")
        plan["options"] = {"thumb_offset": 3000}
        if not 2 <= len(plan["media"]) <= spec["max_media"]:
            plan["issues"].append(f"캐러셀 영상 {len(plan['media'])}개 (2~10개 필요)")
    elif channel == "instagram_reel":
        plan["text"] = _full_caption(post)
        plan["media"] = _media(post, brand, commit, "reel.mp4")
        plan["options"] = {"share_to_feed": False}
    elif channel == "facebook_reel":
        plan["text"] = "\n\n".join(p for p in [paras[0] if paras else "", " ".join(tags)] if p)
        plan["media"] = _media(post, brand, commit, "reel.mp4")
    elif channel == "youtube_short":
        title = post.cover_title
        suffix = " #shorts"
        plan["title"] = (title[: spec["title_limit"] - len(suffix)]).rstrip() + suffix
        plan["text"] = post.caption_ko.rstrip()
        small = _media(post, brand, commit, "reel_small.mp4")
        plan["media"] = small or _media(post, brand, commit, "reel.mp4")
    elif channel == "x":
        body = _x_safe(fit(paras[:2], spec["text_limit"], x_length))
        plan["text"] = body
        slides = _media(post, brand, commit, "slides/[0-9][0-9].mp4")
        plan["media"] = slides[:4]
        plan["thread"] = [{"text": "👇 이어서", "media": slides[4:8]}] if len(slides) > 4 else []
        if len(paras) >= 2 and body.count("\n\n") < 1:
            plan["issues"].append("280자(가중) 한도 때문에 둘째 문단이 잘렸어요 — 사람이 줄여 쓰기 권장")
    elif channel == "threads":
        plan["text"] = fit(paras[:3], spec["text_limit"])
        plan["media"] = _media(post, brand, commit, "slides/[0-9][0-9].mp4")[: spec["max_media"]]
    elif channel == "tiktok":
        base = fit(paras[:2], 1500)
        extra = [t for t in tags if t not in TIKTOK_REQUIRED_TAGS][:2]
        plan["text"] = base + "\n\n" + " ".join(TIKTOK_REQUIRED_TAGS + extra)
        plan["media"] = _media(post, brand, commit, "reel.mp4")
        plan["options"] = {"ai_generated_label": False}
    elif channel == "naver_blog":
        plan["title"] = f"{post.cover_title} — 핵심 정리"[: spec["title_limit"]]
        plan["tags"] = [t.lstrip("#") for t in tags][: spec["max_tags"]]
        plan["body_html"] = "blog.html"
        plan["media"] = _media(post, brand, commit, "slides/[0-9][0-9].png")
        plan["options"] = {"category": "AI 활용"}
        if not (post.path / "blog.html").exists():
            plan["issues"].append("blog.html 이 없어요 (python3 blog.py <폴더> <커밋> 먼저)")
    elif channel == "wordpress":
        plan["issues"].append("워드프레스 게시기는 아직 없어요")

    if "text" in plan:
        n = _len(plan["text"], spec)
        plan["text_length"] = n
        if spec.get("text_limit") and n > spec["text_limit"]:
            plan["issues"].append(f"글자 수 {n} > 한도 {spec['text_limit']}")
        if channel == "x" and "@ai.sulab" in plan["text"]:
            plan["issues"].append("X 글에 @ai.sulab 이 남아 있어요")
    if "media" in plan and not plan["media"]:
        plan["issues"].append("첨부할 파일이 아직 없어요 (build.py 먼저)")
    for k in ("text", "title"):
        if k in plan and "==" in plan[k]:
            plan[k] = re.sub(r"==(.+?)==", r"\1", plan[k])
    return plan


def plan_all(post, brand, commit=None, channels=None):
    names = channels or list(brand["channels"].keys())
    unknown = [c for c in names if c not in SPECS]
    if unknown:
        raise KeyError(f"알 수 없는 채널: {unknown} (가능: {sorted(SPECS)})")
    return [adapt(post, c, brand, commit) for c in names]
