"""게시물 폴더(content.json) 읽기 + 스키마 검증.

지원 테마(기존 렌더러와 같은 값):
  news     : render.py 기본 테마. body 슬라이드 visual = intro/phone/chat/tv/train/gauge
  guide    : guide.py. body 슬라이드 visual = prompt/steps/chat/window/stat
  recorded : tools/rec/ 로 만든 실제 화면 녹화. slides = [{"type": "video", "file": ...}], 제목은 최상위 title
"""
import dataclasses
import datetime as dt
import json
import pathlib
import re

THEMES = {"news", "guide", "recorded"}
PILLARS = {"NEWS", "GUIDE", "PROMPT", "WEEKLY"}
NEWS_VISUALS = {"intro", "phone", "chat", "tv", "train", "gauge"}
GUIDE_VISUALS = {"prompt", "steps", "chat", "window", "stat", "compare", "terminal"}
ID_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-[a-z0-9][a-z0-9-]*$")
DATE_RE = re.compile(r"(20\d{2})\s*[.\-/년]\s*(\d{1,2})\s*[.\-/월]\s*(\d{1,2})")


def strip_marks(t):
    """==강조== 표시와 줄바꿈을 걷어낸 평문."""
    return re.sub(r"==(.+?)==", r"\1", t or "").replace("\n", " ").strip()


def parse_dates(text):
    out = []
    for y, m, d in DATE_RE.findall(text or ""):
        try:
            out.append(dt.date(int(y), int(m), int(d)))
        except ValueError:
            pass
    return out


@dataclasses.dataclass
class Post:
    path: pathlib.Path
    data: dict

    @property
    def id(self):
        return self.data.get("id") or self.path.name

    @property
    def date(self):
        m = ID_RE.match(self.path.name) or ID_RE.match(self.id)
        return dt.date.fromisoformat(m.group(1)) if m else None

    @property
    def theme(self):
        return self.data.get("theme", "news")

    @property
    def pillar(self):
        return self.data.get("pillar", "NEWS")

    @property
    def slides(self):
        return self.data.get("slides", [])

    @property
    def cover_title(self):
        if self.data.get("title"):
            return strip_marks(self.data["title"])
        for s in self.slides:
            if s.get("type") == "cover" and s.get("title"):
                return strip_marks(s["title"])
        return ""

    @property
    def body_slides(self):
        # recorded 테마는 type=video 이고 role=body 로 본문 장을 표시한다
        return [s for s in self.slides if s.get("type") == "body" or s.get("role") == "body"]

    @property
    def caption_ko(self):
        return self.data.get("caption_ko", "")

    @property
    def hashtags(self):
        return [h for h in self.data.get("hashtags", "").split() if h.startswith("#")]

    @property
    def sources(self):
        """원고에 적힌 출처 문구 전부(최상위·슬라이드별·캡션 푸터)."""
        out = [self.data.get("source", "")]
        out += [s.get("source", "") for s in self.slides]
        footer = self.data.get("caption_footer", "")
        out += [l for l in footer.split("\n") if "source" in l.lower() or "출처" in l]
        return [s for s in out if s and s.strip()]

    @property
    def source_dates(self):
        ds = []
        for s in self.sources:
            ds += parse_dates(s)
        return sorted(set(ds))

    def text_blob(self):
        """중복·품질 검사용 평문 전체."""
        parts = [self.cover_title, self.data.get("tool", ""), self.caption_ko]
        for s in self.slides:
            parts += [strip_marks(s.get("title", "")), strip_marks(s.get("body", ""))]
        return "\n".join(p for p in parts if p)

    def files(self):
        return sorted(p.relative_to(self.path).as_posix() for p in self.path.rglob("*") if p.is_file())


def load_post(path):
    path = pathlib.Path(path)
    f = path / "content.json"
    if not f.exists():
        raise FileNotFoundError(f"content.json 이 없어요: {path}")
    return Post(path, json.loads(f.read_text(encoding="utf-8")))


def iter_posts(root):
    root = pathlib.Path(root)
    for d in sorted(root.iterdir()) if root.exists() else []:
        if (d / "content.json").exists():
            yield load_post(d)


def validate(post):
    """스키마 오류 목록(errors)과 경고(warnings). errors 가 있으면 렌더·게시 불가."""
    c, errors, warnings = post.data, [], []
    if not ID_RE.match(post.path.name):
        errors.append(f"폴더 이름은 YYYY-MM-DD-영문슬러그 형식이어야 해요: {post.path.name}")
    if c.get("id") and c["id"] != post.path.name:
        warnings.append(f"id({c['id']})와 폴더 이름({post.path.name})이 달라요")
    theme = c.get("theme", "news")
    if theme not in THEMES:
        errors.append(f"알 수 없는 theme: {theme}")
    if c.get("pillar", "NEWS") not in PILLARS:
        errors.append(f"알 수 없는 pillar: {c.get('pillar')}")
    for k in ("category", "source", "caption_ko", "hashtags"):
        if not str(c.get(k, "")).strip():
            errors.append(f"필수 항목이 비어 있어요: {k}")
    slides = c.get("slides")
    if not isinstance(slides, list) or not slides:
        errors.append("slides 가 비어 있어요")
        return errors, warnings
    if len(slides) > 10:
        errors.append(f"슬라이드는 인스타 캐러셀 한도 10장 이하여야 해요: {len(slides)}장")
    elif len(slides) > 8:
        warnings.append(f"운영 기준은 최대 8장이에요: {len(slides)}장")

    if theme == "recorded":
        if not c.get("title"):
            errors.append("recorded 테마는 최상위 title 이 필요해요")
        for i, s in enumerate(slides, 1):
            if s.get("type") != "video" or not s.get("file"):
                errors.append(f"{i}번 슬라이드: recorded 테마는 type=video, file 이 필요해요")
            elif not (post.path / s["file"]).exists():
                warnings.append(f"{i}번 슬라이드 영상이 아직 없어요: {s['file']}")
        return errors, warnings

    visuals = NEWS_VISUALS if theme == "news" else GUIDE_VISUALS
    if slides[0].get("type") != "cover":
        errors.append("첫 슬라이드는 cover 여야 해요")
    if slides[-1].get("type") != "cta":
        warnings.append("마지막 슬라이드가 cta 가 아니에요")
    for i, s in enumerate(slides, 1):
        t = s.get("type")
        if t not in ("cover", "body", "cta"):
            errors.append(f"{i}번 슬라이드: 알 수 없는 type {t}")
            continue
        if not s.get("title"):
            errors.append(f"{i}번 슬라이드: title 이 없어요")
        if t == "cover" and s.get("title", "").count("\n") > 1:
            warnings.append(f"{i}번 표지 제목이 3줄 이상이에요")
        if t == "body":
            if not s.get("body"):
                errors.append(f"{i}번 슬라이드: body 가 없어요")
            if "num" not in s:
                errors.append(f"{i}번 슬라이드: num 이 없어요")
            v = s.get("visual")
            if not s.get("image") and v not in visuals:
                errors.append(f"{i}번 슬라이드: {theme} 테마에서 쓸 수 없는 visual '{v}' (가능: {sorted(visuals)})")
            req = {"prompt": ["prompt"], "steps": ["steps"], "chat": ["chat"], "stat": ["stat"]}.get(v, [])
            for k in req:
                if theme == "guide" and k not in s:
                    errors.append(f"{i}번 슬라이드: visual '{v}' 는 '{k}' 값이 필요해요")
    if c.get("dm_keyword"):
        warnings.append("dm_keyword 가 있는데 DM 자동 발송 도구가 아직 없어요(AUTOMATION.md 3장)")
    return errors, warnings
