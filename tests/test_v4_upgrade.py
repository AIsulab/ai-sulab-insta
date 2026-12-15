"""v4 업그레이드 회귀 테스트: ledger Make 레코드 인식, guide v4 부품, reel2 노래방 자막."""
import json
import pathlib
import tempfile
import unittest

from engine import content, ledger
import guide
import reel2


class TestV4Upgrade(unittest.TestCase):
    def test_ledger_recognizes_make_published_records(self):
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td)
            (p / "published.json").write_text(
                json.dumps(
                    {
                        "instagram": "Make 실행 ababbf73 (사진 캐러셀)",
                        "reel": "게시됨(Make 실행 41ddf0 성공, share_to_feed=false)",
                        "youtube": "Make 실행 5fed3b (1차 400 실패, 재실행 성공)",
                        "facebook": "",
                        "published_at": "2026-12-14T08:12:26+09:00",
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            st = ledger.load(p)
            self.assertEqual(st["instagram_carousel"]["status"], "success")
            self.assertEqual(st["instagram_reel"]["status"], "success")
            self.assertEqual(st["youtube_short"]["status"], "success")
            self.assertNotIn("facebook_reel", st)

    def test_guide_v4_components_and_cover_art(self):
        self.assertIn("compare", content.GUIDE_VISUALS)
        self.assertIn("terminal", content.GUIDE_VISUALS)
        self.assertIn("compare", guide.DEMOS)
        self.assertIn("terminal", guide.DEMOS)
        c = {
            "id": "2026-12-14-test",
            "theme": "guide",
            "palette": "editorial",
            "category": "AI GUIDE | 테스트",
            "source": "출처 · 테스트 (2026-12-14)",
            "slides": [
                {"type": "cover", "title": "테스트 ==표지=="},
                {
                    "type": "body",
                    "num": 1,
                    "visual": "compare",
                    "title": "비교 ==카드==",
                    "before": "기존 문장",
                    "after": "개선 ==문장==",
                    "body": "줄1\n줄2\n줄3\n결론4",
                },
                {
                    "type": "body",
                    "num": 2,
                    "visual": "terminal",
                    "title": "터미널 ==카드==",
                    "command": "> test",
                    "cards": ["a.md", "b.md"],
                    "body": "줄1\n줄2\n줄3\n결론4",
                },
                {"type": "cta", "title": "마무리", "body": "저장해 두세요"},
            ],
        }
        h_cmp = guide.body(c["slides"][1], c, 2, 4)
        h_trm = guide.body(c["slides"][2], c, 3, 4)
        self.assertIn("cmp-strike", h_cmp)
        self.assertIn("a.md", h_trm)

    def test_reel2_karaoke_chunks_and_emoji_strip(self):
        chunks = reel2._karaoke_chunks("매번 같은 지시 그만 파일 1장으로 AI 직원 만들기 📋", 0.0, 2.4)
        self.assertGreaterEqual(len(chunks), 2)
        for st, en, html_txt in chunks:
            self.assertGreater(en, st)
            self.assertNotIn("📋", html_txt)
            self.assertIn("kw-hi", html_txt)

    def test_reel2_tts_text_cleans_emojis_and_symbols(self):
        raw = "복붙용 YAML 템플릿·프롬프트 전문은 캡션에 있어요 📋📤 @ai.sulab"
        cleaned = reel2._clean_tts_text(raw)
        self.assertNotIn("📋", cleaned)
        self.assertNotIn("📤", cleaned)
        self.assertNotIn("·", cleaned)
        self.assertIn("에이아이 수랩", cleaned)
        self.assertIn("야믈", cleaned)
        # Redundant English parenthetical after Korean word removed
        self.assertEqual(reel2._clean_tts_text("서브에이전트(Subagents)는 독립 창에서 일해요 → ✦"), "서브에이전트는 독립 창에서 일해요")
        # Natural suri preset has no chipmunk pitch/tempo distortion
        _, rate, pitch, af = reel2.VOICE_PRESETS["suri"]
        self.assertNotIn("asetrate", af)
        self.assertNotIn("atempo", af)
        self.assertEqual(pitch, "+0Hz")


if __name__ == "__main__":
    unittest.main()
