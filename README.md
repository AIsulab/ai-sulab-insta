# AI SULAB (@ai.sulab) — 완전 자동화 AI 콘텐츠 성장 파이프라인 v2

매일 최신 AI 뉴스·실전 툴 가이드·클로드/바이브코딩·자동화 워크플로우를 **자동 수집 → 원고 생성 → 움직이는 캐러셀(8장) & 9:16 릴스 렌더링 → GitHub 푸시 → Make/SNS 자동 게시**까지 무인으로 실행하는 저장소입니다.

## 브랜드 방향 (v2 리셋)
- **계정**: `@ai.sulab` (AI SULAB)
- **포지셔닝**: 지금 당장 써먹는 최신 AI 툴 · 프롬프트 · 클로드/바이브코딩 · 자동화 워크플로우
- **벤치마크 레퍼런스**:
  - `@prompt_what` · `@ai.trend.kr` — 체감형 훅, 카테고리 칩, 시연 화면 중심 카드뉴스, 저장·댓글 키워드 유도
  - `@readasesang.ai` · `@clauder.kr` · `@reborn.ax` · `@thesanskaarsingh` — 클로드 코드·MCP·바이브코딩·자동화 실전 레시피
- **콘텐츠 4대 카테고리 (자동 로테이션)**:
  1. `AI NEWS` — 오늘 발표된 AI 신기능·모델 업데이트 핵심 정리
  2. `AI GUIDE` — 바로 따라 쓰는 AI 툴·프롬프트 실전 가이드
  3. `CLAUDE TIP` — 클로드 코드·MCP·에이전트·바이브코딩 세팅
  4. `AI WORKFLOW` — 노코드·스크립트 기반 업무/콘텐츠 자동화 레시피

## 파이프라인 구조
- `fetch_trends.py` — 글로벌/국내 공식 AI RSS·Hacker News·GitHub Trending에서 최신 소재 자동 수집 & 중복 필터링
- `generate_post.py` — 수집된 최고 소재 1건을 골라 레퍼런스 문법의 `content.json` + `caption.txt` 생성 (Gemini API / OpenAI API / 로컬 CLI 자동 지원)
- `render.py` — **범용 데이터 기반 렌더러** (`content.json` → 1080×1350 PNG 8장 + 움직이는 MP4 8장)
  - 6종 범용 비주얼 컴포넌트 지원: `cards`, `terminal`, `workflow`, `compare`, `metric`, `prompt_box`
- `reel2.py` — **범용 9:16 릴스 렌더러 v2** (`content.json` → 1080×1920 `reel.mp4` + `reel_cover.jpg`, 전환 효과·자동 BGM/SFX·인스타 안전영역 준수)
- `blog.py` — `content.json` → `blog.html` 생성
- `payload.py` — Make 시나리오용 JSON 페이로드 생성 (캐러셀/릴스)
- `auto_pipeline.py` — 수집 → 원고 → 렌더 → 블로그 → Git 커밋/푸시 → Make 웹훅 전송까지 **원클릭 무인 실행**
- `.github/workflows/daily-auto.yml` — 매일 자동 실행되는 GitHub Actions 워크플로우

## 빠른 실행
```bash
npm install
pip install playwright numpy
playwright install chromium

# 전체 무인 파이프라인 1회 실행 (생성 + 렌더 + 푸시 + Make 트리거)
python auto_pipeline.py

# 로컬 테스트만 (푸시·업로드 제외)
python auto_pipeline.py --dry-run
```
