# AI SULAB · 빨간 펜 검수실

**아직 게시하지 않은 검토본입니다.**

- preview.html: 브라우저에서 8장 영상을 각각 재생하며 확인
- contact-sheet.jpg: 전체 구성 한눈에 보기
- slides/01.mp4 ~ 08.mp4: 번호순 6초 움직이는 캐러셀
- slides/01.jpg ~ 08.jpg: 정지 이미지 대체본
- slides/01.png ~ 08.png: PNG 원본
- reel.mp4: 40초 세로 릴스(무음)
- caption.txt: 복사용 한글+영문 캡션
- content.json: 원고·출처·참고 기법
- review.md: 확인 범위와 미확인 사항

기존 운영 코드 수정 없이 독립 제작했습니다. 실제 실행 화면이 아니라 설명용 연출입니다.
프롬프트로 AI 오류가 사라진다고 보장하지 않습니다.

재생성(원본 저장소 루트에서):
python drafts/2026-12-14-ai-feedback-redpen/make_post.py

정지 화면만:
python drafts/2026-12-14-ai-feedback-redpen/make_post.py --stills-only

전용 검사:
python drafts/2026-12-14-ai-feedback-redpen/test_make_post.py
