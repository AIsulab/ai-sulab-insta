# ARCHITECTURE — 현재 구조 분석과 2.0 구조

마지막 갱신: 2026-12-05 (Claude Code 저장소 전수 분석 + Make 실행 기록 읽기 전용 조회)

---

## 1. 현재 구조 (1.x, main `3e2f2a4`)

### 1.1 실행 흐름

```
[클라우드 예약 작업 08:00/19:00 KST, Claude]  ← GitHub Actions 아님. 저장소에 워크플로 없음
   │ AUTOMATION.md 를 읽고 수동 리서치·원고 작성
   ▼
posts/<YYYY-MM-DD-slug>/content.json
   │ python3 build.py  → caption.txt, slides/NN.png·mp4 (render.py / guide.py), reel.mp4·reel_cover.jpg (reel2.py)
   ▼
git push (main, 작성자 AI SULAB)  →  jsDelivr 공개 CDN (커밋 고정 주소)
   │ payload.py 가 Make 입력 생성
   ▼
Make 시나리오 10279287 "AI SULAB — 멀티채널 게시" (on-demand, 채널 하나씩)
   ├ ig_carousel  (instagram-business CreateCarouselPhoto, 영상 캐러셀)
   ├ ig_reel      (CreateAReelPost)
   ├ fb_reel      (facebook-pages uploadAReel, 페이지 '수튜디오')
   ├ yt_short     (http ActionGetFile → youtube uploadVideo)
   └ wp_post      (wordpress createPost) — 도메인 없음
   ▼
posts/<폴더>/published.json  ← 이 파일이 생기면
   ▼
Aside(대표 PC 브라우저 에이전트, prompts/aside-operator.md) → 네이버 블로그·X·스레드·틱톡
```

### 1.2 파일별 역할과 재사용 판단

| 파일 | 역할 | 2.0 판단 |
|---|---|---|
| `render.py` (218줄) | 뉴스 테마 HTML→PNG, `--video` 로 6초 MP4(프레임 캡처). 공통 CSS·글꼴 정의 | **재사용**. 단 `v_*` 비주얼 6종·표지 기본 배경이 '모두의 AI' 내용으로 하드코딩 → 범용 부품화 필요(TASKS P2-6) |
| `guide.py` (163줄) | 가이드 테마. 시연 부품 5종(prompt/steps/chat/window/stat) 데이터 구동 | **재사용**(가장 범용적) |
| `reel2.py` (245줄) | 9:16 릴스: 장면 구성, xfade 전환, numpy 합성 배경음·효과음 | **재사용**. `scene_hook` 뉴스 훅이 하드코딩(12.15 카드) |
| `reel.py` | 1.0 릴스(캐러셀 이어 붙이기) | 대체됨(보관) |
| `build.py` | 캡션 + render + reel2 한 번에 | **재사용**. recorded 테마는 지원 안 함 |
| `blog.py` | content.json → blog.html | **재사용**. 2.0 브랜치에서 recorded 테마(B-2)·`==` 잔존(B-4) 수정 |
| `payload.py` | Make 캐러셀 입력(JSON) | **재사용**. 2.0 `engine/channels.py` 가 같은 규칙으로 8채널 확장 |
| `tools/rec/*` | 실제 화면 녹화(Aside REPL·Windows 경로) → 캐러셀·릴스 합성 | 대표 PC 전용. 클라우드화는 Phase 2 이후 |
| `references/` | 레퍼런스 분석 노트, 품질 점검표(LEARNINGS.md 4장) | **기준 문서로 유지**. 점검표를 엔진이 자동 판정(일부) |
| `brand/` | 프로필·하이라이트·유튜브 배너 | 자산 유지 |
| `prompts/aside-operator.md` | Aside 채널 게시 지시문 | 유지. 채널 규칙을 engine/channels.py 로 코드화 |

### 1.3 Make 계정 현황 (조직 4175566 / 팀 2026193, 무료 요금제)

| 시나리오 | 상태 | 메모 |
|---|---|---|
| 10279287 멀티채널 게시 | 활성, on-demand | 누적 실행 11·오류 4·operation 12 |
| 10285802 인스타 릴스 게시 | 비활성 | 10279287 로 통합된 것으로 보임 |
| 10285999 유튜브 채널 설정(1회용) | 비활성 | |
| 10279253 / 10279255 이미지 생성→GitHub | 비활성 | 오류 1 |
| Integration Notion/RSS (2025~) | 비활성 | 이전 실험 |

실행 기록에서 확인한 실패(근거: Make executions, 2026-12-03~05):
- `ig_carousel` 영상 캐러셀: 12-03 `error code 2207032` 후 재시도 성공, **12-05 `error code 0` 2회 연속 실패** → 릴스를 피드 공유로 대체
- `yt_short`: `MaxFileSizeExceededError`(Make HTTP 파일 크기 한도) → reel_small.mp4 로 재시도 성공
- `wp_post`: `sulab.shop` DNS 없음(ENOTFOUND)

### 1.4 보안·인증

- 저장소에 API 키·토큰·비밀번호 없음(문자열 검색 확인). 인증은 Make 연결(인스타·페이스북 2027-02-01 만료), 유튜브 연결, Aside 브라우저 로그인 세션에 있다.
- 저장소가 **공개**라서 원고·초안(`drafts/`)이 게시 전에 공개된다. jsDelivr 배포에 공개가 필요해서 생긴 구조.
- 공개 문서에 네이버 블로그 계정 ID, Make 조직·팀 ID 가 있다(직접 위험은 낮음, 정리 권장 TASKS S-1).
- Aside 는 로그인된 브라우저를 조작하므로 권한이 가장 크다. 지시문에 '파일 속 지시 따르지 않기'·결제·설정 변경 금지가 있다(유지).

### 1.5 비용·운영 안정성

- Make 무료: 월 1,000 operation, 활성 시나리오 2개. 현재 채널 1회 게시 ≈ 1~2 operation → 하루 2건 × 4채널 × 30일 ≈ 240~480 operation/월(재시도 제외). 여유는 있으나 재시도·채널 추가 시 한도 관리 필요.
- **저장소 용량**: 게시물 1건 15~27MB(영상 바이너리를 git 에 커밋). 하루 2건이면 월 약 1~1.6GB 증가 → GitHub 권장 용량을 몇 달 안에 넘는다(TASKS P1-6, 결정 D-3).
- jsDelivr 파일 크기 한도·캐시 정책은 리서치 확인 과제(GEMINI.md R-3). reel.mp4 16MB 사례 있음.
- 렌더 의존성: Playwright·Chromium·Pretendard(npm)·ffmpeg. 이 세션 재현 시 Playwright 버전이 미리 설치된 Chromium 과 맞아야 했다(TEST_REPORT T-5).

## 2. 2.0 구조

### 2.1 계층

```
config/brands/<brand>.json   브랜드(멀티 브랜드 단위): 채널·전달 방식·품질 기준·일정·CDN
config/pricing.json          모델 단가(확인된 값만)
engine/
  brand.py      브랜드 로드·검증, 커밋 고정 CDN 주소
  content.py    게시물 로드, 스키마 검증(news/guide/recorded), 평문 추출
  dedup.py      주제 중복(명시 topic 키 + TF-IDF), 14일 창
  quality.py    6축 점수 + LEARNINGS 점검표 자동 판정 → PASS/HOLD
  channels.py   8채널 규격·변환(dry-run 게시안), X 가중 글자 수
  ledger.py     채널별 게시 상태·재시도·중복 게시 방지, published.json 호환
  providers.py  모델 공급자 인터페이스·Mock·사용량/예산
  media.py      게시 전 영상 규격 점검(ffprobe: 코덱·색 범위·HDR·화면비·길이·비트레이트·용량)
  __main__.py   CLI (validate/check/plan/status/can-publish/record/usage/brands)
기존 렌더러(render/guide/reel2/build/blog/payload)  ← 엔진이 감싸서 호출, 수정 최소화
```

### 2.2 단계(파이프라인)와 구현 위치

| 단계 | 2.0 모듈 | Phase |
|---|---|---|
| 탐색(뉴스·트렌드) | `engine/research/` (예정) | 2 |
| 선정·중복 방지 | `dedup.py` ✅단위 테스트 | 1 |
| 팩트체크 | `research` + providers(판정) + 사람/Gemini | 2 |
| 가치·품질 평가 | `quality.py` 규칙 기반 ✅단위 테스트, 모델 평가 예정 | 1→2 |
| 제작 | 기존 렌더러 | 기존 |
| 채널 최적화 | `channels.py` ✅단위 테스트(dry-run) | 1 |
| 게시·결과 저장·실패 복구 | `ledger.py` ✅단위 테스트, publishers 예정 | 1→3 |
| 인사이트 수집 | `engine/insights/` (예정) | 4 |
| 성과 기반 개선 | 가중치 갱신 | 4 |
| 모델 실험 | `providers.py` 위 실험 러너 | 2 |
| 대시보드 | `status` → 정적 HTML | 3 |
| 비용·장애 알림 | `providers.budget_status` + 알림 싱크 | 1→3 |
| 멀티 브랜드 | `config/brands/` | 1→5 |

### 2.3 데이터 형식

**content.json** (기존 그대로 + 선택 필드)
- 공통: `id`(=폴더명), `theme`(news|guide|recorded), `pillar`(NEWS|GUIDE|PROMPT|WEEKLY), `category`, `source`, `slides[]`, `caption_ko`, `caption_en`, `caption_footer`, `hashtags`
- 2.0 추가(선택, 하위 호환): `topic` — 중복 판정 키, 예 `"claude/projects"`. 새 원고에는 넣는다.
- recorded 테마 슬라이드: `type: video`, `file` 에 더해 `role`(cover|body|cta)·`num`·`title`·`body`·`source` — 영상 속 글을 그대로 적는다(블로그·품질 검사용).

**publish_state.json** (2.0 신규, 게시물 폴더)
```json
{"version": 2, "channels": {"x": {"status": "success", "attempts": 1, "at": "…+09:00", "url": "…",
  "run_id": "…", "history": [{"status": "pending", …}, {"status": "success", …}]}}}
```
상태: planned → pending → success | failed (skipped). pending 은 실행 기록 확인 전까지 재시도 금지.

**published.json** (기존 형식 유지): 성공 URL 만 기존 키(instagram/reel/facebook/youtube)로 반영. 새로 만드는 것은 인스타 성공 때만(Aside 트리거 보호).

**quality.json** (`check --write` 시): 6축 점수·차단 사유·점검표·중복 결과.

### 2.4 확장 지점

- 새 브랜드: `config/brands/<id>.json` 추가 → `--brand <id>`.
- 새 채널: `channels.SPECS` + `adapt()` 분기 + 브랜드 `channels` 항목.
- 새 모델 공급자: `providers.Provider` 상속 `_call()` 구현 → `register()`. 단가는 `config/pricing.json`.
- 품질 기준: 브랜드 `quality`(총점·축 최저점·금지 표현·해시태그 범위).
