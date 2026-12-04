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
