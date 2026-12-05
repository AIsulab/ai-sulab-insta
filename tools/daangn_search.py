#!/usr/bin/env python3
"""당근마켓 전국 중고거래 검색.

당근 웹(daangn.com) 검색은 내 동네에 묶이지 않고 전국 매물을 섞어 보여주지만,
검색어 하나당 약 55건만 돌려주고 가격·카테고리 필터는 서버에서 적용되지 않습니다.
이 도구는 검색어 여러 개를 차례로 조회해 결과를 합치고(중복 제거),
가격·판매 상태·동네 이름으로 걸러 정렬한 뒤 터미널 표와 HTML/CSV/JSON으로 저장합니다.

사용 예:
  python3 tools/daangn_search.py 아이패드
  python3 tools/daangn_search.py "아이패드 9세대" "아이패드 10세대" --max-price 300000 --only-sale
  python3 tools/daangn_search.py 캠핑의자 --region 해운대 --sort price --html out.html
"""
import argparse
import csv
import html
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE = "https://www.daangn.com"
SEARCH = BASE + "/kr/search/buy-sell/"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
STATUS_KO = {"Ongoing": "판매중", "Reserved": "예약중", "Closed": "거래완료"}


def fetch(keyword, retries=3):
    """검색어 하나의 결과(dict 목록)를 가져온다."""
    url = SEARCH + "?" + urllib.parse.urlencode({"q": keyword}) + "&_data=routes%2F_buy-sell-shell"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                body = r.read()
            if not body:  # 지역명이 섞인 검색어 등은 리다이렉트(204)로 온다
                return []
            return json.loads(body).get("buySellArticles") or []
        except (urllib.error.URLError, json.JSONDecodeError) as e:
            if attempt == retries - 1:
                print(f"  ! '{keyword}' 실패: {e}", file=sys.stderr)
                return []
            time.sleep(2 * (attempt + 1))


def normalize(a, keyword):
    price = a.get("price")
    try:
        price = int(float(price))
    except (TypeError, ValueError):
        price = None
    coords = (a.get("contentCoordinates") or [{}])[0] or {}
    return {
        "title": a.get("title", "").strip(),
        "price": price,
        "status": STATUS_KO.get(a.get("status"), a.get("status") or ""),
        "region": (a.get("region") or {}).get("name", ""),
        "created": a.get("createdAt") or "",
        "boosted": a.get("boostedAt") or "",
        "url": BASE + a.get("href", ""),
        "thumbnail": a.get("thumbnail") or "",
        "content": (a.get("content") or "").strip(),
        "lat": coords.get("latitude"),
        "lng": coords.get("longitude"),
        "keyword": keyword,
    }


def ago(iso):
    if not iso:
        return ""
    try:
        t = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return iso
    s = (datetime.now(timezone.utc) - t).total_seconds()
    if s < 3600:
        return f"{max(1, int(s // 60))}분 전"
    if s < 86400:
        return f"{int(s // 3600)}시간 전"
    return f"{int(s // 86400)}일 전"


def won(p):
    if p is None:
        return "-"
    return "나눔" if p == 0 else f"{p:,}원"


def search(keywords, delay=1.0):
    items = {}
    for i, kw in enumerate(keywords):
        if i:
            time.sleep(delay)  # 서버 부담을 줄이기 위해 요청 사이 간격
        rows = fetch(kw)
        new = 0
        for a in rows:
            it = normalize(a, kw)
            if it["url"] not in items:
                items[it["url"]] = it
                new += 1
        print(f"  '{kw}': {len(rows)}건 (새 매물 {new}건)", file=sys.stderr)
    return list(items.values())


def apply_filters(items, args):
    out = []
    for it in items:
        p = it["price"]
        if args.min_price is not None and (p is None or p < args.min_price):
            continue
        if args.max_price is not None and (p is None or p > args.max_price):
            continue
        if args.only_sale and it["status"] != "판매중":
            continue
        if args.region and not any(r in it["region"] for r in args.region):
            continue
        text = (it["title"] + " " + it["content"]).lower()
        if args.include and not all(w.lower() in text for w in args.include):
            continue
        if args.exclude and any(w.lower() in text for w in args.exclude):
            continue
        out.append(it)
    key = {
        "recent": lambda x: x["boosted"] or x["created"],
        "price": lambda x: (x["price"] is None, x["price"] or 0),
        "price-desc": lambda x: (x["price"] is None, -(x["price"] or 0)),
    }[args.sort]
    out.sort(key=key, reverse=(args.sort == "recent"))
    return out


def print_table(items, limit):
    for it in items[:limit]:
        print(f"{won(it['price']):>12}  {it['status']:<4}  {it['region']:<10}  {ago(it['boosted'] or it['created']):>6}  {it['title'][:40]}")
        print(f"{'':12}  {it['url']}")
    if len(items) > limit:
        print(f"... 외 {len(items) - limit}건 (파일로 저장하면 전부 볼 수 있습니다)")


def write_html(items, path, keywords):
    cards = []
    for it in items:
        cards.append(f"""<a class="card" href="{html.escape(it['url'])}" target="_blank" rel="noopener">
  <img loading="lazy" src="{html.escape(it['thumbnail'])}" alt="">
  <div class="body"><div class="t">{html.escape(it['title'])}</div>
  <div class="p">{won(it['price'])} <span class="s s-{html.escape(it['status'])}">{html.escape(it['status'])}</span></div>
  <div class="m">{html.escape(it['region'])} · {ago(it['boosted'] or it['created'])}</div></div></a>""")
    doc = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>당근 전국검색: {html.escape(', '.join(keywords))}</title>
<style>
body{{font-family:Pretendard,system-ui,sans-serif;margin:0;background:#f6f6f6;color:#222}}
header{{padding:20px 24px;background:#fff;border-bottom:1px solid #eee}}h1{{font-size:20px;margin:0 0 4px}}
header p{{margin:0;color:#777;font-size:14px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px;padding:24px}}
.card{{background:#fff;border-radius:12px;overflow:hidden;text-decoration:none;color:inherit;box-shadow:0 1px 3px #0001}}
.card img{{width:100%;aspect-ratio:1;object-fit:cover;background:#eee;display:block}}
.body{{padding:10px 12px}}.t{{font-size:14px;line-height:1.35;max-height:2.7em;overflow:hidden}}
.p{{font-weight:700;margin-top:6px}}.m{{color:#888;font-size:12px;margin-top:4px}}
.s{{font-size:11px;font-weight:600;padding:2px 6px;border-radius:4px;margin-left:4px;background:#eee}}
.s-예약중{{background:#e6f4ea;color:#1e7d3a}}.s-거래완료{{background:#ddd;color:#666}}
</style></head><body>
<header><h1>당근 전국검색 · {html.escape(', '.join(keywords))}</h1>
<p>{len(items)}건 · {datetime.now().strftime('%Y-%m-%d %H:%M')} 기준 · 카드를 누르면 당근 매물 페이지가 열립니다</p></header>
<div class="grid">{''.join(cards)}</div></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


def write_csv(items, path):
    cols = ["title", "price", "status", "region", "created", "boosted", "url", "keyword", "lat", "lng"]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:  # 엑셀에서 한글이 깨지지 않도록 BOM 포함
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(items)


def main():
    ap = argparse.ArgumentParser(description="당근마켓 전국 중고거래 검색 (여러 검색어 결과를 합쳐 걸러줍니다)")
    ap.add_argument("keywords", nargs="+", help="검색어 (여러 개 가능: 결과를 합쳐 더 많은 매물을 찾습니다)")
    ap.add_argument("--min-price", type=int, help="최저 가격(원)")
    ap.add_argument("--max-price", type=int, help="최고 가격(원)")
    ap.add_argument("--only-sale", action="store_true", help="판매중인 매물만 (예약중·거래완료 제외)")
    ap.add_argument("--region", nargs="+", help="동네 이름에 이 글자가 들어간 매물만 (예: 해운대 송도)")
    ap.add_argument("--include", nargs="+", help="제목·본문에 이 단어가 모두 들어간 매물만")
    ap.add_argument("--exclude", nargs="+", help="제목·본문에 이 단어가 하나라도 있으면 제외 (예: 고장 부품)")
    ap.add_argument("--sort", choices=["recent", "price", "price-desc"], default="recent", help="정렬 (기본: 최신순)")
    ap.add_argument("--limit", type=int, default=30, help="터미널에 보여줄 개수 (기본 30)")
    ap.add_argument("--delay", type=float, default=1.0, help="검색어 사이 대기 초 (기본 1초)")
    ap.add_argument("--html", help="결과를 사진 카드 HTML로 저장할 경로")
    ap.add_argument("--csv", help="결과를 CSV(엑셀용)로 저장할 경로")
    ap.add_argument("--json", help="결과를 JSON으로 저장할 경로")
    args = ap.parse_args()

    print(f"당근 전국검색: {', '.join(args.keywords)}", file=sys.stderr)
    items = apply_filters(search(args.keywords, args.delay), args)
    print(f"조건에 맞는 매물 {len(items)}건\n", file=sys.stderr)
    print_table(items, args.limit)

    if args.html:
        write_html(items, args.html, args.keywords)
        print(f"\nHTML 저장: {args.html}", file=sys.stderr)
    if args.csv:
        write_csv(items, args.csv)
        print(f"CSV 저장: {args.csv}", file=sys.stderr)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=1)
        print(f"JSON 저장: {args.json}", file=sys.stderr)


if __name__ == "__main__":
    main()
