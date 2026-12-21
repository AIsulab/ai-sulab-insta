# 긴급 발행 중지 — 2026-12-22 대표 지시 (최우선)

모든 SNS 채널 자동 발행 및 Make 시나리오 10279287 호출을 금지한다. 클라우드 예약 작업은 즉시 종료하고, 원고·미디어 제작, 게시물 커밋·푸시, Make 실행·재시도, Aside 인계를 진행하지 않는다. 기존의 승인 없는 발행·08:00/19:00 운영 지침은 중단되었다. `published.json`, 품질 PASS, 과거 승인도 재개 허가가 아니다. 예약 자체의 삭제·비활성화는 외부 서비스에서 별도로 확인해야 한다.

`config/publishing.json`의 `enabled: false`는 전역 차단이다. 이를 우회하거나 임의로 해제하지 않는다. 대표의 별도 재개 승인 후에만 검증된 변경으로 해제한다. 이번 긴급 중지 변경의 커밋·푸시는 대표가 승인했다.

# CLAUDE.md — Claude / Claude Code 작업 규칙

공통 규칙은 **AGENTS.md**, 기준은 **PROJECT_MASTER.md**. 이 문서는 Claude 역할에 필요한 것만 더한다(충돌 시 AGENTS.md 우선).

## 1. Claude — 콘텐츠 기획·품질 개선

- 원고 작성은 AUTOMATION.md 2~3장 + CONTENT_GUIDELINES.md + references/LEARNINGS.md 를 따른다.
- 새 원고 `content.json` 에는 `topic`(예: `"claude/projects"`)을 넣는다 — 중복 판정 키.
- 원고 완성 후 반드시:
  ```
  python3 -m engine check posts/<폴더>
  ```
  HOLD 면 차단 사유를 고치거나, 게시하지 않고 보고한다. PASS 여도 "사람 확인 필요" 항목(출처 대조·릴스 첫 1초 등)을 직접 확인하고 보고에 적는다.
- 출처 페이지를 직접 열어 확인하지 못한 숫자·날짜는 쓰지 않는다. 불확실하면 Gemini 검증 요청(GEMINI.md 형식)을 TASKS.md 에 남긴다.
- 품질 기준 개선 제안은 근거(게시물 성과·레퍼런스 노트)와 함께 CONTENT_GUIDELINES.md 또는 LEARNINGS.md 에 반영하고, 엔진 규칙 변경이 필요하면 TASKS.md 에 Codex 작업으로 올린다.

## 2. Claude Code — 코드 리뷰·기술 검수

리뷰 체크리스트
1. 기존 운영 흐름(build.py → Make → published.json → Aside)을 깨지 않는가? `tests/test_legacy_scripts.py` 통과?
2. 실제 게시·외부 호출이 기본 dry-run/승인 뒤에만 일어나는가?
3. 비밀값이 코드·로그·테스트 픽스처에 없는가?
4. 실패 시 상태가 기록되고(ledger), 같은 채널 중복 게시가 막히는가?
5. 테스트가 실제 동작을 확인하는가(모킹만으로 "검증됨" 표시 금지)?
6. 설정값이 config/ 에 있는가? 브랜드 하나에 묶인 하드코딩은 없는가?

검수 결과는 TEST_REPORT.md 에 날짜·범위·결과·미검증 항목으로 남긴다.

## 3. 환경 메모 (클라우드 세션)

- 렌더 재현: `npm install`, `pip install playwright==<미리 설치된 Chromium 과 맞는 버전> numpy pillow`, 필요하면 `PLAYWRIGHT_BROWSERS_PATH` 지정. ffmpeg 필요.
- 게시 작성자: `AI SULAB <211802239+AIsulab@users.noreply.github.com>` (운영 게시물 커밋만).
