"""기존 렌더러(render.py) 스모크 테스트. Playwright·Chromium·Pretendard(npm) 가 있을 때만 돈다.

로컬: PLAYWRIGHT_BROWSERS_PATH 가 맞아야 한다(AUTOMATION.md 4장 준비 단계).
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys

import pytest

from conftest import ROOT

# CI 에서는 REQUIRE_RENDER=1 로 돌려, 준비가 안 됐을 때 '건너뜀'으로 조용히 통과하지 않게 한다.
if os.environ.get("REQUIRE_RENDER") != "1":
    pytest.importorskip("playwright")
    pytest.importorskip("PIL")
    pytestmark = pytest.mark.skipif(not (ROOT / "node_modules/pretendard").exists(), reason="npm install 필요(Pretendard)")


@pytest.mark.parametrize("rel, n", [("drafts/2026-12-05-claude-project", 7), ("posts/2026-12-03-modu-ai", 8)])
def test_render_png(tmp_path, rel, n):
    from PIL import Image
    dst = tmp_path / pathlib.Path(rel).name
    dst.mkdir()
    shutil.copy(ROOT / rel / "content.json", dst / "content.json")
    r = subprocess.run([sys.executable, "render.py", str(dst)], cwd=ROOT, capture_output=True, text=True, timeout=300,
                       env={**os.environ})
    assert r.returncode == 0, r.stderr[-2000:]
    pngs = sorted((dst / "slides").glob("[0-9][0-9].png"))
    assert len(pngs) == n == len(json.loads((dst / "content.json").read_text())["slides"])
    for p in pngs:
        im = Image.open(p)
        assert im.size == (1080, 1350)
        assert len(im.convert("L").resize((54, 67)).getcolors(4096) or []) > 8, f"빈 화면 의심: {p.name}"
