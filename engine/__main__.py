"""AI SULAB 엔진 CLI.

  python3 -m engine validate posts/<폴더> [...]          스키마 검사
  python3 -m engine check posts/<폴더> [--json] [--write] 품질 게이트 (PASS=0, HOLD=2)
  python3 -m engine plan posts/<폴더> [--commit 해시] [--channels x,threads] [--json]
                                                         채널별 게시안(dry-run, 실제 게시 안 함)
  python3 -m engine status                               게시물 × 채널 상태표 + 품질 판정
  python3 -m engine can-publish posts/<폴더> <채널>       중복·재시도 가능 여부
  python3 -m engine record posts/<폴더> <채널> <상태> [--url U] [--error E] [--run-id R]
  python3 -m engine media posts/<폴더> [--channel instagram_reel]  영상 규격 점검(ffprobe)
  python3 -m engine usage [--month YYYY-MM]              모델 사용량·비용
  python3 -m engine brands                               등록된 브랜드
공통 옵션: --brand <id> (기본 ai-sulab)
"""
import argparse
import json
import os
import pathlib
import sys

from . import brand as brand_mod
from . import channels as ch_mod
from . import ledger, providers, quality, publishing
from .content import iter_posts, load_post, validate


def _others(b, root=None):
    # 현재 폴더 기준 상대 경로로 다뤄야 보고서·상태표에 짧고 같은 경로가 찍힌다
    base = pathlib.Path(root) if root else pathlib.Path(os.path.relpath(brand_mod.ROOT))
    out = list(iter_posts(base / b["content_root"]))
    if b.get("drafts_root"):
        out += list(iter_posts(base / b["drafts_root"]))
    return out


def _print_report(r):
    print(f"[{r['decision']}] {r['post']}  총점 {r['total']}/{r['max_total']}  ({r['method']})")
    for a in quality.AXES:
        s = r["scores"][a]
        print(f"  {quality.AXIS_KO[a]:<8} {s['score']:>4}  {s['why']}")
    for k, title in (("blockers", "차단 사유"), ("warnings", "경고"), ("manual_checks", "사람 확인 필요")):
        if r[k]:
            print(f"  {title}:")
            for x in r[k]:
                print(f"   - {x}")


def cmd_validate(a, b):
    bad = 0
    for d in a.posts:
        errs, warns = validate(load_post(d))
        print(("OK  " if not errs else "FAIL") + f" {d}")
        for e in errs:
            print("   ✗", e)
        for w in warns:
            print("   !", w)
        bad += bool(errs)
    return 1 if bad else 0


def cmd_check(a, b):
    post = load_post(a.post)
    r = quality.evaluate(post, _others(b), b)
    if a.write:
        (post.path / "quality.json").write_text(json.dumps(r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False, indent=2)) if a.json else _print_report(r)
    return 0 if r["decision"] == "PASS" else 2


def cmd_plan(a, b):
    post = load_post(a.post)
    names = a.channels.split(",") if a.channels else None
    plans = ch_mod.plan_all(post, b, a.commit, names)
    for p in plans:
        ok, why = ledger.can_publish(post.path, p["channel"])
        p["ledger"] = {"can_publish": ok, "reason": why}
    if a.json:
        r = quality.evaluate(post, _others(b), b)
        print(json.dumps({"post": post.path.as_posix(), "commit": a.commit, "dry_run": True,
                          "quality_decision": r["decision"], "plans": plans},
                         ensure_ascii=False, indent=2))
        return 0
    r = quality.evaluate(post, _others(b), b)
    print(f"게시안(dry-run) {post.path.as_posix()}  commit={a.commit or '(없음: 주소 미생성)'}")
    print(f" 품질 게이트: {r['decision']} {r['total']}/{r['max_total']}" + ("  ← HOLD 면 어느 채널에도 게시하지 않는다" if r["decision"] != "PASS" else ""))
    for p in plans:
        flag = "✓" if p["enabled"] and not p["issues"] and p["ledger"]["can_publish"] else "·"
        print(f" {flag} {p['label']:<10} [{p['delivery']}] 글 {p.get('text_length', '-')}자 · 첨부 {len(p.get('media', []))}개 · {p['ledger']['reason']}")
        for i in p["issues"]:
            print(f"     - {i}")
    return 0


def cmd_status(a, b):
    posts = _others(b)
    chans = list(b["channels"].keys())
    short = {c: c.replace("instagram_", "ig_").replace("_reel", "").replace("youtube_short", "yt").replace("naver_blog", "naver")[:8] for c in chans}
    print(f"{'게시물':<38} {'품질':<10} " + " ".join(f"{short[c]:<8}" for c in chans))
    for p in posts:
        r = quality.evaluate(p, posts, b)
        st = ledger.load(p.path)
        cells = " ".join(f"{st.get(c, {}).get('status', '-'):<8}" for c in chans)
        print(f"{p.path.as_posix():<38} {r['decision'] + ' ' + str(r['total']):<10} {cells}")
    return 0


def cmd_can_publish(a, b):
    ok, why = ledger.can_publish(a.post, a.channel)
    print(("YES " if ok else "NO  ") + why)
    return 0 if ok else 3


def cmd_record(a, b):
    if a.channel not in ch_mod.SPECS:
        print(f"알 수 없는 채널: {a.channel}", file=sys.stderr)
        return 1
    e = ledger.record(a.post, a.channel, a.status, a.url, a.error, a.run_id)
    print(json.dumps(e, ensure_ascii=False))
    return 0


def cmd_usage(a, b):
    budget = providers._pricing().get("monthly_budget_usd")
    st, u = providers.budget_status(budget, a.month)
    print(json.dumps({"budget_usd": budget, "status": st, **u}, ensure_ascii=False, indent=2))
    return 0 if st != "block" else 4


def cmd_media(a, b):
    from . import media
    res = media.check_post(a.post, a.channel)
    bad = 0
    for r in res:
        mark = "FAIL" if r["errors"] else ("WARN" if r["warnings"] else "OK  ")
        print(f"{mark} {r['file']}")
        for e in r["errors"]:
            print("   ✗", e)
        for w in r["warnings"]:
            print("   !", w)
        bad += bool(r["errors"])
    return 1 if bad else 0


def cmd_brands(a, b):
    for x in brand_mod.list_brands():
        print(x)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="engine", description="AI SULAB Media Engine 2.0 (Phase 1)")
    ap.add_argument("--brand", default=brand_mod.DEFAULT_BRAND)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("validate"); p.add_argument("posts", nargs="+"); p.set_defaults(f=cmd_validate)
    p = sp.add_parser("check"); p.add_argument("post"); p.add_argument("--json", action="store_true")
    p.add_argument("--write", action="store_true", help="posts/<폴더>/quality.json 저장"); p.set_defaults(f=cmd_check)
    p = sp.add_parser("plan"); p.add_argument("post"); p.add_argument("--commit"); p.add_argument("--channels")
    p.add_argument("--json", action="store_true"); p.set_defaults(f=cmd_plan)
    p = sp.add_parser("status"); p.set_defaults(f=cmd_status)
    p = sp.add_parser("can-publish"); p.add_argument("post"); p.add_argument("channel"); p.set_defaults(f=cmd_can_publish)
    p = sp.add_parser("record"); p.add_argument("post"); p.add_argument("channel"); p.add_argument("status", choices=ledger.STATUSES)
    p.add_argument("--url"); p.add_argument("--error"); p.add_argument("--run-id"); p.set_defaults(f=cmd_record)
    p = sp.add_parser("usage"); p.add_argument("--month"); p.set_defaults(f=cmd_usage)
    p = sp.add_parser("media"); p.add_argument("post")
    p.add_argument("--channel", default="instagram_carousel", choices=["instagram_carousel", "instagram_reel"]); p.set_defaults(f=cmd_media)
    p = sp.add_parser("brands"); p.set_defaults(f=cmd_brands)
    a = ap.parse_args(argv)
    b = brand_mod.load_brand(a.brand)
    try:
        return a.f(a, b)
    except publishing.PublishingStopped as exc:
        print(str(exc), file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
