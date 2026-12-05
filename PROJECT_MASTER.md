# AI SULAB Autonomous Media Engine 2.0

공통 프로젝트 기준 · 2026-12-05 KST · 저장소 AIsulab/ai-sulab-insta.
분석 기준 main 커밋: `3e2f2a414639e49d296b8f6439b7ed6b6f437bdf`.
개발 브랜치: `codex/ai-sulab-2-foundation`. 운영 main·배포·SNS 계정은 변경하지 않는다.

## 목표와 현재 범위
기존 AI SULAB 브랜드를 유지하며 리서치 → 검증 → 제작 → 채널별 배포 → 성과 수집 → 전략 개선을 독립 운영 시스템으로 연결한다. 8개 채널은 Instagram, Facebook, YouTube, X, Threads, Naver Blog, WordPress, TikTok이다. 새 프로젝트나 계정을 만들지 않는다.

현재는 Phase 1 기반 구축이다. 문서와 로컬 점검·작업 소유권 도구만 구현했다. 독립 무인 운영, 채널 연결, 대시보드, 수익화는 완료하지 않았다. UI 예시 수치와 Connected 표시는 실제 데이터로 사용하지 않는다.

## 현재 기능과 근거
| 영역 | 확인한 구현/자산 | 판정 |
|---|---|---|
| 원고 | posts 3개 + drafts 1개 content.json | 구조 검사 가능, 사실 검증은 별도 |
| 제작 | render.py + guide.py, build.py, reel.py/reel2.py | 뉴스·가이드 렌더러 재사용 |
| 실제 녹화 제작 | tools/rec/*, recorded 원고 1개 | 특정 주제/PC 경로에 종속된 제작 스크립트 |
| 배포 입력 | payload.py, blog.py, jsDelivr 커밋 고정 URL | 입력 생성 구현, 게시 API 클라이언트 없음 |
| 기존 게시 기록 | published.json 2개 | 기록일 뿐 실시간 성공·연결 증명 아님 |
| 자동 운영 | AUTOMATION.md, prompts/aside-operator.md | 수동/에이전트 실행 지침, Actions 워크플로 없음 |
| Make | 운영 문서의 시나리오·계정 설명 | 실제 설정/실행 이력/인증 미검증 |
| 성과 | 문서의 스프레드시트 기록 지시 | 수집기·DB·분석 엔진 없음 |
| 2.0 기반 | sulab/, tests/, config/engine.example.json | 외부 호출 없는 로컬 도구 |

상세 분석은 [ARCHITECTURE.md](ARCHITECTURE.md), 테스트 증거는 [TEST_REPORT.md](TEST_REPORT.md).

## 단일 기준과 권한
사용자의 최신 지시가 최우선이다. 협업 절차는 AGENTS.md, 목표·범위는 이 문서, 상태·작업 소유권은 TASKS.md, 완료 기준은 ROADMAP.md를 따른다. Claude/Gemini 문서는 이 기준을 참조하며 복제 규칙을 만들지 않는다. 콘텐츠 기준은 CONTENT_GUIDELINES.md와 references/LEARNINGS.md를 함께 읽는다. 충돌은 TASKS.md에 기록하고 Codex가 정리한다.

실제 게시·운영 환경 변경은 사용자의 명시 승인이 필요하다. 과거 AUTOMATION.md의 무승인 게시 지시는 이번 2.0 작업의 승인으로 간주하지 않는다. API 키는 런타임 환경변수/Secrets만 사용하고 원고·로그·Git에 넣지 않는다.

## 비용과 확장 원칙
기존 GitHub·Vercel·Make 활용을 우선 검토하되 Vercel 프로젝트/Make 현재 요금·잔여량은 확인되지 않았다. 이번 도구는 AI API 호출이 없으며 새 유료 리소스를 만들지 않는다. 예제 설정의 예산 null은 미설정이며 무제한 승인이 아니다. 이 파일은 아직 런타임 설정으로 로딩하지 않는다. 유료 공급자 활성화 전 월 예산·호출별 사용량 원장·예약 비용·차단·알림을 구현하고 테스트한다. 모델 어댑터는 중립 인터페이스로 추후 추가한다.

## Phase 1 완료 범위
분석·10개 공통 문서·별도 개발 브랜치·원고/자산 점검·로컬 협업 lease·기존 렌더러 회귀 점검. 외부 AI 제품 연결이나 공유 DB 운영 배포는 포함하지 않는다. 전 채널 무인 운영 완료와 구분한다.
