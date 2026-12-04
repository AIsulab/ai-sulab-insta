"""AI SULAB v2 트렌드 자동 수집기.

글로벌 AI 공식 블로그·뉴스 RSS 및 Hacker News에서 최신 AI 툴·모델·워크플로우 소재를 수집하고
posts/history.json과 대조해 중복 없는 상위 후보를 반환한다.
"""
import json
import pathlib
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).parent
HISTORY_FILE = ROOT / "posts" / "history.json"

RSS_FEEDS = [
    ("OpenAI", "https://openai.com/news/rss.xml"),
    ("Google AI", "https://blog.google/technology/ai/rss/"),
    ("TechCrunch AI", "https://techcrunch.com/category/artificial-intelligence/feed/"),
    ("Hugging Face", "https://huggingface.co/blog/feed.xml"),
]

HN_API = "https://hn.algolia.com/api/v1/search_by_date?query=Claude+OR+OpenAI+OR+Gemini+OR+MCP+OR+AI+agent&tags=story&numericFilters=points>40&hitsPerPage=15"

HOT_KEYWORDS = [
    "claude", "anthropic", "mcp", "codex", "openai", "gpt", "gemini", "google",
    "agent", "workflow", "automation", "vibe", "cursor", "coding", "video",
    "image", "free", "open source", "open-source", "launch", "release", "update",
    "tool", "prompt", "api", "cli", "browser", "n8n", "make",
]


def load_history():
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"used_urls": [], "used_titles": []}


def save_history(url, title, post_id):
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    h = load_history()
    if url and url not in h["used_urls"]:
        h["used_urls"].append(url)
    if title and title not in h["used_titles"]:
        h["used_titles"].append(title)
    h.setdefault("posts", []).append({
        "id": post_id,
        "title": title,
        "url": url,
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    })
    HISTORY_FILE.write_text(json.dumps(h, ensure_ascii=False, indent=2), encoding="utf-8")


def fetch_url(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": "AI-SULAB-Bot/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def clean_html(text):
    text = re.sub(r"<[^>]+>", " ", str(text or ""))
    return re.sub(r"\s+", " ", text).strip()


def score_item(title, summary):
    blob = f"{title} {summary}".lower()
    score = sum(2 for kw in HOT_KEYWORDS if kw in blob)
    if any(k in blob for k in ("claude", "mcp", "agent", "gemini", "gpt", "codex")):
        score += 4
    return score


def parse_rss(source_name, xml_text):
    items = []
    root = ET.fromstring(xml_text)
    # RSS 2.0
    for el in root.findall(".//item")[:10]:
        title = clean_html(el.findtext("title", ""))
        link = (el.findtext("link") or "").strip()
        desc = clean_html(el.findtext("description", ""))[:300]
        pub = (el.findtext("pubDate") or "").strip()
        if title and link:
            items.append({
                "source": source_name,
                "title": title,
                "url": link,
                "summary": desc,
                "published": pub,
                "score": score_item(title, desc),
            })
    # Atom
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for el in root.findall(".//a:entry", ns)[:10]:
        title = clean_html(el.findtext("a:title", "", ns))
        link_el = el.find("a:link", ns)
        link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
        desc = clean_html(el.findtext("a:summary", "", ns))[:300]
        pub = (el.findtext("a:updated", "", ns) or "").strip()
        if title and link:
            items.append({
                "source": source_name,
                "title": title,
                "url": link,
                "summary": desc,
                "published": pub,
                "score": score_item(title, desc),
            })
    return items


def fetch_hn():
    items = []
    data = json.loads(fetch_url(HN_API))
    for hit in data.get("hits", []):
        title = clean_html(hit.get("title", ""))
        url = (hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}").strip()
        pts = int(hit.get("points") or 0)
        if title:
            items.append({
                "source": f"Hacker News ({pts}pt)",
                "title": title,
                "url": url,
                "summary": f"HN points: {pts}, comments: {hit.get('num_comments', 0)}",
                "published": hit.get("created_at", ""),
                "score": score_item(title, "") + min(10, pts // 50),
            })
    return items


def collect_candidates(limit=10):
    history = load_history()
    used_urls = set(history.get("used_urls", []))
    used_titles = set(history.get("used_titles", []))
    all_items = []

    for name, url in RSS_FEEDS:
        try:
            xml_text = fetch_url(url)
            all_items.extend(parse_rss(name, xml_text))
        except Exception as e:
            print(f"[warn] RSS failed ({name}): {e}")

    try:
        all_items.extend(fetch_hn())
    except Exception as e:
        print(f"[warn] HN failed: {e}")

    seen = set()
    fresh = []
    for it in sorted(all_items, key=lambda x: x["score"], reverse=True):
        if it["url"] in used_urls or it["title"] in used_titles or it["url"] in seen:
            continue
        seen.add(it["url"])
        fresh.append(it)
        if len(fresh) >= limit:
            break
    return fresh


if __name__ == "__main__":
    cands = collect_candidates(10)
    print(json.dumps(cands, ensure_ascii=False, indent=2))
