# AI SULAB 인스타그램 자동화 (@ai.sulab)

매일 AI 소식을 캐러셀(이미지·영상)로 만들어 @ai.sulab에 올리는 저장소입니다.

## 구조
- `render.py` — `content.json` 하나로 1080×1350 슬라이드 PNG와 6초 MP4를 만드는 렌더러
- `posts/<날짜-주제>/content.json` — 게시물 원본(원고·출처·캡션·해시태그)
- `posts/<날짜-주제>/slides/` — 완성된 슬라이드 (인스타 업로드용 공개 주소로 사용)
- `posts/<날짜-주제>/caption.txt` — 업로드용 캡션
- `brand/` — 프로필·하이라이트 커버

## 사용법
```
npm i            # Pretendard 글꼴
pip install playwright && playwright install chromium
python3 render.py posts/<게시물 폴더> --video
```

자세한 운영 방법은 AUTOMATION.md(작성 예정)를 참고하세요.

## 릴스 v2 (reel2.py)
`python3 reel2.py posts/<폴더>` → 9:16 전용 장면 구성, 밀기 전환, 자동 생성 배경음·효과음, 첫 프레임부터 내용 표시, 인스타 UI 안전 영역 준수. 결과: reel.mp4, reel_cover.jpg

## 참고 계정
- @ai.trend.kr — 기본 세팅 레퍼런스
- @prompt_what (프롬왓, 팔로워 27만) — 하이라이트 6분류(AI 뉴스·가이드·영상·위클리·트렌드·이미지), 표지 하단에 카테고리 칩 + 2줄 굵은 제목, 캡션 첫 줄은 "이제 ~됩니다/~해요" 식 체감형 훅, 툴 사용법·업데이트 소식 위주
- @prompt_what 게시물 Df5qIsak2Ah (AI GUIDE, 좋아요 1.5천·댓글 2.4천) 구조:
  - 표지: 3D 클레이풍 AI 이미지 전면 + 하단 "AI GUIDE" 칩 + 흰 굵은 2줄 제목(숫자 강조: "클로드 직원 72명")
  - 본문: 밝은 크림 배경 + 옅은 아이콘 패턴, 왼쪽 위 번호 원(①②③), 제목 속 핵심어만 주황색, 그 아래 작은 알약 부제("명령 두 줄 + 확인 한 줄")
  - 가운데: 실제 화면처럼 만든 시연 창(움직임) + 마스코트가 창 옆에서 빼꼼, 오른쪽 위 "설명용 연출" 표기
  - 아래: 설명 3줄, 마지막 줄만 주황색 굵게(결론 한 줄)
  - 숫자는 큰 인포그래픽(72명 / 327개 / 25개)
  - 캡션: 한국어 → 영어 번역 → Edit/Source 표기


## AI SULAB 2.0 개발 기반

공통 기준은 [PROJECT_MASTER.md](PROJECT_MASTER.md), 작업 규칙은 [AGENTS.md](AGENTS.md), 현재 상태는 [TASKS.md](TASKS.md)를 확인하세요. 2.0 기반은 외부 호출 없는 Python 표준 라이브러리 도구입니다.

```sh
python3 -m sulab inventory
python3 -m unittest discover -s tests -v
```

구조 검사 통과는 출처 검증이나 게시 승인이 아닙니다. 채널 연결은 실제 검증 전까지 미검증입니다. recorded 원고는 `build.py`와 호환되지 않으며 전용 제작 경로를 사용합니다. [ARCHITECTURE.md](ARCHITECTURE.md), [ROADMAP.md](ROADMAP.md), [TEST_REPORT.md](TEST_REPORT.md)에 상세 분석과 검증 범위를 기록합니다.
