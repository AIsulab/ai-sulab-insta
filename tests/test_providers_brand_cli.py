import json

import pytest

from conftest import ROOT
from engine import providers
from engine.__main__ import main
from engine.brand import BrandError, list_brands, load_brand
from engine.providers import GenRequest


def test_mock_provider_deterministic_and_logged(tmp_path):
    p = providers.get("mock")
    r1 = p.generate(GenRequest("주제를 골라 줘", task="topic_pick"), usage_dir=tmp_path)
    r2 = p.generate(GenRequest("주제를 골라 줘", task="topic_pick"), usage_dir=tmp_path)
    assert r1.text == r2.text and r1.cost_usd == 0.0
    u = providers.month_usage(usage_dir=tmp_path)
    assert u["calls"] == 2 and u["by_task"]["topic_pick"]["calls"] == 2


def test_mock_fixed_responses(tmp_path):
    p = providers.get("mock", responses={"judge": '{"score": 4}'})
    assert json.loads(p.generate(GenRequest("x", task="judge"), usage_dir=tmp_path).text) == {"score": 4}


def test_unknown_provider():
    with pytest.raises(KeyError):
        providers.get("nope")


def test_unverified_price_is_none_and_warns(tmp_path):
    class Fake(providers.Provider):
        name = "fakeco"

        def _call(self, req):
            return "ok", 1000, 100

    providers.register("fakeco", Fake)
    r = providers.get("fakeco", "m1").generate(GenRequest("x"), usage_dir=tmp_path)
    assert r.cost_usd is None  # 단가 미확인이면 추정하지 않는다
    status, u = providers.budget_status(10.0, usage_dir=tmp_path)
    assert status == "warn" and u["unpriced_calls"] == 1


def test_price_and_budget_block(tmp_path):
    pricing = tmp_path / "pricing.json"
    pricing.write_text(json.dumps({"models": {"fakeco/m1": {"input_per_mtok": 3.0, "output_per_mtok": 15.0}}}))
    assert providers.price("fakeco", "m1", 1_000_000, 100_000, path=pricing) == 4.5
    providers.log_usage(providers.GenResult("x", "fakeco", "m1", 1, 1, 1, 6.0), "draft", tmp_path)
    assert providers.budget_status(5.0, usage_dir=tmp_path)[0] == "block"
    assert providers.budget_status(None, usage_dir=tmp_path)[0] == "ok"


def test_brand_registry(tmp_path):
    assert "ai-sulab" in list_brands()
    b = load_brand()
    assert b["repo"] == "AIsulab/ai-sulab-insta"
    (tmp_path / "broken.json").write_text(json.dumps({"id": "broken"}))
    with pytest.raises(BrandError):
        load_brand("broken", brands_dir=tmp_path)
    with pytest.raises(BrandError):
        load_brand("missing", brands_dir=tmp_path)


def test_cli_exit_codes(capsys, monkeypatch):
    monkeypatch.chdir(ROOT)
    assert main(["validate", "posts/2026-12-05-claude-projects-new"]) == 0
    assert main(["check", "posts/2026-12-05-claude-projects-new"]) == 0
    assert main(["check", "posts/2026-12-03-modu-ai"]) == 2
    assert main(["can-publish", "posts/2026-12-05-claude-projects-new", "instagram_reel"]) == 3
    assert main(["plan", "posts/2026-12-05-claude-projects-new", "--json", "--commit", "3e2f2a4"]) == 0
    out = capsys.readouterr().out
    plan = json.loads(out[out.index('{\n  "post"'):])
    assert plan["dry_run"] is True and plan["quality_decision"] == "PASS"
