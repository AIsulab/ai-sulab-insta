# AI SULAB 매일 자동 운영 설명서

> **문서 상태 (2026-12-11)**: 완전 자동 운영 설명서. 매일 08:00·19:00(KST) 클라우드 예약 작업이 이 문서대로 실행한다.
> 2.0 품질 엔진(`engine/`) 검수는 **9장**에 있고 **매 회차 필수**다(2026-12-11 대표 지시: "손대지 않아도 되는 고도화된 자동화").
> 전체 기준은 PROJECT_MASTER.md, 공통 AI 규칙은 AGENTS.md.

이 문서 하나만 읽으면 누구든(Claude, 지피니, AGY) 같은 품질로 하루 게시물을 만들고 올릴 수 있게 쓴 운영 설명서다.
계정: 인스타 @ai.sulab · 유튜브 @ai-sulab · 페이스북 페이지 '수튜디오' · X @aisulab · 스레드 @ai.sulab · 틱톡 · 네이버 블로그 이리스월드(AI 활용 카테고리)

## 0. 목표와 기준 계정

- 목표: 신경 쓰지 않아도 매일 AI 활용 정보를 올려서 팔로워를 키우는 계정. 핵심 지표는 **저장·댓글** (팔로우는 그 결과).
- 기준 계정(구조만 참고, 문장·이미지·디자인은 절대 그대로 가져오지 않는다):
  - @ai.trend.kr (에트매거진, 29만) — 사진 같은 표지 + 카테고리 칩 + 2줄 제목, 하루 3~4건, 'DM 발송 공지' 하이라이트
  - @prompt_what (프롬왓, 27만) — AI GUIDE 캐러셀: 번호 원, 핵심어 강조, 시연 화면, 마지막 결론 줄
  - @clauder.kr (2.6만, 게시물 18개) — "📩 귀찮으면 '가이드'라고 남겨 주세요", 1️⃣2️⃣3️⃣ 목록, "저장부터 하세요"
  - @readasesang.ai — "무료 플러그인 5가지" 같은 숫자 목록형
  - @reborn.ax — "이번 주 AI 소식 6가지, 1분 정리" 순위형 릴스
  - @thesanskaarsingh (141만) — 캡션 첫 줄이 항상 'Comment "키워드" to get …'
  - @aiscene.kr 릴스 — 한 마디 자막 + 움직이는 앱 화면 + 숫자 카운터 + 마스코트, 캡션 끝에 '⚠️ 알아 둘 것'·'📋 복사용'
  - @ai_freaks.kr — 영상 캐러셀: 위 실제 화면 녹화 + 아래 제목 2줄·본문 4줄(첫 줄 색 요약)
  - @sdk.kim.builds (7.3만) — 어두운 표지 + 흰 2줄 제목, 제목 공식 6종, '아무 댓글' → 자동 DM
  - @ai.marketing.honey 릴스 — 귀찮은 행동 지적 훅, 앱 목업, 노래방식 자막, 공유 유도(조회 12만)
- **품질 기준·레퍼런스 학습은 `references/LEARNINGS.md`가 기준이다.** 원고를 쓰기 전에 읽고, 올리기 전에 그 문서 4장 품질 점검표를 모두 통과해야 한다. 새 레퍼런스 분석 노트는 `references/log/`.
- 계정 성격: **AI 소식·툴·활용법을 매일 가장 빠르고 쉽게 알려 주는 정보 계정**. 대상은 AI에 관심 있는 누구나(직장인·학생·크리에이터·개발자 입문자). 특정 직업·업종을 내세우지 않는다.
- 우리만의 색: 공식 발표를 직접 확인한 **빠르고 정확한 소식** + 그 자리에서 따라 하는 **복붙 프롬프트·단계별 가이드**. 예시는 회사 업무·공부·글쓰기·콘텐츠 제작 같은 일상 상황으로 든다.

## 1. 편성 (하루 3건 · 아침/점심/저녁 3슬롯 체제, 2026-12-15 대표 확정)

| 요일 | 아침 08:00 (정기 자동) | 점심 12:30 (3-AI 스페셜) | 저녁 19:00 (정기 자동) |
|---|---|---|---|
| 월 | NEWS (Claude v4) | AGY 매거진 비주얼 | GUIDE (Claude v4) |
| 화 | NEWS (Claude v4) | Codex RED PEN 교정노트 | PROMPT (Claude v4) |
| 수 | NEWS (Claude v4) | AGY v4 커버아트 | GUIDE (Claude v4) |
| 목 | NEWS (Claude v4) | Codex RED PEN 교정노트 | GUIDE (Claude v4) |
| 금 | NEWS (Claude v4) | AGY 매거진 비주얼 | PROMPT (Claude v4) |
| 토 | GUIDE (Claude v4) | 쉼 | 쉼 |
| 일 | WEEKLY (Claude v4) | 3-AI 주간 회고/인기 리믹스 | GUIDE (Claude v4) |

- 아침(08:00)·저녁(19:00)은 기존 클라우드 자동화(Make)로 안정 공급하고, 점심(12:30)은 3-AI 시그니처(AGY 매거진·Codex RED PEN·v4 커버아트)를 Aside 7채널 발행으로 투입해 인스타 3열 그리드 1일 1줄을 균형 있게 채운다.

- NEWS: 최근 48시간 공식 발표·업데이트 1건. 멀티 테마(`"theme": "guide"`, `"palette": "studio"` 또는 `"blueprint"` — 검정+라임 거대 이모지 표지 대신 밝은 브리핑·설계도 구조 표지 사용).
- GUIDE: 클로드·챗GPT·제미나이 등의 기능을 따라 하면 되는 단계로. 멀티 테마(`"theme": "guide"`, `"palette": "editorial"` 또는 `"blueprint"`). 댓글 키워드 필수(DM 연결 검증 시).
- PROMPT: 복붙 프롬프트 3~5개 + 결과 예시. 멀티 테마(`"theme": "guide"`, `"palette": "clean"` 또는 `"editorial"`), 시연 부품은 `prompt`/`chat`.
- WEEKLY: 이번 주 꼭 알아야 할 AI 5가지 순위. 멀티 테마(`"theme": "guide"`, `"palette": "studio"` 또는 `"editorial"`).
- ※ 디자인 원칙 (2026-12-14 대표 확정, `references/log/2026-12-14-3dragon-pd-ai-team.md`):
  - 검정+라임 단일 스타일·거대 이모지 표지를 고집하지 않고 5종 멀티 테마(`editorial`, `blueprint`, `clean`, `studio`, 코드 중심일 때만 `midnight`)를 로테이션한다.
  - 표지(01)는 0.00초 첫 프레임부터 굵은 2줄 제목과 전체 구조 레이어 카드가 고정 노출되어 인스타 그리드에서 백지 썸네일이 나오지 않게 한다.
  - 릴스(`reel2.py`)는 페이지 넘김 효과음을 쓰지 않으며, 기본 무음(플랫폼 무료 음원 선택용) 또는 지정 BGM/보이스(`--voice suri/female/male`)를 사용한다.

### 1-1. 3-AI 시그니처 로테이션 규칙 (2026-12-15 대표 확정)

한 포맷만 반복해 피드 피로도가 쌓이지 않도록, 세 AI(Antigravity · Codex · Claude Code)의 강점을 살려 순환 제작한다. 모든 작업물은 `python -m engine check` PASS와 `python -m engine media` 통과를 공통 필수 관문으로 삼는다.

| 담당 AI | 시그니처 포맷 | 주력 주제 | 공용 파일 충돌 방지 규칙 |
|---|---|---|---|
| **Antigravity (AGY)** | **매거진 비주얼형** (다크/크림 교차, 커스텀 3D 커버·다이어그램) 또는 **v4 커버아트 통합 가이드** | 빅테크 신기능 속보(NEWS), 비주얼 이슈 브리핑, 스크롤 스톱 릴스 | 탈-템플릿 수제 HTML은 반드시 `posts/<폴더>/deck.html` 내부에만 두고 공용 `guide.py`·`render.py`를 임의 수정하지 않는다. |
| **Codex (GPT)** | **RED PEN 교정노트형** (크림 종이·빨간펜 취소선·포스트잇·체크리스트) | 프롬프트 교정(PROMPT), Before/After 비교, 실무 체크리스트 | 전용 제작기(`make_post.py`)·테스트(`test_make_post.py`)는 해당 게시물 폴더 안에 독립 보관해 공용 렌더러에 영향을 주지 않는다. |
| **Claude Code** | **Editorial 실전 가이드형** (v4 `guide.py` + `compare`/`terminal` + `cover_art.png`) | 따라 하기 튜토리얼(GUIDE), 도구 사용법, 매일 08:00/19:00 정기 자동 발행 | `main`의 공용 엔진(`build.py`, `guide.py`, `reel2.py`)을 기준으로 안정적으로 대량·정기 공급한다. |

- **권장 주간 로테이션**: 월(AGY 매거진 속보) → 수(Codex RED PEN 프롬프트·교정) → 금(Claude 실전 가이드), 정기 자동 슬롯은 `main` 공용 엔진으로 안정 운영.
- **공용 엔진 변경 원칙**: `guide.py`·`render.py`·`reel2.py`·`engine/` 수정은 별도 PR/브랜치에서 `python -m unittest`·`engine check` 검증을 마친 뒤 `main`에 단일 반영한다.


## 2. 주제 고르기

0. 먼저 `topics/queue.md`(대표 제보함)를 본다. 표시가 없는 후보가 이번 회차 성격(NEWS/GUIDE/PROMPT)에 맞고 공식 출처가 확인되면 그 주제를 쓰고, 그 줄에 `[사용: posts/<폴더>]` 를 붙여 함께 커밋한다. 확인이 안 되면 `[보류: 이유]` 를 붙이고 아래 순서로 넘어간다.
1. 아래 순서로 소식을 찾는다. 앞 단계에서 마땅한 주제가 없으면 다음 단계로 넘어간다.
   - ① 최근 48시간 공식 발표: OpenAI·Anthropic·Google(Gemini)·Meta AI·Microsoft 블로그와 릴리스 노트, 네이버·카카오 공식 발표
   - ② 최근 48시간 IT 매체: The Verge AI, TechCrunch AI, 긱뉴스(GeekNews), AI타임스
   - ③ 기준 계정(0장)이 최근에 다룬 AI 소식: **주제를 찾는 용도로만** 쓴다. 그 계정이 인용한 원래 출처(공식 발표·기사)를 찾아 직접 열어 보고, 문장·구성·이미지는 우리 방식으로 새로 쓴다.
   - ④ 그래도 없으면 최근 7일 안에 공개된 정보 가운데 아직 우리가 안 다룬 것, 또는 많이 쓰는 AI 툴의 활용법으로 대신한다.
   - 어느 단계든 출처 페이지를 직접 열어 확인한 사실만 쓰고, 캡션 출처에는 다른 계정이 아니라 원래 출처를 적는다.
2. 고르는 기준(위에서부터): ① 많은 사람이 오늘 바로 써 볼 수 있다 ② 화제성(새 모델·새 기능·큰 발표) ③ 무료이거나 이미 쓰는 구독으로 된다 ④ 숫자로 말할 수 있다(5개, 30초, 0원) ⑤ 국내 사용자가 체감한다.
3. 같은 주제를 최근 14일 안에 올렸으면 고르지 않는다(`posts/` 폴더 목록 확인).
4. 기준 계정이 이미 다룬 주제는 더 빠르거나(공식 발표 당일), 더 쉽게(따라 하는 단계·복붙 프롬프트) 풀 수 있을 때만 쓴다.

## 3. 원고 쓰기 — `posts/<YYYY-MM-DD>-<영문 슬러그>[-pm]/content.json`

0. **훅 선정 (`hook-writer` 단계)**: 본문을 쓰기 전 `references/hook-bank.md`를 읽고, 같은 주제로 서로 다른 유형(`H1`~`H5`)의 **표지 훅 5안**을 먼저 만든 뒤 과장·미검증 표현이 없고 가장 선명한 **1안**을 표지 제목으로 채택한다(`.claude/agents/hook-writer.md` 참고).
1. 예시 두 개를 그대로 본떠 쓴다: 뉴스 `posts/2026-12-03-modu-ai/content.json`, 가이드 `drafts/2026-12-05-claude-project/content.json`.

- 장 수: 표지 1 + 본문 4~6 + 마무리 1 (최대 8장).
- 제목: 숫자·혜택·대상 중 하나를 넣고, 핵심어 하나를 `==핵심어==`로 감싼다. 2줄 이내.
  - 좋은 예: "클로드에 나만의 ==전용 AI== 만드는 법", "무료도 ==5개==까지", "이번 주 AI 소식 ==5가지=="
- 본문: 장마다 4줄(한 줄 30자 안팎), 마지막 줄은 결론 한 줄(가이드 테마는 자동으로 굵게 강조). 무엇·어떻게·왜 좋은지·팁 중 3가지 이상이 들어가게 채운다. 본문 끝에 '활용 예시 3가지' 장을 하나 넣는다.
- 가이드 시연 부품(`visual`): `prompt`, `steps`, `chat`, `window`, `stat` 중 내용에 맞는 것. 쓰는 법은 `guide.py` 맨 위 설명.
- 뉴스 비주얼: 기존 `intro/phone/chat/tv/train/gauge`는 모두의 AI 전용이다. 새 뉴스는 가이드 부품을 쓰려면 `"theme": "guide"`로 쓰고 category만 "AI NEWS | …"로 바꾼다.
- 캡션 공식(`caption_ko`):
  1. 첫 줄 훅 + 이모지 1개 ("~하던 일, 이제 한 번이면 돼요", "이제 ~됩니다", 질문형)
  2. 무엇이 됐는지 2줄 → 어떻게 하는지 2줄
  3. GUIDE·PROMPT: 약속할 자료(템플릿·프롬프트 전문)는 캡션 '📋 복사용'에 직접 넣는다. DM 자동 발송 도구가 아직 없으므로 "DM으로 보내드려요"는 쓰지 않고 `dm_keyword`도 비워 둔다.
  4. "⚠️ 알아 둘 것" 2~5줄 (유료 전용 기능, 개인정보, 베타 등 사실만)
  5. "📋 복사용" (프롬프트 한 줄 또는 공식 링크)
  - 영어 번역(`caption_en`)은 3~4줄 요약. 해시태그 6~8개.
- 다시 쓰기: 공식 발표·기사·다른 계정 어디서 온 정보든 문장을 그대로 옮기지 않는다. 우리 말투로 새로 쓰고, 구성(순서·예시·비유)도 우리 식으로 바꾼다. 원문 그대로 쓰는 것은 짧은 인용(출처 표기)과 복붙 프롬프트·메뉴 이름뿐이다.
- 금지: 원문에 없는 숫자·인용, 실존 인물 사진·이름을 내세운 표지, 과장("역대급", "미쳤다"), 다른 계정 문장 베끼기, 협찬인데 #광고 빼기.
- 화면 연출에는 "설명용 연출" 표시가 자동으로 붙는다. 실제 메뉴 이름이 확실하지 않으면 일반 명칭(예: "프로젝트", "설정")으로 쓴다.

## 4. 만들기

처음 여는 작업 환경이면 준비부터:
```
git clone https://github.com/AIsulab/ai-sulab-insta && cd ai-sulab-insta
npm install                                   # Pretendard 글꼴
pip install --break-system-packages playwright numpy pillow && python3 -m playwright install --with-deps chromium
which ffmpeg || (apt-get update && apt-get install -y ffmpeg fonts-noto-color-emoji fonts-noto-cjk)
```

```
python3 build.py posts/<폴더>        # caption.txt, slides/NN.png·mp4·jpg, reel.mp4, reel_cover.jpg
```
- **제작 후 필수 3중 오타·오류 검수 게이트 (매 회차 예외 없음, 2026-12-15 대표 재확정: "게시물 제작 후에는 오타 및 오류를 꼭 검수")** — 아래 3단계를 모두 통과해 `review.md`에 기록하기 전에는 절대 6장 게시로 넘어가지 않는다.
  1. **1차 자동 검수**: `python3 -m engine check posts/<폴더> --write`(맞춤법·오타·반복어·따옴표 짝·출처·금지어)와 `python3 -m engine media posts/<폴더>`(해상도·yuv420p·AAC 오디오 트랙)를 모두 통과시킨다. 경고가 뜨면 하나씩 확인·수정한다.
  2. **2차 전 슬라이드 PNG·캡션 육안 전수 검수**: 원고 JSON이 아니라 **실제 렌더된 `slides/01.png`~`NN.png` 전부, `reel_cover.jpg`, 릴스 첫/중간/끝 프레임, `caption.txt` 전문**을 직접 열어 소리 내 읽듯 확인한다:
     - 오타·맞춤법·띄어쓰기·어색한 문장 (자동 검사가 놓치는 문맥 오류 포함)
     - **제목 숫자 ↔ 본문 개수 일치** (예: 제목이 "3원칙"이면 본문도 정확히 3개인지)
     - 글자 겹침·잘림·과도한 빈 여백·0.00초 백지 화면 여부, 장 번호(`01/N`~`N/N`) 연속성
     - 숫자·날짜·회사·기능 이름·URL이 공식 출처와 일치하는지, 캡션 중복 서명/X 채널 `@ai.sulab` 오표기 없는지
     - 마지막 장에 저장·공유 유도 문구가 있는지
  3. **3차 검수 기록 서명 (`review.md`)**: 확인한 항목마다 `- [x]`를 체크하고, 수정한 오타·오류 내역(없으면 "오타·오류 0건")을 `posts/<폴더>/review.md`에 남긴다. 하나라도 미해결이면 게시하지 않고 보류 보고한다.
- DM 자료: `dm_keyword`가 있으면 `posts/<폴더>/dm/index.html`에 약속한 자료(템플릿·프롬프트 전문)를 만든다. 나중에 DM 도구가 이 주소를 보낸다.

## 5. 게시 판단 (완전 자동, 2026-12-04 결정)

- 승인 없이 바로 게시한다. 매일 08:00·19:00(KST) 클라우드 예약 작업이 이 문서대로 실행한다.
- 아래면 게시하지 말고 원고까지만 커밋한 뒤 보고에 이유를 남긴다: 출처가 확인 안 될 때, 사람·기업에 대한 부정적 내용, 의료·투자·법률 조언, 같은 주제 중복 의심, `references/LEARNINGS.md` 품질 점검표를 하나라도 통과하지 못할 때. 4장 최종 검수(오타 포함)를 마치지 못했을 때.
- 워드프레스(wp_post)는 주소(sulab.shop)가 연결되지 않아 쓰지 않는다.

## 6. 게시

1. 커밋·푸시: 작성자 `AI SULAB <211802239+AIsulab@users.noreply.github.com>`. 커밋 해시를 기록한다.
2. `python3 blog.py posts/<폴더> <커밋>` → blog.html 생성 후 다시 커밋·푸시.
3. Make 시나리오 10279287 "AI SULAB — 멀티채널 게시"를 채널별로 실행(입력은 `payload.py`가 만든 files + caption):
   - `ig_carousel` : **사진 캐러셀로 바로 올린다** — `python3 payload.py posts/<폴더> <커밋> --images` (files = slides/NN.jpg, 주소는 raw.githubusercontent.com), caption
     - 실패하면: ① 실행 기록에서 게시 안 된 것을 확인 → ② 한 번만 다시 시도 → ③ 그래도 실패하면 릴스를 피드에 공유(share_to_feed = true).
     - 영상 캐러셀(`payload.py` 옵션 없이, slides/NN.mp4)은 쓰지 않는다. 근거: 12/5~12/11 영상 캐러셀 6회 모두 "Media upload has failed with error code 0"(jsDelivr·raw 주소 모두 실패), 사진 캐러셀은 12/10·12/11 2회 모두 성공. 인스타 쪽 영상 캐러셀 업로드 문제로 본다. 주간 점검에서 해결 소식이 확인되면 다시 시험한다.
   - `ig_reel` : video_url = reel.mp4 jsDelivr 주소, share_to_feed = false (캐러셀과 피드 중복 방지 — 캐러셀이 영상·이미지 어느 쪽으로든 올라갔으면 false), caption
   - `fb_reel` : video_url = reel.mp4, caption 첫 문단 + 해시태그
   - `yt_short` : video_url = reel_small.mp4 의 **raw.githubusercontent.com** 주소(12/10 jsDelivr 주소는 403, raw 는 성공. Make 파일 크기 한도 때문에 작은 파일 사용), title = 표지 제목 한 줄 + " #shorts", caption = 한국어 캡션
   - 주소 형식: 릴스(ig_reel·fb_reel)는 `https://cdn.jsdelivr.net/gh/AIsulab/ai-sulab-insta@<커밋>/posts/<폴더>/<파일>`(성공 확인), 캐러셀·유튜브는 `https://raw.githubusercontent.com/AIsulab/ai-sulab-insta/<커밋(40자)>/posts/<폴더>/<파일>`
   - 실행이 실패하면 다시 돌리기 전에 실행 기록부터 확인한다(이미 올라갔을 수 있음).
4. 결과를 `posts/<폴더>/published.json`에 남기고 커밋: `{"instagram": "...", "reel": "...", "youtube": "...", "facebook": "...", "published_at": "..."}`
   - Aside(X·스레드·틱톡 담당, 08:40·19:40 예약. 네이버 블로그는 Aside 오전 7시 별도 예약)는 **published.json이 있는 폴더만** 올린다.

## 7. 기록과 개선 (48시간 피드백 루프 + 매주 일요일 주간 점검)

- **48시간 성과 기록 (`analyst` 단계, `.claude/agents/analyst.md`)**: 게시 약 48시간 뒤 6개 채널의 실제 관측 지표(조회·저장·공유·댓글, 미표시 지표는 `-`)를 `references/hook-bank.md`에 누적하고, 반응이 좋았던 훅 유형과 테마를 다음 회차 `hook-writer` 우선 후보로 반영한다.
- 스프레드시트 '자동화 파이프라인' 시트에 게시물별 주제·기둥·시간·주소·저장·댓글을 적는다.
- 기둥별 평균 저장·댓글, 가장 잘된 3건의 제목 패턴을 정리해 다음 주 주제 선택에 반영한다.

## 8. 연결 정보

- Make: eu2.make.com, 조직 4175566, 팀 2026193. 무료 요금제(활성 시나리오 2개, 월 1,000회).
- 인스타·페이스북 연결은 2027-02-01 만료 → 1월 말에 재연결.
- 저장소: github.com/AIsulab/ai-sulab-insta (jsDelivr로 공개 배포)
- Aside 지시문: `prompts/aside-operator.md`

## 9. 2.0 품질 엔진 (매 회차 필수, 2026-12-11부터)

모든 명령은 저장소 루트에서. 엔진은 파이썬 표준 라이브러리만 쓰므로 따로 설치할 것이 없다.

1. 원고 작성 직후(3장 끝): `content.json` 에 `"topic": "<제품>/<기능>"` 을 넣는다(예: `"gemini/plugins"`). 중복 판정 키다.
2. 만들기 전(4장 앞) 품질 검사:
   ```
   python3 -m engine check posts/<폴더> --write    # PASS=0, HOLD=2 → quality.json 저장
   ```
   - HOLD 면 **차단 사유를 원고에서 고치고 다시 검사**한다(최대 2번). 흔한 사유: 본문 장에 숫자나 '따옴표로 감싼 기능 이름' 같은 구체 사실이 없음, 캡션에 '⚠️ 알아 둘 것'·'📋 복사용' 없음, 금지 표현.
   - 사실을 지어내서 통과시키지 않는다. 출처에서 확인한 숫자·메뉴 이름만 넣는다.
   - 2번 고쳐도 HOLD 거나 '중복' 판정이면 그 주제는 버리고 2장 순서로 다른 주제를 고른다. 그래도 안 되면 원고와 quality.json 만 커밋하고 게시하지 않은 이유를 보고한다.
   - PASS 면 출력의 "사람 확인 필요" 항목(출처 대조, 릴스 첫 1초 등)을 직접 확인하고 보고에 적는다.
3. 만든 뒤(4장 끝) 영상 규격 확인: `python3 -m engine media posts/<폴더>` — FAIL 이면 build.py 를 다시 돌리고, 그래도 FAIL 이면 사진 캐러셀(6장 ②)로 올린다.
4. (선택) 게시 기록 장부: `python3 -m engine record posts/<폴더> <채널> success|failed ...` — 채널: instagram_carousel, instagram_reel, facebook_reel, youtube_short. published.json 은 6장 4번 형식으로 직접 쓴다.
5. 상태 확인: `python3 -m engine status`

## 10. 회차 보고 형식

마지막 보고는 표 하나: 주제, 게시물 폴더, 품질 점수(PASS/HOLD·총점), 최종 검수(고친 오타·문제 수), 커밋, 채널별 결과(성공/실패, 주소 또는 Make 실행 ID, 실패 이유, 대체 경로를 썼으면 무엇을 썼는지).
