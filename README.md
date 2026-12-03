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
