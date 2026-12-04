"""AI SULAB v2 원고 자동 생성기.

fetch_trends.py로 수집한 최신 AI 트렌드(또는 --topic 지정 주제)를 바탕으로
레퍼런스 6개 계정(@prompt_what, @ai.trend.kr, @readasesang.ai, @clauder.kr, @reborn.ax, @thesanskaarsingh)
스타일의 content.json + caption.txt를 자동 생성한다.

LLM 우선순위:
  1) GEMINI_API_KEY (REST API)
  2) OPENAI_API_KEY (REST API)
  3) 로컬 codex exec CLI (API 키 없이 로컬 PC에서 실행할 때)
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import urllib.request
from datetime import datetime, timezone, timedelta

import fetch_trends

ROOT = pathlib.Path(__file__).parent
KST = timezone(timedelta(hours=9))

CATEGORY_BY_WEEKDAY = {
    0: ("AI NEWS | 글로벌", "최신 AI 신기능·모델 업데이트 핵심 정리"),
    1: ("AI GUIDE | 실전", "당장 따라 쓰는 AI 툴·프롬프트 가이드"),
    2: ("CLAUDE TIP | 워크플로우", "클로드 코드·MCP·바이브코딩 실전 세팅"),
    3: ("AI WORKFLOW | 자동화", "노코드·에이전트 업무 자동화 레시피"),
    4: ("AI GUIDE | 툴 비교", "실무 생산성을 바꾸는 AI 툴 비교·활용법"),
    5: ("AI NEWS | 위클리", "이번 주 가장 핫한 AI 핵심 이슈 요약"),
    6: ("AI WORKFLOW | 프롬프트", "복사해서 바로 쓰는 고효율 프롬프트·자동화"),
}

SYSTEM_PROMPT = """너는 팔로워 20만+ 성장형 AI 인스타그램 매거진 '@ai.sulab'의 수석 에디터야.
벤치마크 레퍼런스: @prompt_what, @ai.trend.kr, @readasesang.ai, @clauder.kr, @reborn.ax, @thesanskaarsingh.

[절대 규칙]
- 기존 소상공인/1인사업자 포지셔닝은 쓰지 않는다.
- 타깃은 최신 AI 툴·프롬프트·클로드 코드·바이브코딩·자동화에 관심 있는 실무자·크리에이터·개발자·AI 입문자다.
- 표지 제목은 반드시 2줄(\n 구분)이며, 숫자나 체감형 훅("이제 ~됩니다", "3분 만에 끝내는 ~", "~ 몰랐다면 손해")을 쓴다.
- 본문은 총 8장 구성: cover(1) + body(6) + cta(1).
- 각 body 슬라이드는 visual 타입 6종 중 내용에 가장 잘 맞는 것을 섞어 쓴다:
  1. "cards": visual_data={"badge": "...", "headline": "...", "items": [{"tag":"...", "title":"...", "sub":"..."} x 3]}
  2. "terminal": visual_data={"title": "terminal — ...", "lines": [{"type":"cmd"|"out"|"ok"|"warn", "text":"..."} x 3~5]}
  3. "workflow": visual_data={"nodes": [{"icon":"⚡", "label":"...", "sub":"..."} x 3], "caption":"..."}
  4. "compare": visual_data={"left": {"badge":"BEFORE","title":"...","items":["...","..."]}, "right": {"badge":"AFTER","title":"...","items":["...","..."]}}
  5. "metric": visual_data={"label":"...", "value":"...", "unit":"...", "percent": 85, "pills":["...","..."]}
  6. "prompt_box": visual_data={"prompt_label":"PROMPT","prompt":"...","result_label":"AI OUTPUT","result":"...","tags":["...","..."]}
- 각 body 슬라이드 문구는 간결하게 3줄 이내(\n 구분), 마지막 줄은 핵심 결론 한 줄로 끝낸다.
- cta 슬라이드와 dm_keyword(예: "가이드", "프롬프트", "세팅", "링크")를 반드시 포함해 댓글·저장·팔로우를 유도한다.
- 반드시 순수 JSON 객체 하나만 출력한다(마크다운 코드블록 없이).

[출력 JSON 스키마]
{
  "slug": "영문-소문자-하이픈-슬러그",
  "category": "카테고리",
  "source": "출처 · 매체명 (YYYY.MM.DD)",
  "source_url": "원본 URL",
  "dm_keyword": "댓글키워드",
  "slides": [
    {
      "type": "cover",
      "hero_badge": "짧은 강조 배지 (예: NEW / 3분 세팅 / 무료)",
      "cover_cards": [{"tag":"...", "title":"..."}, {"tag":"...", "title":"..."}, {"tag":"...", "title":"..."}],
      "title": "첫째 줄\\n둘째 줄",
      "highlight": "제목 속 강조할 핵심 단어 1개",
      "subtitle": "부제 한 줄"
    },
    {
      "type": "body",
      "num": 1,
      "pill": "짧은 알약 부제",
      "visual": "cards|terminal|workflow|compare|metric|prompt_box",
      "visual_data": { ... },
      "title": "슬라이드 제목",
      "highlight": "제목 속 강조 단어 1개",
      "body": "설명 첫 줄\\n설명 둘째 줄\\n결론 한 줄"
    }
    // num 1~6 총 6장
    ,
    {
      "type": "cta",
      "title": "저장해 두고\\n바로 써먹으세요",
      "body": "댓글에 키워드를 남기면 정리본·링크를 보내드려요.\\n매일 최신 AI 툴과 워크플로우를 받아보세요."
    }
  ],
  "caption_ko": "첫 줄 체감형 훅\\n\\n핵심 요약 3줄\\n\\n👇 댓글에 '키워드' 남기면 링크·가이드를 보내드려요!\\n📌 저장해 두고 필요할 때 바로 꺼내 쓰세요.",
  "caption_en": "2-3 sentence concise English summary for global reach.",
  "hashtags": ["#AI", "#인공지능", "#AI툴", "#AI자동화", "#클로드", "#프롬프트", "#생산성", "#aisulab"]
}
"""


def load_dotenv():
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def extract_json(text):
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(\{[\s\S]*\})\s*```", text)
    if m:
        text = m.group(1)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        text = text[start : end + 1]
    return json.loads(text)


def call_gemini(prompt):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    body = {
        "contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{prompt}"}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.7},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return extract_json(data["candidates"][0]["content"]["parts"][0]["text"])


def call_openai(prompt):
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    url = "https://api.openai.com/v1/chat/completions"
    body = {
        "model": "gpt-4o-mini",
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return extract_json(data["choices"][0]["message"]["content"])


def call_local_codex(prompt):
    import shutil
    import tempfile
    full_prompt = f"{SYSTEM_PROMPT}\n\n{prompt}\n\nJSON 객체만 출력해. 다른 설명은 쓰지 마."
    codex_bin = shutil.which("codex.cmd") or shutil.which("codex") or "codex"
    with tempfile.TemporaryDirectory() as td:
        out_path = pathlib.Path(td) / "out.txt"
        res = subprocess.run(
            [codex_bin, "exec", "-o", str(out_path), "-"],
            input=full_prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
        )
        if res.returncode != 0:
            raise RuntimeError(f"codex exec failed: {res.stderr[:400]}")
        raw = out_path.read_text(encoding="utf-8") if out_path.exists() else res.stdout
        return extract_json(raw)


def generate_content(topic_prompt):
    load_dotenv()
    errors = []
    if os.environ.get("GEMINI_API_KEY"):
        try:
            print("[llm] trying GEMINI_API_KEY")
            return call_gemini(topic_prompt)
        except Exception as e:
            print(f"[warn] GEMINI_API_KEY failed: {e}")
            errors.append(f"gemini: {e}")
    if os.environ.get("OPENAI_API_KEY"):
        try:
            print("[llm] trying OPENAI_API_KEY")
            return call_openai(topic_prompt)
        except Exception as e:
            print(f"[warn] OPENAI_API_KEY failed: {e}")
            errors.append(f"openai: {e}")
    try:
        print("[llm] trying local codex exec")
        return call_local_codex(topic_prompt)
    except Exception as e:
        errors.append(f"codex: {e}")
        raise RuntimeError("All LLM providers failed: " + " | ".join(errors))


def build_caption_txt(c):
    tags = " ".join(c.get("hashtags", []))
    parts = [
        c.get("caption_ko", "").strip(),
        "---",
        c.get("caption_en", "").strip(),
        f"Edit · @ai.sulab\n{c.get('source', '')}".strip(),
        tags,
    ]
    return "\n\n".join(p for p in parts if p) + "\n"


def create_post(topic=None):
    now = datetime.now(KST)
    date_str = now.strftime("%Y-%m-%d")
    category, angle = CATEGORY_BY_WEEKDAY[now.weekday()]

    if topic:
        selected_source_url = ""
        selected_title = topic
        user_prompt = (
            f"오늘 날짜: {date_str}\n"
            f"카테고리: {category} ({angle})\n"
            f"지정 주제: {topic}\n"
            f"위 주제로 인스타그램 캐러셀 8장 + 릴스용 content.json을 작성해 줘."
        )
    else:
        cands = fetch_trends.collect_candidates(8)
        if not cands:
            raise RuntimeError("수집된 신규 AI 트렌드 후보가 없습니다.")
        top = cands[0]
        selected_source_url = top["url"]
        selected_title = top["title"]
        cand_text = json.dumps(cands[:5], ensure_ascii=False, indent=2)
        user_prompt = (
            f"오늘 날짜: {date_str}\n"
            f"오늘의 권장 카테고리: {category} ({angle})\n"
            f"아래 최신 AI 트렌드 후보 중 인스타그램에서 저장·공유·댓글 반응이 가장 잘 나올 1건을 골라\n"
            f"8장짜리 카드뉴스·릴스용 content.json을 작성해 줘.\n\n"
            f"후보 목록:\n{cand_text}"
        )

    data = generate_content(user_prompt)
    slug = re.sub(r"[^a-z0-9-]+", "-", str(data.get("slug", "ai-post")).lower()).strip("-") or "ai-post"
    post_id = f"{date_str}-{slug[:36]}"
    post_dir = ROOT / "posts" / post_id
    post_dir.mkdir(parents=True, exist_ok=True)

    data["id"] = post_id
    data["brand"] = "AI SULAB"
    data.setdefault("category", category)
    data.setdefault("source", f"출처 · AI SULAB ({now.strftime('%Y.%m.%d')})")
    data.setdefault("dm_keyword", "가이드")

    (post_dir / "content.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (post_dir / "caption.txt").write_text(build_caption_txt(data), encoding="utf-8")

    fetch_trends.save_history(
        data.get("source_url") or selected_source_url,
        data["slides"][0]["title"].replace("\n", " ") if data.get("slides") else selected_title,
        post_id,
    )
    print(f"[ok] generated: {post_dir}")
    return post_dir


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", help="직접 주제를 지정해 생성 (생략 시 최신 트렌드 자동 수집)")
    args = ap.parse_args()
    create_post(topic=args.topic)
