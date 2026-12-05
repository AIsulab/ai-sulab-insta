"""원고(content.json) 하나로 게시에 필요한 파일을 한 번에 만든다.

사용법: python3 build.py posts/<게시물 폴더>
결과: caption.txt, slides/NN.png·NN.mp4(움직이는 캐러셀), reel.mp4(9:16 릴스), reel_cover.jpg
블로그용 blog.html 은 커밋 해시가 필요해서 푸시 후 `python3 blog.py <폴더> <커밋>` 으로 만든다.
"""
import json, sys, pathlib, subprocess

def caption(post):
    c = json.loads((post / "content.json").read_text())
    foot_en = c.get("caption_footer_en", "Editor ・ SULAB\nSource ・ Credited at the bottom of each image\nContent curated by @ai.sulab")
    parts = [c["caption_ko"].rstrip(), c.get("caption_footer", "").rstrip()]
    if c.get("caption_en"):
        parts += ["-", c["caption_en"].rstrip(), foot_en]
    parts.append(c.get("hashtags", ""))
    txt = "\n\n".join(p for p in parts if p)
    assert len(txt) <= 2200, f"캡션이 인스타 한도(2,200자)를 넘어요: {len(txt)}자"
    (post / "caption.txt").write_text(txt + "\n")

def main(d):
    post = pathlib.Path(d)
    content = json.loads((post / "content.json").read_text())
    if content.get("theme", "news") not in ("news", "guide"):
        raise ValueError("이 테마는 build.py에서 지원하지 않습니다. 녹화형은 tools/rec/ 전용 제작 경로를 확인하세요.")
    caption(post)
    subprocess.run([sys.executable, "render.py", str(post), "--video"], check=True)
    subprocess.run([sys.executable, "reel2.py", str(post)], check=True)
    print("ready:", post)

if __name__ == "__main__":
    main(sys.argv[1])
