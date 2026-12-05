# Phase 1 테스트 보고서

검증일: 2026-12-05 KST. 기준 main `3e2f2a414639e49d296b8f6439b7ed6b6f437bdf`, 변경 브랜치 `codex/ai-sulab-2-foundation`. 아래 결과는 로컬 개발 기반 검증이다.

| 검사 | 결과 | 증거/범위 |
|---|---|---|
| 단위·통합 테스트 | 13/13 PASS | `python3 -m unittest discover -s tests -v` |
| 실제 프로세스 동시 claim | PASS | multiprocessing spawn 2개 중 1개만 소유권 확보 |
| 다중 자원 rollback/갱신/만료/해제 권한 | PASS | 충돌 후 부분 claim/이벤트가 남지 않음 |
| 잘못된 원고/JSON/visual·경로 이탈·symlink | PASS | 구조 오류를 보고, 외부 자산 경로 거부 |
| 녹화형 일반 build 보호 | PASS | 오류 발생 전에 기존 caption.txt 보존 |
| CLI claim/conflict/release | PASS | 종료 코드 0/2/0, 정확한 소유권 해제 |
| 기존 원고 호환 점검 | 4개, 구조 오류 0 | `python3 -m sulab inventory`, docs/inventory.json |
| 템플릿 이미지 smoke | PASS | news 8 + guide 7 + draft guide 7 = 22개, 1080×1350·글꼴 로드·비어 있지 않음 |
| 릴스 대표 장면 smoke | PASS | 원고 3개 × 표지/본문/CTA = 9개, 1080×1920 캡처 |
| ffmpeg smoke | PASS | 표지 3개에서 각각 1초 H264/yuv420p 생성 후 ffprobe 검사 |
| 기존 MP4 형식 점검 | 26개 읽기 성공 | 1080×1350 22개, 1080×1920 4개, 모두 H264 |
| 기존 미디어·원고·녹화 코드 보존 | PASS | posts/drafts/brand/references/tools/rec 전체 파일을 기준 커밋과 바이트 비교 |
| Python 컴파일/차이 공백 검사/문서 링크 | PASS | compileall, git diff --check, 로컬 링크 검사 |
| 알려진 credential 패턴 | 현재 추적 텍스트 0개 탐지 | AWS key/GitHub token/sk key/private key 패턴, Git 이력 전체 감사 아님 |

## 재현
```sh
python3 -m unittest discover -s tests -v
python3 -m sulab inventory
python3 -m compileall -q sulab tests build.py tools/smoke_render.py
npm ci --ignore-scripts
python3 tools/smoke_render.py --browser /usr/bin/chromium --output .sulab/render-smoke-new
```
smoke 출력 폴더는 새 경로여야 하며 기존 posts를 덮어쓰지 않는다. 기존 렌더러 의존성인 Playwright/numpy/Pillow, ffmpeg, 시스템 Chromium이 필요하다. 핵심 sulab CLI/테스트는 Python 표준 라이브러리만 사용한다. 이번 환경에 Python 의존성과 ffmpeg/Chromium은 기존 설치되어 있었고 npm lock의 Pretendard만 설치했다.

## 렌더링 증거와 제한
로컬 `.sulab/render-smoke-final/result.json`: slides=22, reel_frames=9, short_videos=3. 대표 6개 접촉 시트 `contact-sheet.jpg`를 눈으로 확인해 표지/본문/릴스의 글자·내용·레이아웃 표시를 확인했다. 모든 장면의 미세한 잘림·개인정보·내용 사실을 전수 검수한 것은 아니다.

첫 smoke 시도는 관리형 시스템 Chromium의 file:// 정책으로 차단되었다. smoke 도구는 생성한 HTML을 메모리에 올리고 저장소 글꼴을 data URI로 넣어 테스트한다. 다음 시도에서 미사용 weight 글꼴의 lazy loading 확인이 실패하여 `document.fonts.load`를 명시한 뒤 전체 통과했다. 브라우저 정책은 변경하지 않았다.

따라서 기존 `build.py`/render.py/reel2.py CLI의 전체 영상·전환·오디오 end-to-end 실행을 통과했다고 주장하지 않는다. 기존 render_video의 file:// 경로, 30fps 전체 인코딩, recorded 전용 제작/Aside 실행은 아직 이 환경에서 미검증이다. ffmpeg smoke는 정지 표지 인코딩이며 전체 애니메이션 검증이 아니다.

기존 MP4 26개 중 8개는 yuvj420p(캐러셀 7·릴스 1), 18개는 yuv420p이다. 이것이 원격 업로드 실패 원인인지는 확인되지 않았으며 대상 API 규격과 비교/정규화가 필요하다. 기존 자산을 재인코딩하지 않았다.

## 미검증 운영 항목
Make blueprint/실행 이력/현재 요금·잔여량, Aside 로그인/예약, GitHub 외부 스케줄, Vercel 설정, 8개 채널 실제 연결·게시 상태·API 인증 범위, 원고 공식 출처 사실, 성과 수집, 예산 집행은 검증하지 않았다. 테스트로 외부 API 호출·유료 모델 호출·실제 SNS 게시·운영 배포 변경을 하지 않았다.

## 판정
Phase 1의 공통 문서·별도 개발 브랜치·레거시 점검·로컬 협업 기반은 구현 및 검증했다. 분산 AI 협업/완전 무인 운영은 완료 상태가 아니다. 다음 우선 작업은 출처/주장 데이터 계약과 중복 방지, recorded 어댑터, 채널별 승인/배포 원장이다.
