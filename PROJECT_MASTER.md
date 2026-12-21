# 긴급 발행 중지 — 2026-12-22 대표 지시 (최우선)

모든 SNS 채널 자동 발행 및 Make 시나리오 10279287 호출 금지. 클라우드 예약 에이전트는 즉시 종료한다. 기존 자동 제작·게시·게시물 커밋·푸시·Make 재시도·Aside 인계 권한은 중단되었다. `config/publishing.json`의 전역 차단을 유지하고 대표의 별도 재개 승인 전에는 해제하지 않는다. 외부 Make·클라우드·Aside 예약은 저장소 변경만으로 비활성화되지 않으므로 별도 확인이 필요하다.

# AI SULAB Autonomous Media Engine 2.0 — PROJECT MASTER

> **이 문서가 단일 기준(Single Source of Truth)이다.** 모든 AI(ChatGPT·Codex·Claude·Claude Code·Gemini·AGY)와 사람은
> 작업 전에 이 문서를 읽는다. 다른 문서와 내용이 충돌하면 이 문서 → 각 전문 문서 순으로 따르고, 충돌을 TASKS.md 에 기록한다.

마지막 갱신: 2026-12-05 · 작성: Claude Code (1차 분석·Phase 1 기반 구축) · 브랜치 `claude/engine-2.0`

---

## 1. 목표

기존 @ai.sulab 인스타그램 자동화를 **콘텐츠 제작 → 멀티채널 배포 → 성과 분석 → 자율 개선 → 수익화**가 가능한
독립 AI 미디어 운영 시스템으로 고도화한다. 하나의 브랜드·중앙 시스템으로 8개 채널을 운영하고,
하나의 검증된 소재를 채널 특성에 맞게 재가공한다.

- 채널: Instagram · Facebook · YouTube · X · Threads · Naver Blog · WordPress · TikTok
- 계정: GitHub `AIsulab/ai-sulab-insta` · Instagram `@ai.sulab`

## 2. 원칙 (변경하려면 대표 승인 필요)

1. 정상 작동하는 기존 기능은 보존하고 재사용한다. 무조건 재개발하지 않는다.
2. 운영 `main` 브랜치·기존 배포 환경(Make 시나리오, 예약 작업, Aside)은 승인 없이 바꾸지 않는다. 2.0 개발은 `claude/engine-2.0` 등 별도 브랜치에서 한다.
3. 특정 AI 모델에 종속되지 않는다(`engine/providers.py` 인터페이스 경유).
4. 단순 자동 게시가 아니라 **성과 기반 자율 개선**이 목표다.
5. **실제 연동·테스트가 끝나지 않은 기능은 완료로 표시하지 않는다.** 상태 표기는 아래 3단계만 쓴다.
6. API 키·로그인 정보는 환경변수·Secrets(Make 연결, GitHub Secrets)로만 다룬다. 저장소에 쓰지 않는다.
7. 실제 게시·운영 환경 변경은 승인 없이 실행하지 않는다(2.0 엔진은 기본이 dry-run).

### 상태 표기 규칙

| 표기 | 뜻 |
|---|---|
| ✅ 검증됨 | 실제 환경에서 동작을 확인했고 근거(테스트·실행 기록·게시 주소)가 있다 |
| 🟡 구현·미검증 | 코드·설정은 있으나 실제 연동 테스트가 없다, 또는 일부만 확인 |
| ⬜ 미구현 | 설계만 있거나 없음 |

## 3. 현재 상태 요약 (2026-12-05 분석)

자세한 근거는 ARCHITECTURE.md 1장, TEST_REPORT.md.

| 영역 | 상태 | 근거·메모 |
|---|---|---|
| 카드뉴스/움직이는 캐러셀 렌더러 (`render.py`, `guide.py`) | ✅ | 이 세션에서 PNG 재렌더 성공(TEST_REPORT T-5). 뉴스 테마 비주얼·표지는 '모두의 AI' 전용 하드코딩 |
| 릴스 렌더러 (`reel2.py`) | ✅(운영 산출물 존재) | 게시된 reel.mp4 존재. 이 세션에서는 재렌더 안 함. 훅 장면이 '모두의 AI' 하드코딩 |
| 실제 화면 녹화 캐러셀 (`tools/rec/`) | 🟡 | 대표 PC(Windows·Aside) 경로 하드코딩, 클라우드 재현 불가 |
| 블로그 원고 (`blog.py`) | 🟡 | 2.0 브랜치에서 recorded 테마 오류(B-2)·`==` 잔존(B-4) 수정, 테스트 통과. main 미반영 |
| 인스타 캐러셀 게시 (Make ig_carousel) | 🟡 | 12-03 성공, **12-05 영상 캐러셀 2회 실패**(error code 0). 영상 규격은 정상(`engine media`) → 원인 미확정 |
| 인스타 릴스·페이스북 릴스·유튜브 쇼츠 (Make) | ✅ | 12-05 게시 주소 기록(published.json). 유튜브는 파일 크기 제한으로 reel_small.mp4 |
| X·스레드·틱톡·네이버 블로그 (Aside) | 🟡 | 지시문(prompts/aside-operator.md) 존재, 게시 기록 파일 없음. 12-03 X·스레드 삭제 후 재게시 대기 |
| 워드프레스 | ⬜ | sulab.shop DNS 없음(Make 실행 기록 ENOTFOUND) |
| 뉴스·트렌드 자동 탐색 | ⬜ | 클라우드 예약 작업이 AUTOMATION.md 를 읽고 수동 리서치 |
| 중복 방지·품질 평가 | 🟡→2.0 | 문서 규칙만 있었음 → **engine 규칙 기반 게이트 구현·단위 테스트 통과**, 운영 미적용 |
| 성과 수집·분석·자율 개선 | ⬜ | 시트 수기 기록 계획만 있음 |
| 모델 실험·비용 관리 | ⬜→🟡 | **providers 인터페이스·사용량 기록 구현(Mock 만)**, 실제 모델 어댑터 없음 |
| 대시보드·장애 알림 | ⬜ | `python3 -m engine status` 텍스트 표만 있음 |
| 멀티 브랜드 | 🟡 | `config/brands/<id>.json` 구조 구현, 브랜드 1개 |
| CI (GitHub Actions) | ✅ | 기존에는 워크플로 없음 → 테스트 전용 `engine-ci.yml` 추가, 첫 실행 success (TEST_REPORT T-7) |

## 4. 목표 상태 (2.0 완성 시)

```
[탐색] 공식 출처·RSS·API 수집 → [선정] 중복·가치 점수 → [팩트체크] 공식 출처 대조
→ [원고] 모델 공급자 계층(실험 가능) → [품질 게이트] 규칙+모델 평가, 미달 시 HOLD
→ [제작] 카드뉴스·캐러셀·릴스·블로그 → [채널 변환] 8채널 규격 → [게시] Make·API·Aside, 결과 기록·실패 복구
→ [성과 수집] 채널별 인사이트 → [분석·개선] 주제·제목·형식 가중치 갱신 → (다시 선정)
   + 대시보드 · 비용 예산 · 장애 알림 · 브랜드별 설정
```

## 5. AI 협업 구성과 책임

| 역할 | 담당 | 주 문서 | 산출물 |
|---|---|---|---|
| 총괄 전략·기획 | ChatGPT | PROJECT_MASTER.md, ROADMAP.md | 우선순위 결정 요청, 기획안 |
| 메인 시스템 개발 | Codex | AGENTS.md, ARCHITECTURE.md, TASKS.md | 코드·테스트·PR |
| 콘텐츠 기획·품질 개선 | Claude | CLAUDE.md, CONTENT_GUIDELINES.md, references/LEARNINGS.md | 원고, 품질 기준 개선안 |
| 코드 리뷰·기술 검수 | Claude Code | CLAUDE.md, TEST_REPORT.md | 리뷰 의견, 테스트 보고 |
| 최신 정보 리서치·출처 검증 | Gemini | GEMINI.md | 출처 검증 노트, 규격 확인 |
| 브라우저 테스트·디자인 검수 | AGY | AGENTS.md(AGY 절), CONTENT_GUIDELINES.md | 화면 검수 보고 |

공통 규칙은 **AGENTS.md** 하나에만 쓴다. CLAUDE.md·GEMINI.md 는 역할별 추가 규칙만 담고 AGENTS.md 를 덮어쓰지 않는다.

## 6. 문서 지도

| 문서 | 내용 |
|---|---|
| PROJECT_MASTER.md | 목표·원칙·현재/목표 상태·역할 (이 문서) |
| ARCHITECTURE.md | 현재 구조 분석, 2.0 구조, 데이터 형식, 확장 지점 |
| ROADMAP.md | Phase 0~5, 단계별 완료 조건 |
| TASKS.md | 작업·버그 목록(ID·담당·상태) |
| AGENTS.md | 모든 AI 공통 작업 규칙 |
| CLAUDE.md / GEMINI.md | Claude·Gemini 역할 규칙 |
| CONTENT_GUIDELINES.md | 콘텐츠 가치·품질 6축 평가 기준 |
| AUTOMATION.md | 매일 운영 설명서(1.x 운영 기준, 2.0 엔진 연결 절 추가) |
| references/LEARNINGS.md | 레퍼런스 학습·게시 전 점검표(기존, 계속 기준) |
| TEST_REPORT.md | 테스트 범위·결과·미검증 항목 |

## 7. 결정 기록

| 날짜 | 결정 | 근거 |
|---|---|---|
| 2026-12-04 | 1.x 완전 자동 게시(승인 없이) | AUTOMATION.md 5장 (대표 결정) |
| 2026-12-05 | 2.0 은 `claude/engine-2.0` 브랜치에서 개발, main·Make·예약 작업 변경 없음 | 프로젝트 원칙 2 |
| 2026-12-05 | 엔진은 표준 라이브러리만 사용, 기존 렌더러는 그대로 호출 | 재사용 우선·CI 경량화 |
| 2026-12-05 | 품질 게이트 HOLD 는 게시 차단, 자동 판정 불가 항목은 manual 로 남김 | 원칙 5 |
| 2026-12-05 | published.json 형식 유지, 2.0 상태는 publish_state.json 별도 | Aside 가 published.json 존재를 게시 신호로 사용 |

## 8. 대표 결정이 필요한 항목

TASKS.md "결정 필요" 절 참고. 요약: ① 2.0 게이트를 운영 예약 작업에 언제 적용할지 ② 인스타 영상 캐러셀 실패 대응(이미지 캐러셀 대체 허용 여부) ③ 미디어 저장소 분리(저장소 용량) ④ 모델 API 키 등록·월 예산 ⑤ 워드프레스 도메인 ⑥ DM 자동 발송 도구.
