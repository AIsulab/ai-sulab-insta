"""content.json → 블로그 글(HTML). 워드프레스·블로그용.

사용법: python3 blog.py posts/<게시물 폴더> <커밋 해시>
결과: posts/<게시물 폴더>/blog.html (본문), 제목은 첫 줄 주석에
슬라이드 이미지는 jsDelivr 공개 주소(커밋 고정)로 넣는다.
"""
import json, sys, html, pathlib, re

REPO = "AIsulab/ai-sulab-insta"

def plain(t):
    """==강조== 표시를 걷어낸다(블로그에는 강조 표시가 그대로 보이면 안 된다)."""
    return re.sub(r"==(.+?)==", r"\1", t or "")

def is_section(s):
    """본문 장: 일반 테마는 type=body, 녹화(recorded) 테마는 role=body."""
    return s.get("type") == "body" or s.get("role") == "body"

def p(text):
    return "".join(f"<p>{html.escape(line)}</p>" for line in text.split("\n") if line.strip())

def build(post_dir, commit):
    post = pathlib.Path(post_dir)
    c = json.loads((post / "content.json").read_text())
    base = f"https://cdn.jsdelivr.net/gh/{REPO}@{commit}/{post.as_posix()}/slides"
    cover = c["slides"][0]
    title = plain(c.get("title") or cover["title"]).replace("\n", " ")
    paras = c["caption_ko"].split("\n\n")
    out = [f'<figure><img src="{base}/01.png" alt="{html.escape(title)}"/></figure>',
           p("\n".join(paras[:2]))]
    for i, s in enumerate(c["slides"][1:], 2):
        if not is_section(s) or not s.get("title"):
            continue
        h = plain(s["title"]).replace("\n", " ")
        out.append(f"<h2>{s['num']}. {html.escape(h)}</h2>")
        out.append(f'<figure><img src="{base}/{i:02d}.png" alt="{html.escape(h)}"/></figure>')
        out.append(p(plain(s.get("body", ""))))
        if s.get("source"):
            out.append(f"<p><small>{html.escape(s['source'])}</small></p>")
    out.append(f"<p><small>{html.escape(c['source'])}</small></p>")
    out.append('<p>매일 쉬운 AI 소식은 인스타그램 <a href="https://www.instagram.com/ai.sulab/">@ai.sulab</a>에서 받아보세요.</p>')
    body = "\n".join(out)
    (post / "blog.html").write_text(f"<!-- {title} -->\n{body}\n")
    return title, body

if __name__ == "__main__":
    t, b = build(sys.argv[1], sys.argv[2])
    print(t); print(len(b), "chars")
