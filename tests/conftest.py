import copy
import json
import pathlib
import shutil
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.brand import load_brand  # noqa: E402
from engine.content import load_post  # noqa: E402

GUIDE_SAMPLE = {
    "id": "2026-12-10-chatgpt-prompts",
    "theme": "guide",
    "pillar": "PROMPT",
    "topic": "chatgpt/meeting-notes",
    "category": "AI GUIDE | 챗GPT",
    "source": "출처 · OpenAI 도움말 센터(2026.12.08)",
    "slides": [
        {"type": "cover", "title": "회의록 ==3분== 만에 끝내는\n프롬프트 5가지"},
        {"type": "body", "num": 1, "visual": "prompt", "prompt": "회의 메모를 요약해 줘", "title": "요약은 ==1줄==로",
         "body": "회의 메모를 붙여 넣으면 결정 3개만 뽑아요.\n담당자와 마감일도 1줄씩 정리해요.\n무료 플랜에서도 바로 돼요.\n메모 정리 시간이 10분에서 3분으로 줄어요."},
        {"type": "body", "num": 2, "visual": "steps", "steps": ["메모 복사", "프롬프트 붙이기", "결과 확인"], "title": "==3단계==면 끝",
         "body": "1단계 메모를 복사해요.\n2단계 프롬프트 뒤에 붙여요.\n3단계 표로 받아요.\n처음 한 번만 저장해 두면 돼요."},
        {"type": "body", "num": 3, "visual": "stat", "stat": "5", "unit": "개", "title": "복붙 프롬프트 ==5개==",
         "body": "요약·할 일·메일 초안·회고·다음 안건까지 5개예요.\n캡션 복사용에 원문을 모두 넣었어요.\n괄호 안만 바꿔 쓰면 돼요.\n팀 메신저에 바로 붙여도 돼요."},
        {"type": "body", "num": 4, "visual": "chat", "chat": [["me", "요약해 줘"], ["ai", "결정 3개예요"]], "title": "활용 예시 ==3가지==",
         "body": "주간 회의 결정 사항 3개 정리.\n고객 통화 메모를 메일 초안 1개로.\n강의 노트를 복습 질문 5개로.\n한 번 써 보면 매주 쓰게 돼요."},
        {"type": "cta", "title": "오늘 회의부터\n써 볼까요?", "body": "저장해 두고\n필요할 때 꺼내 쓰세요"},
    ],
    "caption_ko": "회의록 정리, 이제 3분이면 돼요 📝\n\n챗GPT에 회의 메모를 붙여 넣으면 결정·할 일·마감일을 표로 정리해 줘요.\n\n① 요약 ② 할 일 ③ 메일 초안 ④ 회고 ⑤ 다음 안건\n\n⚠️ 알아 둘 것\n· 회사 기밀은 넣기 전에 사내 규정을 확인하세요.\n\n📋 복사용\n아래 회의 메모에서 결정 사항 3개와 담당자를 표로 정리해 줘: [메모]\n\n📌 저장해 두고 회의 끝나면 꺼내 쓰세요.",
    "caption_en": "Meeting notes in 3 minutes.",
    "caption_footer": "Editor ・ SULAB\nSource ・ OpenAI Help Center (2026.12.08)",
    "hashtags": "#챗GPT #ChatGPT #AI활용 #회의록 #프롬프트 #업무자동화",
}


@pytest.fixture
def publishing_allowed(tmp_path, monkeypatch):
    """종전 변환·기록 동작 검증 전용 설정. 운영 중지 설정은 바꾸지 않는다."""
    from engine import publishing
    policy = tmp_path / "publishing.json"
    policy.write_text('{"enabled": true}', encoding="utf-8")
    monkeypatch.setattr(publishing, "CONFIG_PATH", policy)


@pytest.fixture
def brand(publishing_allowed):
    b = load_brand()
    for name, cfg in b["channels"].items():
        if name != "wordpress":
            cfg["enabled"] = True
    return b


@pytest.fixture
def make_post(tmp_path):
    """content dict 로 임시 게시물 폴더를 만든다. media=True 면 빈 슬라이드·릴스 파일도 만든다."""
    def _make(data=None, name=None, media=False, root=None):
        data = copy.deepcopy(data if data is not None else GUIDE_SAMPLE)
        d = (root or tmp_path / "posts") / (name or data.get("id"))
        d.mkdir(parents=True)
        (d / "content.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        if media:
            (d / "slides").mkdir()
            for i in range(1, len(data["slides"]) + 1):
                (d / "slides" / f"{i:02d}.mp4").write_bytes(b"")
                (d / "slides" / f"{i:02d}.png").write_bytes(b"")
            (d / "reel.mp4").write_bytes(b"")
        return load_post(d)
    return _make


@pytest.fixture
def repo_post(tmp_path):
    """저장소의 실제 게시물을 임시 폴더로 복사(원본은 건드리지 않음). 영상은 빈 파일로 대체."""
    def _copy(rel):
        src = ROOT / rel
        dst = tmp_path / "posts" / src.name
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.mp4", "*.png", "*.jpg"))
        for f in src.rglob("*"):
            if f.suffix in (".mp4", ".png", ".jpg"):
                (dst / f.relative_to(src)).parent.mkdir(parents=True, exist_ok=True)
                (dst / f.relative_to(src)).write_bytes(b"")
        return load_post(dst)
    return _copy


REPO_POSTS = ["posts/2026-12-03-modu-ai", "posts/2026-12-04-claude-watch-pm",
              "posts/2026-12-05-claude-projects-new", "drafts/2026-12-05-claude-project"]
