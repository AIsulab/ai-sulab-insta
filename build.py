"""원고(content.json) 하나로 게시에 필요한 파일을 한 번에 만든다.

사용법: python3 build.py posts/<게시물 폴더>
결과: caption.txt, slides/NN.png·NN.mp4(움직이는 캐러셀)·NN.jpg(이미지 캐러셀 대체용), reel.mp4(9:16 릴스), reel_cover.jpg
블로그용 blog.html 은 커밋 해시가 필요해서 푸시 후 `python3 blog.py <폴더> <커밋>` 으로 만든다.
"""
import json, sys, pathlib, subprocess

def caption(post):
    c = json.loads((post / "content.json").read_text(encoding="utf-8"))
    foot_en = c.get("caption_footer_en", "Editor ・ SULAB\nSource ・ Credited at the bottom of each image\nContent curated by @ai.sulab")
    parts = [c["caption_ko"].rstrip(), c.get("caption_footer", "").rstrip()]
    if c.get("caption_en"):
        parts += ["-", c["caption_en"].rstrip(), foot_en]
    parts.append(c.get("hashtags", ""))
    txt = "\n\n".join(p for p in parts if p)
    assert len(txt) <= 2200, f"캡션이 인스타 한도(2,200자)를 넘어요: {len(txt)}자"
    (post / "caption.txt").write_text(txt + "\n", encoding="utf-8")

def jpegs(post):
    """slides/NN.png → NN.jpg. 영상 캐러셀이 인스타에서 실패할 때 쓰는 이미지 캐러셀용(인스타는 JPEG만 받는다)."""
    from PIL import Image
    for png in sorted((post / "slides").glob("[0-9][0-9].png")):
        jpg = png.with_suffix(".jpg")
        Image.open(png).convert("RGB").save(jpg, "JPEG", quality=92, optimize=True)
        assert jpg.stat().st_size < 8 * 1024 * 1024, f"{jpg} 가 인스타 사진 한도(8MB)를 넘어요"

def main(d):
    post = pathlib.Path(d)
    caption(post)
    subprocess.run([sys.executable, "render.py", str(post), "--video"], check=True)
    subprocess.run([sys.executable, "reel2.py", str(post)], check=True)
    jpegs(post)
    print("ready:", post)

if __name__ == "__main__":
    main(sys.argv[1])
