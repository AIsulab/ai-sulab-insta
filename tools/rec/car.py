"""녹화 영상 + 디자인 레이어로 캐러셀 영상 슬라이드를 만든다 (1080x1350)."""
import sys, re, pathlib, subprocess, json
sys.path.insert(0, "ai-sulab-insta")
from render import FONTS, ACCENT, INK, SPARK, esc
from playwright.sync_api import sync_playwright
R = pathlib.Path("rec"); OUT = R / "car"; OUT.mkdir(exist_ok=True)
def hl(t, col=ACCENT):
    return re.sub(r"==(.+?)==", rf'<span style="background:linear-gradient(transparent 55%,{col} 55%,{col} 92%,transparent 92%)">\1</span>', esc(t))
HEAD = f"<!doctype html><html><head><meta charset='utf-8'><style>{FONTS}*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1350px;font-family:P,sans-serif;background:transparent;color:{INK};position:relative;overflow:hidden}}</style></head><body>"
def body_layer(num, n, title, lines, src):
    body = "".join(f'<div style="{"color:#1B6B00;font-weight:700" if k==0 else ""}">{hl(l)}</div>' for k, l in enumerate(lines))
    return HEAD + f"""<div style="position:absolute;left:0;top:784px;right:0;bottom:0;background:#fff"></div>
    <div style="position:absolute;left:64px;top:812px;width:58px;height:58px;border-radius:50%;background:{INK};color:{ACCENT};font-weight:900;font-size:32px;display:flex;align-items:center;justify-content:center">{num}</div>
    <div style="position:absolute;right:64px;top:830px;font-size:21px;color:#9a9a9a;font-weight:500">{esc(src)}</div>
    <div style="position:absolute;left:64px;right:64px;top:892px">
      <div style="font-weight:900;font-size:56px;line-height:1.24;letter-spacing:-.035em">{hl(title).replace(chr(10),'<br>')}</div>
      <div style="margin-top:28px;font-size:31px;line-height:1.62;font-weight:500;color:#2b2b2b;letter-spacing:-.02em">{body}</div></div>
    <div style="position:absolute;left:0;right:0;bottom:26px;text-align:center;font-size:20px;font-weight:800;letter-spacing:.2em;color:#b5b5b5">{SPARK}AI SULAB</div></body></html>"""
def cover_layer(chip, title, sub, src):
    return HEAD + f"""<div style="position:absolute;inset:0;border-radius:0;box-shadow:inset 0 0 0 0 #000"></div>
    <div style="position:absolute;left:90px;top:150px;width:900px;height:654px;border-radius:36px;box-shadow:0 0 0 2000px #0E0E0E,0 0 0 2003px #ffffff22"></div>
    <div style="position:absolute;left:0;right:0;top:58px;text-align:center;color:#fff;font-weight:800;font-size:26px;letter-spacing:.2em">{SPARK}<b>AI</b> SULAB</div>
    <div style="position:absolute;left:72px;right:72px;top:860px;color:#fff">
      <div style="display:inline-block;border:2px solid #ffffff55;border-radius:30px;padding:8px 22px;font-weight:700;font-size:26px">{esc(chip)}</div>
      <div style="font-weight:900;font-size:88px;line-height:1.16;letter-spacing:-.045em;margin-top:26px">{hl(title, '#7FA61C').replace(chr(10),'<br>')}</div>
      <div style="font-weight:600;font-size:32px;color:#cfcfcf;margin-top:24px">{esc(sub)}</div>
      <div style="font-size:21px;color:#8a8a8a;margin-top:18px">{esc(src)}</div></div>
    <div style="position:absolute;right:72px;bottom:56px;background:{ACCENT};color:{INK};font-weight:800;font-size:26px;padding:12px 24px;border-radius:40px">옆으로 넘기기 →</div></body></html>"""
def cta_layer(title, lines):
    return HEAD.replace("background:transparent", "background:#0E0E0E") + f"""
    <div style="position:absolute;inset:0;background:radial-gradient(900px 800px at 50% 85%,#24310f,#0E0E0E 70%)"></div>
    <div style="position:absolute;left:0;right:0;top:58px;text-align:center;color:#fff;font-weight:800;font-size:26px;letter-spacing:.2em">{SPARK}<b>AI</b> SULAB</div>
    <div style="position:absolute;left:72px;right:72px;top:250px;color:#fff">
      <div style="font-weight:900;font-size:92px;line-height:1.16;letter-spacing:-.045em">{hl(title, '#7FA61C').replace(chr(10),'<br>')}</div>
      <div style="font-weight:600;font-size:36px;line-height:1.7;color:#cfcfcf;margin-top:44px">{'<br>'.join(esc(l) for l in lines)}</div>
      <div style="display:flex;gap:16px;margin-top:56px">{''.join(f'<div style="background:#ffffff18;border-radius:40px;padding:14px 26px;font-weight:700;font-size:28px">{t}</div>' for t in ['📌 저장','↗ 공유','+ 팔로우 @ai.sulab'])}</div></div>
    <div style="position:absolute;left:72px;bottom:44px;font-size:22px;color:#777">Content curated by @ai.sulab</div></body></html>"""
def png(html, out, transparent=True):
    hp = out.with_suffix(".html"); hp.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width":1080,"height":1350})
        pg.goto(hp.resolve().as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        pg.screenshot(path=str(out), omit_background=transparent); b.close()
def ff(*a): subprocess.run(["ffmpeg","-y","-loglevel","error",*a], check=True)
def compose(layer, clip, box, out, bg="#0E0E0E"):
    x, y, w, h = box
    ff("-i", str(clip), "-loop", "1", "-i", str(layer), "-filter_complex",
       f"color=c={bg}:s=1080x1350:r=30[bg];[0:v]scale={w}:{h}:flags=lanczos,setsar=1[v];[bg][v]overlay={x}:{y}:shortest=1[a];[a][1:v]overlay=0:0:shortest=1,format=yuv420p",
       "-r", "30", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-an", str(out))
def clip(src, out, segs, blur=None):
    """segs: [(start, end, speed)] -> 이어 붙인 클립. blur: (x,y,w,h,t0) 이름 가림"""
    parts = []
    for k, (s, e, sp) in enumerate(segs):
        parts.append(f"[0:v]trim={s}:{e},setpts=(PTS-STARTPTS)/{sp}[s{k}]")
    fc = ";".join(parts) + ";" + "".join(f"[s{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0,fps=30[c]"
    last = "[c]"
    if blur:
        bx, by, bw, bh, t0 = blur
        fc += f";[c]split[c1][c2];[c2]crop={bw}:{bh}:{bx}:{by},boxblur=12[bl];[c1][bl]overlay={bx}:{by}:enable='gte(t,{t0})'[cb]"; last = "[cb]"
    ff("-i", str(src), "-filter_complex", fc, "-map", last, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out))

def igfix(path):
    """인스타 캐러셀 업로드 규격: 무음 48kHz AAC 트랙, yuv420p(tv 범위), 3Mbps, closed GOP. 이게 없으면 'Media upload has failed with error code 0'."""
    tmp = pathlib.Path(path).with_suffix(".ig.mp4")
    ff("-i", str(path), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-shortest",
       "-vf", "scale=in_range=auto:out_range=tv,format=yuv420p", "-color_range", "tv", "-c:v", "libx264", "-profile:v", "high", "-level", "4.0",
       "-b:v", "3M", "-maxrate", "3M", "-bufsize", "6M", "-g", "60", "-x264-params", "open-gop=0", "-r", "30",
       "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", str(tmp))
    tmp.replace(path)
