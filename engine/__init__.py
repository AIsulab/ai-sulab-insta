"""AI SULAB Autonomous Media Engine 2.0 — 기반 모듈 (Phase 1).

기존 렌더러(render.py · guide.py · reel2.py · build.py · blog.py · payload.py)는 그대로 두고,
그 위에 검증·중복 방지·품질 게이트·채널 변환·게시 기록·모델 추상화·비용 기록 계층을 얹는다.
표준 라이브러리만 쓴다(렌더링 의존성 없이 CI에서 바로 테스트되도록).

CLI: python3 -m engine --help
"""
__version__ = "2.0.0-phase1"
