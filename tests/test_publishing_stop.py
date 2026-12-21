import copy
import json

import pytest

import payload
from engine import channels, ledger, publishing
from engine.__main__ import main
from engine.brand import load_brand


def test_deployed_policy_blocks_every_channel_and_payload(make_post):
    post = make_post(media=True)
    brand = load_brand()
    assert publishing.block_reason()
    assert all(not cfg["enabled"] for cfg in brand["channels"].values())
    # Passing an enabled channel must not bypass the independent global switch.
    permissive = copy.deepcopy(brand)
    for cfg in permissive["channels"].values():
        cfg["enabled"] = True
    for plan in channels.plan_all(post, permissive, "733e60d"):
        assert plan["enabled"] is False and plan["delivery"] == "none"
        assert plan["issues"] and "media" not in plan and "text" not in plan
        assert ledger.can_publish(post.path, plan["channel"])[0] is False
    with pytest.raises(publishing.PublishingStopped):
        payload.build(post.path, "733e60d", images=True)


def test_pending_rejected_without_writing_and_history_remains_readable(make_post):
    post = make_post()
    with pytest.raises(publishing.PublishingStopped):
        ledger.record(post.path, "instagram_reel", "pending")
    assert not (post.path / ledger.STATE_FILE).exists()
    # Historical outcomes can still be recorded without signalling an Aside upload.
    ledger.record(post.path, "instagram_reel", "success", url="https://example.com/old")
    assert ledger.load(post.path)["instagram_reel"]["status"] == "success"
    assert not (post.path / ledger.LEGACY_FILE).exists()


@pytest.mark.parametrize("text", [None, "{", "[]", "null", '{}', '{"enabled": "true"}', '{"enabled": 1}'])
def test_missing_or_invalid_policy_fails_closed(tmp_path, monkeypatch, text):
    policy = tmp_path / "publishing.json"
    if text is not None:
        policy.write_text(text, encoding="utf-8")
    monkeypatch.setattr(publishing, "CONFIG_PATH", policy)
    assert publishing.block_reason()
    with pytest.raises(publishing.PublishingStopped):
        publishing.require_enabled()


def test_policy_is_reread_without_environment_override(tmp_path, monkeypatch):
    policy = tmp_path / "publishing.json"
    monkeypatch.setattr(publishing, "CONFIG_PATH", policy)
    monkeypatch.setenv("PUBLISHING_ENABLED", "true")
    policy.write_text(json.dumps({"enabled": True}), encoding="utf-8")
    assert publishing.block_reason() is None
    policy.write_text(json.dumps({"enabled": False}), encoding="utf-8")
    assert publishing.block_reason()


def test_cli_denies_execution_and_dry_run_has_no_upload_material(make_post, capsys):
    post = make_post(media=True)
    assert main(["can-publish", str(post.path), "x"]) == 3
    assert main(["record", str(post.path), "x", "pending"]) == 3
    capsys.readouterr()
    assert main(["plan", str(post.path), "--json", "--commit", "733e60d"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["dry_run"] is True
    assert all(not p["enabled"] and not p["ledger"]["can_publish"] for p in result["plans"])
