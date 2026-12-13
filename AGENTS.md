# AI SULAB (`ai-sulab-insta`) AI 협업 및 역할 분담 지침

이 문서는 `AIsulab/ai-sulab-insta` 저장소에서 여러 AI(Antigravity, Claude Code, Codex, Muse, Aside)가 한 팀처럼 역할을 나눠 채널별 자동화 성장을 운영하기 위한 기준입니다.

> 브랜드·편집 기준은 `brand/restart.json`과 `prompts/editorial-restart.md`, 브라우저 게시 규칙은 `prompts/aside-operator.md`, 운영 안전 기준은 `RESTART-OPERATIONS.md`를 따릅니다.

---

## 1. AI별 역할 분담

| 담당 AI | 실행 경로 | 맡는 역할 | 주요 산출물 / 명령 |
|---|---|---|---|
| **Antigravity (지휘자)** | Orca / 로컬 워크스페이스 | 전체 작업 조율, 로컬 파이프라인 실행, 결과 취합 보고 | `python auto_pipeline.py --dry-run`, `python preflight.py posts/<폴더>` |
| **Muse (`muse.ai`)** | `Aside` 브라우저 경유 (`https://muse.ai/`) | 메타(인스타·릴스·스레드) 채널 맥락의 릴스 분석, 훅 후보 생성, 구성안 초안 | `prompts/muse-bridge.md` 참고 (`aside exec` 호출) |
| **Claude Code** | Orca / 터미널 (`claude -p`) | 공식 출처 팩트체크, `content.json`·`caption.txt` 문구 정제, 블로그/X/스레드 원고 검수 | `posts/<폴더>/content.json`, `caption.txt` |
| **Codex** | Orca / 터미널 (`codex exec`) | 파이프라인 코드 개선, `render.py`·`reel2.py`·`payload.py`·Make 웹훅 연동 | Python/HTML/JSON 코드, `.github/workflows/` |
| **Aside 브라우저** | `aside exec` | `muse.ai` 브릿지(요청 전달·응답 회수), 브라우저 전용 채널 게시 및 결과 확인 | 네이버 블로그, X, 스레드, 틱톡 |

---

## 2. 표준 협업 워크플로우 (1건 제작 → 다채널 출고)

1. **소재·훅 확보 (Muse + `fetch_trends.py`)**
   - `Aside`를 통해 `https://muse.ai/`의 최신 `@ai.sulab` 릴스 분석 결과와 훅 후보 3개를 회수하거나, `fetch_trends.py`로 최신 AI 소재를 수집합니다.
   - `posts/history.json`과 기존 `posts/` 폴더를 확인해 중복 주제를 걸러냅니다.
2. **원고 작성 및 팩트체크 (Claude Code)**
   - `prompts/editorial-restart.md` 기준으로 `content.json`(공식 출처 `sources[]`의 `url`, `checked_at` 포함)과 `caption.txt`(한글 + 영어 번역)를 작성·검수합니다.
3. **미디어·블로그 렌더링 (Antigravity / Codex)**
   - `python auto_pipeline.py --post-dir posts/<폴더> --dry-run` 또는 `render.py`, `reel2.py`, `blog.py`로 캐러셀(PNG/MP4), 9:16 릴스(`reel.mp4`), `blog.html`을 생성합니다.
4. **출고 전 검수 (`preflight.py` + 화면 확인)**
   - `python preflight.py posts/<폴더>`를 실행해 구조를 확인하고, 실제 이미지/영상 가독성·자막 잘림·음성/음악 권리를 확인합니다.
5. **채널별 게시 (Make 웹훅 + Aside)**
   - 대표 확인 후 Git 커밋·푸시 및 Make 웹훅(인스타/유튜브 쇼츠) 또는 `prompts/aside-operator.md` 기준 브라우저 게시(네이버 블로그·X·스레드·틱톡)를 진행합니다.

---

## 3. 공통 안전 규칙

- **인증·비밀정보 금지**: `.env`, API 키, 브라우저 쿠키, 로그인 정보는 절대 Git에 커밋하거나 다른 AI에게 전달하지 않습니다.
- **중복·무단 게시 금지**: `RESTART-OPERATIONS.md`의 확인 항목이 끝나기 전에는 무인 스케줄러·자동 DM을 켜지 않습니다.
- **수정 분리**: 파이프라인 코드 수정은 `Codex`(또는 담당 브랜치)에서 진행하고, `main`에 force push하지 않습니다.

---

## 4. 원클릭 다중 AI 합의 프로토콜 (1회 요청 → 상호 토론 → 최적안 도출)

대표가 회의실(Antigravity 지휘자)에 **한 번만 요청**하면, 지휘자가 아래 3라운드를 자동으로 돌려 최적의 결과값을 도출합니다.

1. **1라운드 — 독립 의견 수집 (병렬)**
   - 대표의 요청을 **Claude Code**(기획·카피·팩트/리스크), **Codex**(코드·아키텍처·자동화/실행성), 필요 시 **Muse(`muse.ai` via Aside)**(메타·채널 트렌드·훅)에 동시에 전달해 각자 독립 의견을 받습니다.
   - *(Orca 세션이 열려 있으면 `orca agent send <sessionId>` + `orca agent wait`로 같은 회의실 세션을 재사용합니다.)*
2. **2라운드 — 상호 교차 검토 및 반론**
   - 1라운드에서 나온 각 AI의 핵심 주장과 충돌 지점을 서로에게 전달해 **빈틈·반론·보완안**을 주고받게 합니다.
   - 필요 시 `C:\Users\DESKSUB\source\HQ\회의실\2026-12-13_ai-sulab-insta-채널자동화.md`에 각 AI 칸으로 기록을 남깁니다.
3. **3라운드 — 최종 합의안 도출 및 1회 보고**
   - 지휘자(Antigravity)가 **① 각 AI 핵심 의견 및 상호 검증 요약, ② 충돌/대표 확정 필요 사항, ③ 바로 실행할 수 있는 최적 결과값**을 한 번에 정리해 대표에게 보고합니다.

