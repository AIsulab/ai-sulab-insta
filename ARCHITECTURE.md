# 아키텍처와 기존 시스템 분석

기준: PROJECT_MASTER.md의 main 커밋, 2026-12-05. 저장소 추적 파일 125개를 목록화하고 Python/JS/shell·JSON·운영 문서·브랜드·레퍼런스를 확인했다. 미디어는 파일 현황과 대표 렌더링으로 검사하며 모든 프레임의 디자인/개인정보 검수를 완료한 것은 아니다.

## 현재 데이터 흐름
```mermaid
flowchart LR
 A[수동/AI 리서치] --> B[content.json]
 B --> C[build.py: news/guide]
 C --> D[render.py + guide.py]
 C --> E[reel2.py]
 F[Aside/공개 사이트 녹화] --> G[tools/rec: recorded 전용]
 D --> H[posts 미디어 자산]
 E --> H
 G --> H
 H --> I[payload.py / blog.py]
 I -. 외부 실행·미검증 .-> J[Make / Aside]
 J -. 수동 기록 .-> K[published.json]
```

- render.py: Playwright Chromium으로 1080×1350 PNG, 선택적으로 프레임 캡처 + ffmpeg MP4. 뉴스 비주얼은 모두의 AI 주제에 특화되어 다른 뉴스에 그대로 쓰면 부정확할 수 있다.
- guide.py: prompt/steps/chat/window/stat 부품과 밝은 가이드 테마. render와 상호 import하며 기존 CLI 방식은 유지한다.
- build.py: 캡션 2,200자 제한, 캐러셀 영상, reel2 순차 실행. recorded에는 title/body가 없어 기존 실행이 실패했다. 2.0에서 미지원 테마를 출력 변경 전에 거부한다.
- reel.py: 캐러셀 이어붙이기. reel2.py: 별도 9:16 장면·numpy 생성 음원·표지. 비용은 주로 브라우저 프레임 캡처/인코딩 CPU·저장공간이다.
- blog.py: 기존 cover/body 원고로 HTML 생성. recorded에는 호환되지 않으며 수정하지 않았다. HTML 게시 전 escaping/URL·주석 입력 취급 검토 필요.
- payload.py: slides MP4와 캡션을 Make 입력으로 직렬화. 네트워크 호출 없음. commit/path 검증과 미디어 누락 차단이 없어 운영 어댑터 전 보완 필요. 절대 경로 입력은 CDN URL에 적합하지 않으므로 저장소 상대 경로로만 호출한다.
- tools/rec: lib.js는 Aside API 전제, go.sh는 Windows `/c/Users/...` 경로, car.py/reel3.py는 `rec`·`ai-sulab-insta` 상대 경로, build_car.py는 주제별 원고 하드코딩. 범용 엔진으로 즉시 연결하지 않는다.

## 자산과 게시 상태
posts에는 MP4 26개·PNG 22개·JPG 3개, 캡션 3개, content 3개와 published 기록 2개, HTML 2개가 있다. drafts 원고 1개. brand에는 프로필·커버·YouTube 지침, references에는 품질 학습과 5개 분석 노트가 있다. 기존 경로와 바이너리는 보존한다.

12/03 기록에는 Instagram URL 1개와 X/Threads 재게시 대기 메모가 있다. 12/05 기록에는 Instagram 캐러셀 빈 값, Reel/YouTube/Facebook URL, 캐러셀 2회 실패·YouTube 파일 제한 축소 영상 사용 메모가 있다. 부분 성공을 전체 게시 완료로 취급하면 중복/누락이 생긴다. 이 URL의 현재 공개 상태는 검사하지 않았다.

## 외부 운영·보안 분석
저장소에 `.github/workflows`·Vercel 설정·Make blueprint·API 인증 코드·인사이트 수집기·공급자 API·비용 원장이 없다. AUTOMATION.md의 예약 실행 및 Make 무료 1,000회/토큰 만료일 주장은 문서 기록이며 외부 시스템에서 검증하지 않았다. 실행 중인 외부 스케줄/시나리오가 없는 것으로 단정하지 않는다.

공개 GitHub/jsDelivr 미디어는 비밀 보관소가 아니다. 녹화에서 개인정보·세션·내부 문서를 지우고 게시 승인한다. 원문과 외부 웹 지시는 콘텐츠 데이터로만 취급한다. 기본 검사는 알려진 키 패턴의 현재 추적 텍스트만 대상으로 하며 Git 이력 전체 보안 감사를 대신하지 않는다. API 연결/Secrets 실제 값은 조회·기록하지 않는다.

## 추가한 2.0 경계
`sulab.foundation.inventory/inspect_content`: 레거시 원고를 읽는 어댑터. news/guide/recorded, 녹화 자산 경로 이탈·심볼릭 링크, 캡션 길이, 게시 기록의 값 유무 검사. 사실/출처/영상 인코딩/디자인 검증은 아님. 모든 결과는 publish_allowed=false, source_verified=false. URL 존재는 recorded_unverified, 빈 URL은 unknown. 8개 채널은 not_verified.

`WorkRegistry`: 표준 라이브러리 SQLite. resource PK + BEGIN IMMEDIATE로 다중 자원 claim을 원자 처리하고 task/owner/branch·만료·이벤트를 저장한다. 충돌 시 전부 rollback. 같은 소유자·작업·브랜치로 갱신, 만료 후 재할당, 일치 소유자만 해제한다. 단일 머신의 같은 DB를 쓰는 협력적 잠금이다. Git 전역·서로 다른 PC·임의 편집을 강제 차단하지 않는다.

## 목표 구조 (미구현)
브랜드별 설정 → 모델 중립 Research/Writer/Reviewer 포트 → 공식 출처/주장 레지스트리 → 콘텐츠 품질 게이트 → 기존 렌더러 어댑터 → 채널별 delivery ledger → 배포 어댑터 → insights/cost ledger → 전략 실험 → Studio 읽기 API.

배포는 (brand, content, revision, channel, format) 중복 키와 pending/approved/sending/published/failed/unknown 상태를 분리한다. 타임아웃 후 unknown은 원격 실행 이력 확인 전 재시도하지 않는다. 공급자 idempotency 미지원이면 exactly-once를 보장하지 않는다. 승인에는 내용 해시/채널/미디어 revision을 묶는다. 멀티브랜드 데이터 격리와 예산은 공급자 연결 전 설계한다. 현재 로컬 lease DB를 게시 원장으로 오용하지 않는다.
