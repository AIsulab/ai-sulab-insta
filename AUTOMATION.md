# AI SULAB 2.0 자동화 운영 경계

2026-12-05: 현재 개발 작업은 [PROJECT_MASTER.md](PROJECT_MASTER.md)와 [AGENTS.md](AGENTS.md)를 따른다. 아래 기존 운영서는 과거 방식의 기록이다. **실제 게시·운영 환경 변경은 사용자 명시 승인 전 실행하지 않는다.** 과거의 “승인 없이 바로 게시”와 published.json 존재만으로 현재 승인을 추정하지 않는다. 외부 예약/Make/Aside 설정은 이번 작업에서 변경하지 않았다.

## 현재 실행 가능한 오프라인 명령
```sh
python3 -m sulab inventory
python3 -m sulab check posts/2026-12-05-claude-projects-new
python3 -m unittest discover -s tests -v
python3 -m sulab claim --task P2-001 --owner Codex --branch codex/editorial --resource repository-write --ttl 1800
python3 -m sulab leases
python3 -m sulab release --task P2-001 --owner Codex --branch codex/editorial
```
이 명령은 게시·외부 API 호출·운영 스케줄 실행을 하지 않는다. inventory는 저장소 읽기, claim/release는 로컬 DB 쓰기다. lease 만료 전에 같은 claim으로 갱신한다. `--db`로 공통 DB를 지정할 수 있다. 별도 PC의 DB는 공유되지 않는다.

news/guide 제작은 기존 build.py 경로를 유지한다. recorded는 tools/rec 전용이며 범용 빌드/블로그 생성에 넣지 않는다. 새 테스트는 임시 폴더로 출력하고 posts 바이너리를 덮어쓰지 않는다. 제작 도구 설치와 기존 명령은 아래 과거 기록을 참고하되 게시 단계는 실행하지 않는다.

## 독립 자동화로 전환하기 전 (미구현)
1. 외부 스케줄/Make blueprint·실행 이력과 현재 계정 인증 범위를 읽기 검증한다. 토큰은 Secrets/환경변수로만 주입한다.
2. 채널/format/revision별 delivery ledger와 승인 아티팩트, 재실행 중복 방지·불확실 결과 조회를 구현한다.
3. 공급자별 호출 비용/Make credits/렌더링 시간·저장공간을 계측하고 월 예산 한도와 차단을 테스트한다. config/engine.example.json은 설계 예시이며 아직 집행되지 않는다.
4. 백오프·rate limit·최대 재시도·토큰 만료·예외 알림을 구현한다. 게시 응답 타임아웃은 unknown으로 두고 원격 기록 확인 전 재시도하지 않는다.
5. GitHub Actions는 현재 없다. future CI는 외부 게시 없는 검사부터 PR 조건으로 설계한다. 운영 schedule 및 Vercel 배포는 별도 승인 후 연결한다. 미디어용 브랜치 push도 기존 외부 트리거 확인 전 자동 수행하지 않는다.

---

## 기존 운영서 (보존 기록, 현재 실행 승인 아님)

# AI SULAB 매일 자동 운영 설명서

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

## 1. 편성 (하루 2건)

| 요일 | 아침 8시 | 저녁 7시 |
|---|---|---|
| 월 | NEWS | GUIDE |
| 화 | NEWS | PROMPT |
| 수 | NEWS | GUIDE |
| 목 | NEWS | GUIDE |
| 금 | NEWS | PROMPT |
| 토 | GUIDE | 쉼 |
| 일 | WEEKLY | GUIDE |

- NEWS: 최근 48시간 공식 발표·업데이트 1건. 검정 뉴스 테마(`"theme": "news"`).
- GUIDE: 클로드·챗GPT·제미나이 등의 기능을 따라 하면 되는 단계로. 밝은 가이드 테마(`"theme": "guide"`). 댓글 키워드 필수.
- PROMPT: 복붙 프롬프트 3~5개 + 결과 예시. 가이드 테마, 시연 부품은 `prompt`/`chat`. 댓글 키워드 필수.
- WEEKLY: 이번 주 꼭 알아야 할 AI 5가지 순위. 뉴스 테마.

## 2. 주제 고르기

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

예시 두 개를 그대로 본떠 쓴다: 뉴스 `posts/2026-12-03-modu-ai/content.json`, 가이드 `posts/2026-12-05-claude-project/content.json`.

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
python3 build.py posts/<폴더>        # caption.txt, slides/NN.png·mp4, reel.mp4, reel_cover.jpg
```
- 만든 뒤 반드시 눈으로 확인: 표지·본문 한 장씩 PNG를 열어 글자 겹침, 잘림, 빈 화면이 없는지 본다.
- DM 자료: `dm_keyword`가 있으면 `posts/<폴더>/dm/index.html`에 약속한 자료(템플릿·프롬프트 전문)를 만든다. 나중에 DM 도구가 이 주소를 보낸다.

## 5. 게시 판단 (완전 자동, 2026-12-04 결정)

- 승인 없이 바로 게시한다. 매일 08:00·19:00(KST) 클라우드 예약 작업이 이 문서대로 실행한다.
- 아래면 게시하지 말고 원고까지만 커밋한 뒤 보고에 이유를 남긴다: 출처가 확인 안 될 때, 사람·기업에 대한 부정적 내용, 의료·투자·법률 조언, 같은 주제 중복 의심, `references/LEARNINGS.md` 품질 점검표를 하나라도 통과하지 못할 때.
- 워드프레스(wp_post)는 주소(sulab.shop)가 연결되지 않아 쓰지 않는다.

## 6. 게시

1. 커밋·푸시: 작성자 `AI SULAB <211802239+AIsulab@users.noreply.github.com>`. 커밋 해시를 기록한다.
2. `python3 blog.py posts/<폴더> <커밋>` → blog.html 생성 후 다시 커밋·푸시.
3. Make 시나리오 10279287 "AI SULAB — 멀티채널 게시"를 채널별로 실행(입력은 `payload.py`가 만든 files + caption):
   - `ig_carousel` : files = slides/NN.mp4 (thumb_offset 3000), caption
   - `ig_reel` : video_url = reel.mp4 jsDelivr 주소, share_to_feed = false (캐러셀과 피드 중복 방지), caption
   - `fb_reel` : video_url = reel.mp4, caption 첫 문단 + 해시태그
   - `yt_short` : video_url = reel.mp4, title = 표지 제목 한 줄 + " #shorts", caption = 한국어 캡션
   - 주소 형식: `https://cdn.jsdelivr.net/gh/AIsulab/ai-sulab-insta@<커밋>/posts/<폴더>/<파일>`
   - 실행이 실패하면 다시 돌리기 전에 실행 기록부터 확인한다(이미 올라갔을 수 있음).
4. 결과를 `posts/<폴더>/published.json`에 남기고 커밋: `{"instagram": "...", "reel": "...", "youtube": "...", "facebook": "...", "published_at": "..."}`
   - Aside(네이버 블로그·X·스레드·틱톡 담당)는 **published.json이 있는 폴더만** 올린다.

## 7. 기록과 개선 (매주 일요일)

- 스프레드시트 '자동화 파이프라인' 시트에 게시물별 주제·기둥·시간·주소·저장·댓글을 적는다.
- 기둥별 평균 저장·댓글, 가장 잘된 3건의 제목 패턴을 정리해 다음 주 주제 선택에 반영한다.

## 8. 연결 정보

- Make: eu2.make.com, 조직 4175566, 팀 2026193. 무료 요금제(활성 시나리오 2개, 월 1,000회).
- 인스타·페이스북 연결은 2027-02-01 만료 → 1월 말에 재연결.
- 저장소: github.com/AIsulab/ai-sulab-insta (jsDelivr로 공개 배포)
- Aside 지시문: `prompts/aside-operator.md`
