# TEST_REPORT — Phase 1 테스트 보고

- 일시: 2026-12-05 · 검수: Claude Code · 브랜치 `claude/engine-2.0` (기준 main `3e2f2a4`)
- 환경: 클라우드 컨테이너 Python 3.13, ffmpeg, Playwright 1.63 + 미리 설치된 Chromium / GitHub Actions ubuntu-latest Python 3.12
- 실제 게시·Make 실행·운영 설정 변경: **하지 않음**. Make 는 시나리오 목록·실행 기록 **읽기만** 했다.

## 요약

| ID | 범위 | 결과 | 근거 |
|---|---|---|---|
| T-1 | 스키마 검증(content.py) | ✅ 13개 통과 | tests/test_content.py, 기존 게시물 4건 오류 0 |
| T-2 | 중복 검사(dedup.py) | ✅ 6개 통과 | tests/test_dedup.py |
| T-3 | 품질 게이트(quality.py) | ✅ 10개 통과 | tests/test_quality.py |
| T-4 | 채널 변환·게시 기록·모델 계층·CLI | ✅ 24개 통과 | test_channels / test_ledger / test_providers_brand_cli |
| T-5 | 기존 렌더러 PNG 스모크 | ✅ 2개 통과(로컬·CI) | tests/test_render_smoke.py |
| T-6 | 기존 스크립트 회귀(payload·build.caption·blog) | ✅ 5개 통과 (버그 1건 확인) | tests/test_legacy_scripts.py |
| T-7 | GitHub Actions `engine-ci` | ✅ unit·render-smoke 모두 success | https://github.com/AIsulab/ai-sulab-insta/actions/runs/47478174414 |

로컬 전체: `python3 -m pytest` → **64 passed**. CI unit: 62 passed, 1 skipped(렌더 스모크 모듈 — 의도된 건너뜀), CI render-smoke: 2 passed(`REQUIRE_RENDER=1` 이라 건너뜀 불가).

## 상세

### T-1 스키마
- 기존 4건(news·guide·recorded 테마 전부) 오류 0.
- 오류 탐지 8종: 알 수 없는 theme/pillar, source 누락, 표지 없음, 테마에 맞지 않는 visual, 부품 필수값 누락, body 누락, 10장 초과 + 폴더 이름 형식, recorded 테마 title/video 누락, dm_keyword 경고.

### T-2 중복
- 실제 데이터 보정: `claude-projects-new` ↔ `claude-project` 유사도 0.091 → related(공통어 '프로젝트'), 나머지 쌍 0.018~0.048 → 무관.
- 근접 복제 → duplicate, 같은 `topic` 키(대소문자·공백 무시) → duplicate, 14일 창 밖 제외.
- **한계**: 표현이 완전히 다른 같은 주제는 놓칠 수 있음 → `topic` 키 필수화(P1-9)·임베딩(Phase 2).

### T-3 품질 게이트 — 기존 게시물 판정(회귀 고정)

| 게시물 | 판정 | 총점/30 | 주요 사유 |
|---|---|---|---|
| 2026-12-03-modu-ai | HOLD | 25.0 | ⚠️/📋 없음, 본문 2~5번 장 숫자 없음, 실용성 0.5 (LEARNINGS 도입 전 원고) |
| 2026-12-04-claude-watch-pm | HOLD | 26.9 | 본문 3·4번 장 숫자 없음 |
| 2026-12-05-claude-projects-new | PASS | 24.6 | manual 5항목(출처 대조·릴스 확인 등) 남음 |
| drafts/2026-12-05-claude-project | HOLD | 23.8 | 4번 장 숫자 없음 |

해석: 이미 게시된 글을 지금 기준으로 사후 평가한 것이다. 점검표 2번(장마다 숫자)이 엄격해 HOLD 가 많다 —
기준이 운영에 맞는지 Claude(콘텐츠)·대표가 검토 필요(D-1 의 '기록만' 기간 권장 이유).

### T-4 채널·기록·모델
- X 가중 글자 수(한글 2·URL 23), 긴 한국어 캡션도 280 이내, `@ai.sulab` → "인스타 ai.sulab" 치환, 4+4 타래.
- 8채널 전부 글자 한도 이내, 유튜브 제목 ≤100자+#shorts, 틱톡 필수 태그, 네이버 태그 ≤10, 워드프레스 비활성 이유 표시.
- 실제 게시물 dry-run: `claude-projects-new` X 250/280, 스레드 292/500, 캐러셀 캡션 1,096/2,200.
- ledger: 기존 published.json 읽기(빈 문자열은 성공 아님), pending 재시도 차단, 실패 3회 후 사람 확인, 성공 기록이 실패로 덮이지 않음, published.json 은 인스타 성공 때만 새로 생성.
- providers: Mock 결정성, 사용량 기록, 단가 미확인 → cost None + 예산 warn, 예산 초과 → block.

### T-5 렌더 스모크
- `render.py` 로 guide 7장·news 8장 PNG(1080×1350) 생성, 빈 화면 아님.
- 원본 PNG 와 비교: 픽셀 차이는 화살표 글리프(시스템 이모지 글꼴) 정도 — 레이아웃 동일(육안 비교).
- 재현 조건: Playwright 파이썬 패키지 버전이 미리 설치된 Chromium 과 맞아야 함(1.65 는 실패, 1.63 성공).

### T-6 기존 스크립트 회귀
- `payload.build`: Make 입력 형식(VIDEO·thumb_offset 3000·커밋 고정 주소) 그대로.
- `build.caption`: 기존 caption.txt 와 바이트 단위 동일하게 재생성.
- `blog.build`: guide 테마 정상(소제목 5개) / **recorded 테마 KeyError(B-2)** / 제목에 `==` 잔존(B-4) — 현재 동작을 테스트로 고정, 수정은 P1-7.

## 검증하지 않은 것 (완료로 표시하지 않음)

| 항목 | 이유 |
|---|---|
| `--video` 슬라이드 MP4, `reel2.py` 릴스 재렌더 | 시간 소요(장당 180프레임). 운영 산출물은 존재 |
| `tools/rec/` 녹화 파이프라인 | 대표 PC·Aside 전용 |
| 실제 게시(Make·Aside)와 `engine record` 실운영 기록 | 승인 필요(D-1) |
| 실제 모델 API 호출·비용 | 어댑터·키 없음(D-4) |
| 품질 점수와 실제 성과(저장·공유)의 상관 | 성과 데이터 수집 전(Phase 4) |
| 플랫폼 규격 최신값(해시태그 상한 등) | 리서치 과제 R-1~R-7 |

---

## 추가 보고 — 2026-12-05 (Phase 1 마무리 작업)

| ID | 범위 | 결과 | 근거 |
|---|---|---|---|
| T-8 | 영상 규격 점검 `engine/media.py` | ✅ 10개 통과 | tests/test_media.py |
| T-9 | blog.py 수정(B-2·B-4) | ✅ | test_blog_for_guide_theme, test_blog_for_recorded_theme, test_blog_recorded_without_slide_text_has_no_sections |
| T-10 | 품질 점검표 2번: 기능 이름을 구체 사실로 인정 | ✅ | test_feature_names_count_as_concrete |

로컬 전체: **76 passed**.

### B-1(인스타 영상 캐러셀 실패) 조사 결과
- 12-05 실패 영상 7개: H.264 High · yuv420p · AAC 48kHz · 1080×1350 · 5~23초 · 약 0.8Mbps → **규격 점검 전부 통과**. 성공한 12-03 영상과 같은 규격.
- Meta 오류 문서: 2207032 = "Create media fail, please try to re-create media"(새 컨테이너로 재시도 권장).
- `error code 0`: Make 커뮤니티에 같은 증상(영상이 들어간 캐러셀) 보고만 있고 공식 원인·해결책 없음.
- 결론: 원인 미확정. 규격 문제는 아닐 가능성이 높다. 대응 후보 = 시간 두고 새 컨테이너 재시도 → 실패 시 PNG 캐러셀 대체(D-2 결정 필요).
- 부수 발견: 12-04 게시물 영상이 yuvj420p(풀 레인지) — 경고(B-9).

### 데이터 변경
- `posts/2026-12-05-claude-projects-new/content.json`: 슬라이드별 role·title·body·source 추가. 내용은 `tools/rec/build_car.py` 원문 그대로이고, 게시된 PNG 7장과 순서를 눈으로 대조했다.
- 같은 폴더 `blog.html` 생성(이미지 주소는 main 커밋 `3e2f2a4` 고정). 이 환경에서는 jsDelivr 접속이 막혀 이미지 주소가 실제로 열리는지는 확인하지 못했다.
- 4개 게시물에 `topic` 키 추가.

### 품질 게이트 판정 변화
| 게시물 | 이전 | 지금 | 이유 |
|---|---|---|---|
| 2026-12-05-claude-projects-new | PASS 24.6 | PASS 25.0 | 슬라이드 글이 생겨 본문 검사가 가능해졌고, 기능 이름 인정으로 통과 |
| 2026-12-03-modu-ai | HOLD | HOLD | 본문 2·4번 장에 숫자·기능 이름 없음, ⚠️/📋 없음 |
| 2026-12-04-claude-watch-pm | HOLD | HOLD | 본문 3·4번 장 |
| drafts/2026-12-05-claude-project | HOLD | HOLD | 본문 4번 장 |
