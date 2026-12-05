import shutil

import pytest

from conftest import ROOT
from engine import media


def _info(**kw):
    v = {"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p", "width": 1080, "height": 1350}
    a = {"codec_type": "audio", "codec_name": "aac"}
    v.update(kw.pop("v", {}))
    streams = [v] + ([] if kw.pop("no_audio", False) else [a])
    fmt = {"duration": "6.0", "bit_rate": "1700000", "size": "1300000", **kw}
    return {"streams": streams, "format": fmt}


def test_good_carousel_item():
    assert media.evaluate(_info()) == ([], [])


@pytest.mark.parametrize("info, expect", [
    (_info(v={"codec_name": "hevc"}), "H.264"),
    (_info(v={"color_transfer": "smpte2084"}), "HDR"),
    (_info(v={"width": 1080, "height": 1920}), "화면비"),
    (_info(duration="2.0"), "길이"),
    (_info(bit_rate="30000000"), "비트레이트"),
    (_info(v={"pix_fmt": "yuv444p"}), "yuv420p"),
])
def test_spec_errors(info, expect):
    errors, _ = media.evaluate(info)
    assert any(expect in e for e in errors), errors


def test_warnings():
    _, w = media.evaluate(_info(v={"pix_fmt": "yuvj420p"}, no_audio=True))
    assert any("yuvj420p" in x for x in w) and any("소리 트랙" in x for x in w)


def test_reel_ratio():
    assert media.evaluate(_info(v={"width": 1080, "height": 1920}), "instagram_reel") == ([], [])


@pytest.mark.skipif(not shutil.which("ffprobe"), reason="ffprobe 없음")
def test_failed_1205_carousel_videos_pass_spec():
    """B-1 근거: 12-05 실패한 영상 캐러셀 7개는 규격 점검을 모두 통과한다 → 원인은 규격 밖(재시도·Meta 측)."""
    res = media.check_post(ROOT / "posts/2026-12-05-claude-projects-new")
    assert len(res) == 7 and all(not r["errors"] and not r["warnings"] for r in res)
