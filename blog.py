"""content.json → 블로그 글(HTML). 네이버 블로그·워드프레스용.

사용법: python blog.py posts/<게시물 폴더> <커밋 해시>
"""
import html
import json
import pathlib
import sys

REPO = "AIsulab/ai-sulab-insta"


def p(text):
    return "".join(f"<p>{html.escape(line)}</p>" for line in str(text or "").split("\n") if line.strip())


def build(post_dir, commit="main"):
    post = pathlib.Path(post_dir)
    c = json.loads((post / "content.json").read_text(encoding="utf-8"))
    rel = post.as_posix().lstrip("./")
    base = f"https://cdn.jsdelivr.net/gh/{REPO}@{commit}/{rel}/slides"
    cover = c["slides"][0]
    title = cover["title"].replace("\n", " ")
    paras = [x for x in c.get("caption_ko", "").split("\n\n") if x.strip()]
    intro = "\n".join(paras[:2]) if paras else cover.get("subtitle", "")
    out = [
        f'<figure><img src="{base}/01.png" alt="{html.escape(title)}"/></figure>',
        p(intro),
    ]
    for i, s in enumerate(c["slides"][1:], 2):
        if s.get("type") != "body":
            continue
        out.append(f"<h2>{s.get('num', i-1)}. {html.escape(s['title'])}</h2>")
        out.append(f'<figure><img src="{base}/{i:02d}.png" alt="{html.escape(s["title"])}"/></figure>')
        out.append(p(s["body"]))
        if s.get("source"):
            out.append(f"<p><small>{html.escape(s['source'])}</small></p>")
    if c.get("source"):
        out.append(f"<p><small>{html.escape(c['source'])}</small></p>")
    out.append(
        '<p>매일 최신 AI 툴과 실전 워크플로우는 인스타그램 '
        '<a href="https://www.instagram.com/ai.sulab/">@ai.sulab</a>에서 받아보세요.</p>'
    )
    body = "\n".join(out)
    (post / "blog.html").write_text(f"<!-- {title} -->\n{body}\n", encoding="utf-8")
    return title, body


if __name__ == "__main__":
    commit = sys.argv[2] if len(sys.argv) > 2 else "main"
    t, b = build(sys.argv[1], commit)
    print(t)
    print(len(b), "chars")
