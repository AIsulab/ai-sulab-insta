# 긴급 발행 중지 — 2026-12-22

- 작업: OPS-STOP-20261222 대표 승인에 따른 전 채널 자동 발행 중지 — ✅ 저장소 차단 검증됨 / 🟡 외부 Make·클라우드 예약 중지 미확인.
- 바꾼 것: `config/publishing.json`, 브랜드 채널 설정, `engine/publishing.py`, 게시안·발행 판정·실행 기록 게이트, `payload.py`, 공통·Claude·운영·브라우저 지침, 회귀 테스트.
- 확인한 것: Python UTF-8 모드에서 기존 legacy/render 회귀 통과 후 수정; 전체 pytest 통과; posts/drafts 30개 스키마 검증 통과; `engine can-publish`와 `payload.py --images` 모두 종료 코드 3으로 거부하고 Make 입력 JSON 미생성; 전역 설정 누락·손상·허용형 채널 설정 우회·실행 중 정책 재읽기·pending 기록 차단 검증.
- 확인 못 한 것: 환경변수(Process/User/Machine) 및 관련 설정 파일 255개에서 Make 제어 키를 찾지 못해 외부 시나리오 10279287의 비활성화 API는 호출하지 못함; 클라우드·Aside 예약 자체는 저장소 변경만으로 중지되지 않음. 토큰 값 출력·저장 없음.
- 다음 담당: 운영 담당 — Make 시나리오 및 클라우드·Aside 예약 자체 중지 상태 확인. 대표의 별도 재개 승인 전 전역 차단 해제·게시·Make 호출 금지. 이번 긴급 중지 변경의 origin/main 푸시는 대표 승인 범위.

# TASKS — 작업·버그·결정 목록

상태: ✅ 검증됨 · 🟡 진행/미검증 · ⬜ 대기 · ⛔ 막힘(결정·권한 필요)
담당: GPT(ChatGPT) · CDX(Codex) · CL(Claude) · CC(Claude Code) · GEM(Gemini) · AGY · 대표

마지막 갱신: 2026-12-05 (Claude Code)

## 결정 필요 (대표)

| ID | 질문 | 선택지·권장 | 막는 작업 |
|---|---|---|---|
| D-1 | 2.0 품질 게이트(`engine check`, HOLD 시 게시 중단)를 운영 예약 작업에 언제 적용할까? | 권장: 1주일 '기록만'(판정 보고, 차단 안 함) → 이후 차단 | P1-8 |
| D-2 | 인스타 영상 캐러셀이 실패하면 이미지(PNG) 캐러셀로 자동 대체해도 될까? | 권장: 허용 + 보고 | P1-5 |
| D-3 | 영상 바이너리를 계속 git 에 커밋할까? (월 1~1.6GB 증가 예상) | ① 별도 미디어 저장소 ② 릴리스 자산 ③ 클라우드 스토리지(Cloudflare R2 등) | P1-6 |
| D-4 | 모델 API(Anthropic/OpenAI/Google) 키 등록과 월 예산 | GitHub Secrets 등록 + `config/pricing.json` monthly_budget_usd | P2-3 |
| D-5 | 워드프레스: sulab.shop 연결 또는 채널 제외 | | P3-4 |
| D-6 | DM 자동 발송 도구 선택(LEARNINGS 6장 1순위) | | — |
| D-7 | 2.0 브랜치를 main 에 병합하는 시점 | 권장: CI 녹색 + D-1 결정 후 PR | — |

## 버그·결함 (분석 중 발견)

| ID | 내용 | 근거 | 담당 | 상태 |
|---|---|---|---|---|
| B-1 | 인스타 영상 캐러셀 업로드 실패(`Media upload has failed with error code 0`, 12-05 2회; 12-03 `2207032` 1회) | Make 실행 기록 | GEM(R-2)→CDX | 🟡 조사: 12-05 영상 7개 모두 규격 통과(engine media) → 규격 원인 아님. 2207032 는 Meta 문서상 '컨테이너 다시 생성' 권장 오류, code 0 은 해결책 없는 커뮤니티 사례뿐. 대응은 D-2 결정 대기 |
| B-2 | `blog.py` 가 recorded 테마에서 KeyError('title') — 12-05 게시물 blog.html 없음 → 네이버 블로그 게시 불가 | tests/test_legacy_scripts.py | CC | ✅ 수정(슬라이드 role/title/body 지원) + 12-05 blog.html 생성(브랜치) |
| B-3 | 유튜브: Make HTTP 파일 크기 초과로 reel.mp4 실패 → 수동 reel_small.mp4 | Make 실행 기록 | CDX | ⬜ (build 단계에서 작은 파일 자동 생성 필요) |
| B-4 | `blog.py` 제목·소제목에 `==강조==` 표시가 그대로 남음 | test_blog_for_guide_theme | CC | ✅ 수정 |
| B-5 | AUTOMATION.md 3장이 가이드 예시를 `posts/2026-12-05-claude-project` 로 안내하지만 실제 위치는 `drafts/` | 파일 구조 | CC | ✅ 수정 |
| B-6 | `posts/2026-12-04-claude-watch-pm` 에 published.json 없음 — 게시 여부 불명 | 저장소 | 대표/CL | ⬜ 확인 필요 |
| B-7 | `render.py` 뉴스 비주얼 6종·표지 기본 배경, `reel2.py` 뉴스 훅이 '모두의 AI' 내용으로 하드코딩 → 새 뉴스는 guide 테마로 우회 중 | 코드 | CDX | ⬜ (P2-6) |
| B-9 | 12-04 게시물 영상이 yuvj420p(풀 레인지) — 업로드 호환성 경고 | engine media | CDX | ⬜ (render.py 인코딩 옵션 확인) |
| B-8 | `tools/rec/` 가 대표 PC 경로(`/c/Users/DESKSUB/...`)·Aside REPL 에 묶여 클라우드 재현 불가 | 코드 | CDX | ⬜ |

## 보안

| ID | 내용 | 상태 |
|---|---|---|
| S-1 | 공개 저장소 문서에 네이버 블로그 계정 ID·Make 조직/팀 ID 노출(직접 위험 낮음) — 비공개 운영 메모로 이동 검토 | ⬜ 대표 판단 |
| S-2 | 초안(drafts/)이 게시 전 공개됨(jsDelivr 배포 구조) | ⬜ D-3 과 함께 |
| S-3 | 인스타·페이스북 Make 연결 2027-02-01 만료 → 30일 전 알림 | ⬜ P3-5 |

## Phase 1 — 엔진 기반

| ID | 작업 | 담당 | 상태 | 근거 |
|---|---|---|---|---|
| P1-1 | 문서 10종 + 공통 규칙 단일화 | CC | ✅ | 이 브랜치 |
| P1-2 | engine: content 스키마·dedup·quality·channels·ledger·providers·CLI | CC | ✅ 단위 테스트 | TEST_REPORT T-1~T-4 |
| P1-3 | 기존 스크립트 회귀·렌더 스모크 테스트 | CC | ✅ | T-5, T-6 |
| P1-4 | GitHub Actions `engine-ci` 첫 실행 확인 | CC | ✅ | TEST_REPORT T-7 |
| P1-5 | ig_carousel 실패 대응(원인 조사 → 영상 규격 조정 또는 PNG 대체) | CC→CDX | 🟡 | 규격 점검 `engine media` 추가, 원인 규격 아님 확인. 남은 것: 새 컨테이너 재시도·PNG 대체(D-2) |
| P1-6 | 미디어 저장 구조 결정·이전 계획 | 대표→CDX | ⛔ D-3 | |
| P1-7 | B-2·B-4 수정(blog.py) + recorded 테마 슬라이드 글 content.json 저장 | CC | ✅ | test_legacy_scripts |
| P1-8 | 운영 예약 작업에 AUTOMATION.md 9장 적용 | 대표 승인 | ⛔ D-1 | |
| P1-9 | 기존 게시물에 `topic` 키 보강 | CC | ✅ | 4건 |
| P1-11 | 게시 전 영상 규격 점검(`engine media`) | CC | ✅ 단위 테스트 | TEST_REPORT T-8 |
| P1-10 | 해시태그 상한 근거 확인 후 브랜드 설정 반영 | GEM(R-1) | ⬜ | |

## Phase 2 이후 (요약, ROADMAP.md 참고)

| ID | 작업 | 담당 | 상태 |
|---|---|---|---|
| P2-1 | 공식 출처 수집기(engine/research) | CDX | ⬜ |
| P2-2 | 후보 점수·자동 선정 | CDX+CL | ⬜ |
| P2-3 | 모델 어댑터 3종 + 실제 호출 테스트 + 단가 확인 | CDX+GEM | ⛔ D-4 |
| P2-4 | 모델 기반 품질 평가(LLM-as-judge) 합산 | CDX+CL | ⬜ |
| P2-5 | 팩트체크 근거 표 자동 생성 | GEM+CDX | ⬜ |
| P2-6 | 뉴스 테마 렌더러 범용화(B-7) | CDX | ⬜ |
| P3-1 | Publisher 인터페이스(Make 실행·결과 조회) | CDX | ⬜ |
| P3-2 | pending 자동 확인·실패 복구 | CDX | ⬜ |
| P3-3 | 대시보드(정적 HTML) | CDX+AGY | ⬜ |
| P3-4 | 워드프레스 게시 | CDX | ⛔ D-5 |
| P3-5 | 장애·예산·토큰 만료 알림 | CDX | ⬜ |
| P4-1 | 인사이트 수집·주간 분석·가중치 갱신 | CDX+CL | ⬜ |
| P4-2 | 모델별 원고 실험 러너 | CDX | ⬜ |
| P5-1 | 수익화 모델·두 번째 브랜드 | GPT+대표 | ⬜ |

## 2026-12-14 콘텐츠 제작 — Codex

| ID | 작업 | 담당 | 상태 | 근거 |
|---|---|---|---|---|
| C-1214-CDX | 레퍼런스 구조를 재창작한 초안 검수 질문 3개 게시물 | CDX → CL/AGY | ✅ 로컬 제작·검증 / 🟡 최종 편집 승인·미게시 | `drafts/2026-12-14-ai-feedback-redpen/preview.html`, `review.md` |

- 작업: C-1214-CDX 레퍼런스 기반 독립 디자인 게시물 제작
- 바꾼 것: 신규 초안 폴더, 레퍼런스 재확인 노트, TASKS.md의 이 항목. 기존 렌더러·다른 AI 작업 파일은 수정하지 않음.
- 확인한 것: 상세 명령·결과는 초안 폴더의 review.md 기록.
- 확인 못 한 것: 실제 게시와 성과, 최종 콘텐츠 승인. 승인 대상 작업은 수행하지 않음.
- 다음 담당: Claude — 최종 문구·사실 검토 / AGY — 미리보기의 실제 재생·가독성 교차 확인.
