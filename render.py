"""AI SULAB 캐러셀 렌더러: content.json → 1080x1350 PNG 슬라이드.

사용법: python3 render.py posts/<post-id>
"""
import json, sys, html, pathlib
try:
    from playwright.sync_api import sync_playwright
except ImportError:  # unit tests import helpers without playwright installed
    sync_playwright = None

ROOT = pathlib.Path(__file__).parent
FONT_DIR = ROOT / "node_modules/pretendard/dist/web/static/woff2"
ACCENT = "#C6FF3D"   # SULAB 라임
INK = "#0E0E0E"
SPARK = '<svg viewBox="0 0 24 24" style="width:.95em;height:.95em;vertical-align:-.12em;margin-right:.45em"><path d="M12 0 L14.2 9.8 L24 12 L14.2 14.2 L12 24 L9.8 14.2 L0 12 L9.8 9.8 Z" fill="#C6FF3D"/></svg>'
PAPER = "#F2F0EA"

def esc(t):
    return html.escape(str(t or "")).replace("\n", "<br>")

_FONT_URI = FONT_DIR.resolve().as_uri() if FONT_DIR.exists() else ""
FONTS = "".join(
    f"@font-face{{font-family:P;src:url('{_FONT_URI}/Pretendard-{n}.woff2');font-weight:{w}}}"
    for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800), ("Black", 900)]
) if _FONT_URI else ""

BASE_CSS = FONTS + f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;font-family:P,sans-serif;background:{INK};color:#fff;overflow:hidden;
  word-break:keep-all;-webkit-font-smoothing:antialiased}}
.brand{{font-weight:800;letter-spacing:.18em;font-size:24px}}
.brand b{{color:{ACCENT}}}
.page{{font-weight:600;font-size:22px;letter-spacing:.08em;padding:8px 18px;border-radius:40px}}
.visual{{position:absolute;left:0;top:0;width:1080px;height:740px;background:{PAPER};overflow:hidden;color:{INK}}}
.visual .grid{{position:absolute;inset:0;background-image:linear-gradient(#0000000d 1px,transparent 1px),linear-gradient(90deg,#0000000d 1px,transparent 1px);background-size:54px 54px}}
.top{{position:absolute;left:64px;right:64px;top:52px;display:flex;justify-content:space-between;align-items:center;z-index:5}}
.panel{{position:absolute;left:0;top:740px;width:1080px;height:610px;padding:56px 72px}}
.num{{display:inline-flex;width:58px;height:58px;border-radius:50%;border:3px solid #fff;color:#fff;font-weight:800;font-size:28px;align-items:center;justify-content:center}}
.title{{font-weight:800;font-size:64px;line-height:1.22;letter-spacing:-.025em;margin-top:26px}}
.body{{font-weight:500;font-size:31px;line-height:1.62;color:#D6D6D6;margin-top:26px;letter-spacing:-.01em}}
.foot{{position:absolute;left:72px;right:72px;bottom:52px;display:flex;justify-content:space-between;align-items:center;font-size:21px;color:#8A8A8A;font-weight:500}}
.card{{position:absolute;background:#fff;border-radius:28px;box-shadow:0 24px 60px #0000001f}}
.pill{{display:inline-block;padding:10px 22px;border-radius:40px;font-weight:700;font-size:24px}}
""" + """
@keyframes up{from{opacity:0;translate:0 44px}to{opacity:1;translate:0 0}}
@keyframes pop{0%{opacity:0;scale:.82}70%{opacity:1;scale:1.04}100%{opacity:1;scale:1}}
@keyframes float{0%,100%{translate:0 0}50%{translate:0 -12px}}
@keyframes fill{from{width:0}}
@keyframes pulse{0%,100%{scale:1}50%{scale:1.08}}
.visual>*:not(.grid){animation:pop .7s cubic-bezier(.2,.8,.2,1) both,float 3.2s ease-in-out 1.4s infinite}
.visual>*:nth-child(2){animation-delay:.05s,1.4s}.visual>*:nth-child(3){animation-delay:.3s,1.9s}
.visual>*:nth-child(4){animation-delay:.55s,2.4s}.visual>*:nth-child(5){animation-delay:.8s,2.9s}
.visual>*:nth-child(6){animation-delay:1s,3.2s}
.panel>*{animation:up .7s cubic-bezier(.2,.8,.2,1) both}
.panel>*:nth-child(1){animation-delay:.35s}.panel>*:nth-child(2){animation-delay:.55s}.panel>*:nth-child(3){animation-delay:.8s}
.foot{animation:up .7s 1.1s both}
.seq{animation:up .6s cubic-bezier(.2,.8,.2,1) both}
.bar{animation:fill 1.6s cubic-bezier(.2,.8,.2,1) .7s both}
.cv{animation:pop .8s cubic-bezier(.2,.8,.2,1) both,float 3.4s ease-in-out infinite}
.cvt{animation:up .8s cubic-bezier(.2,.8,.2,1) both}
.kw{display:inline-block;animation:pulse 1.2s ease-in-out 1.6s infinite}
@keyframes nudge{0%,100%{translate:0 0}50%{translate:10px 0}}
.swipe{display:inline-flex;align-items:center;gap:10px;font-weight:800;border-radius:40px}
.swipe i{font-style:normal;display:inline-block;animation:nudge 1s ease-in-out infinite}
"""

# ---------- 상단 비주얼 (CSS/SVG 일러스트) ----------
def v_intro():
    chips = [("에이닷올", "SKT", "#E9F7C9"), ("톡톡박사", "카카오", "#FFF1C2"), ("이음큐브", "KT", "#DCEBFF")]
    cs = "".join(
        f'<div class="card" style="left:{110+i*300}px;top:{300+(i%2)*40}px;width:260px;height:250px;padding:34px;transform:rotate({(-4,3,-2)[i]}deg)">'
        f'<div class="pill" style="background:{c};font-size:22px">{co}</div>'
        f'<div style="font-weight:800;font-size:44px;margin-top:40px;letter-spacing:-.02em">{n}</div></div>'
        for i, (n, co, c) in enumerate(chips))
    return f"""<div class="grid"></div>
    <div style="position:absolute;left:0;right:0;top:150px;text-align:center;font-weight:900;font-size:96px;letter-spacing:-.04em">모두의 <span style="background:{ACCENT};padding:0 18px;border-radius:18px">AI</span></div>
    {cs}"""

def v_phone():
    return f"""<div class="grid"></div>
    <div style="position:absolute;left:330px;top:120px;width:420px;height:640px;border-radius:64px;background:{INK};padding:18px">
      <div style="width:100%;height:100%;border-radius:48px;background:#fff;padding:90px 34px 0">
        <div style="font-weight:700;font-size:22px;color:#888;text-align:center;margin-bottom:34px">문자 메시지</div>
        <div class="seq" style="animation-delay:.9s;margin-left:auto;width:fit-content;max-width:300px;background:#E9E9EE;color:{INK};font-size:27px;font-weight:600;padding:18px 24px;border-radius:26px 26px 6px 26px">내일 서울 날씨 어때?</div>
        <div class="seq" style="animation-delay:1.6s;margin-top:22px;width:fit-content;max-width:310px;background:{ACCENT};color:{INK};font-size:27px;font-weight:600;padding:18px 24px;border-radius:26px 26px 26px 6px">맑고 최저 -3도예요.<br>따뜻하게 입으세요!</div>
      </div></div>
    <div class="card" style="left:110px;top:430px;padding:22px 30px;font-weight:800;font-size:30px;transform:rotate(-5deg)">📞 전화로도</div>
    <div class="card" style="left:790px;top:250px;padding:22px 30px;font-weight:800;font-size:30px;transform:rotate(5deg)">💬 문자로도</div>"""

def v_chat():
    return f"""<div class="grid"></div>
    <div class="card" style="left:200px;top:140px;width:680px;height:520px;padding:40px;background:#BACEE0">
      <div class="seq" style="animation-delay:.6s;display:flex;gap:18px;align-items:flex-start">
        <div style="width:78px;height:78px;border-radius:28px;background:#fff;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:900">복</div>
        <div><div style="font-weight:700;font-size:22px;color:#3c4a57">복심이</div>
        <div style="margin-top:8px;background:#fff;font-size:27px;font-weight:600;padding:18px 24px;border-radius:6px 24px 24px 24px;max-width:430px">무엇이든 물어보세요!<br>신청까지 도와드릴게요.</div></div></div>
      <div class="seq" style="animation-delay:1.3s;margin:26px 0 0 auto;width:fit-content;background:#FFE14D;font-size:27px;font-weight:600;padding:18px 24px;border-radius:24px 6px 24px 24px">이번 달 받을 수 있는 지원금 있어?</div>
      <div class="seq" style="animation-delay:1.9s;display:flex;gap:12px;margin-top:30px">
        <div class="pill" style="background:#fff;font-size:22px">묻고</div>
        <div class="pill" style="background:#fff;font-size:22px">챙기고</div>
        <div class="pill" style="background:{INK};color:{ACCENT};font-size:22px">신청까지</div></div>
    </div>"""

def v_tv():
    tiles = [("🏠", "부동산"), ("🛒", "쇼핑"), ("📅", "생활")]
    ts = "".join(f'<div class="seq" style="animation-delay:{.8+k*.25}s;flex:1;background:#ffffff14;border-radius:22px;padding:30px 26px"><div style="font-size:52px">{e}</div><div style="font-weight:700;font-size:30px;margin-top:16px;color:#fff">{t}</div></div>' for k, (e, t) in enumerate(tiles))
    return f"""<div class="grid"></div>
    <div style="position:absolute;left:150px;top:140px;width:780px;height:450px;border-radius:30px;background:{INK};padding:22px">
      <div style="width:100%;height:100%;border-radius:16px;background:linear-gradient(135deg,#1c2a44,#0f1626);padding:44px">
        <div style="color:#fff;font-weight:800;font-size:34px">무엇을 도와드릴까요?</div>
        <div style="display:flex;gap:20px;margin-top:36px">{ts}</div></div></div>
    <div style="position:absolute;left:470px;top:590px;width:140px;height:40px;background:{INK};border-radius:0 0 12px 12px"></div>
    <div style="position:absolute;left:400px;top:628px;width:280px;height:14px;background:{INK};border-radius:8px"></div>"""

def v_train():
    return f"""<div class="grid"></div>
    <div class="card" style="left:110px;top:160px;width:520px;padding:30px 34px;background:{INK};color:#fff;transform:rotate(-3deg)">
      <div style="font-size:24px;color:{ACCENT};font-weight:700">🎙️ 말로 요청</div>
      <div style="font-size:30px;font-weight:700;margin-top:14px;line-height:1.45">"내일 오전 서울에서 부산 가는<br>KTX 두 자리 찾아줘"</div></div>
    <div class="card" style="left:470px;top:370px;width:500px;height:250px;padding:34px 40px;transform:rotate(3deg)">
      <div style="display:flex;justify-content:space-between;font-weight:700;font-size:22px;color:#888"><span>승차권</span><span>KTX · 2석</span></div>
      <div style="display:flex;align-items:center;gap:24px;margin-top:26px;font-weight:900;font-size:56px;letter-spacing:-.03em">서울<span style="font-size:36px;color:#aaa">→</span>부산</div>
      <div style="display:flex;gap:10px;margin-top:24px">{''.join(f'<div class="pill" style="background:{PAPER};font-size:20px">{s}</div>' for s in ['조회','예약','결제','발권'])}</div></div>"""

def v_gauge():
    return f"""<div class="grid"></div>
    <div class="card" style="left:150px;top:150px;width:780px;height:460px;padding:50px 56px">
      <div style="font-weight:700;font-size:26px;color:#777">해외 유료 생성형 AI 대비 (정부 평가)</div>
      <div style="display:flex;align-items:baseline;gap:10px;margin-top:10px"><span style="font-weight:900;font-size:130px;letter-spacing:-.05em">90%</span><span style="font-weight:800;font-size:40px">이상</span></div>
      <div style="height:34px;border-radius:20px;background:#ECECEC;margin-top:10px;overflow:hidden"><div class="bar" style="width:90%;height:100%;background:{INK};border-radius:20px"></div></div>
      <div style="display:flex;gap:12px;margin-top:34px">
        <div class="pill" style="background:{ACCENT};font-size:22px">과기정통부 평가</div>
        <div class="pill" style="background:#FFE3DE;color:#B4321E;font-size:22px">복잡한 추론은 아직 격차</div></div></div>"""

VISUALS = {"intro": v_intro, "phone": v_phone, "chat": v_chat, "tv": v_tv, "train": v_train, "gauge": v_gauge}

# ---------- 슬라이드 타입 ----------
def cover(s, c, i, n):
    if s.get("image"):
        bg = f'<img class="cv" style="animation-delay:0s,0s;position:absolute;inset:0;width:100%;height:100%;object-fit:cover" src="file://{s["image"]}">'
    else:
        cards = [("에이닷올", "📞 전화·문자"), ("톡톡박사", "💬 카카오톡"), ("이음큐브", "📺 TV")]
        bg = '<div style="position:absolute;inset:0;background:radial-gradient(900px 700px at 50% 32%,#2b3a12,#0E0E0E 72%)"></div>' + "".join(
            f'<div class="cv" style="animation-delay:{.1+k*.2}s,{1.2+k*.4}s;position:absolute;left:{90+k*305}px;top:{230+(1-abs(k-1))*-40}px;width:285px;height:300px;border-radius:30px;'
            f'background:{["#1E1E1E","#262626","#1E1E1E"][k]};border:2px solid #ffffff1a;padding:34px;transform:rotate({(-6,0,6)[k]}deg)">'
            f'<div style="font-size:24px;color:#9a9a9a;font-weight:600">{sub}</div>'
            f'<div style="font-weight:800;font-size:44px;margin-top:22px">{nm}</div></div>'
            for k, (nm, sub) in enumerate(cards)) + f'<div class="cv" style="animation-delay:.8s,2.2s;position:absolute;left:50%;top:470px;transform:translateX(-50%);background:{ACCENT};color:{INK};font-weight:900;font-size:110px;letter-spacing:-.04em;padding:4px 42px;border-radius:32px">12.15</div>'
    return f"""{bg}
    <div style="position:absolute;left:0;right:0;bottom:0;height:720px;background:linear-gradient(transparent,#000000e6 55%)"></div>
    <div style="position:absolute;left:0;right:0;top:56px;text-align:center" class="brand">{SPARK}<b>AI</b> SULAB</div>
    <div class="cvt" style="animation-delay:1.1s;position:absolute;left:72px;right:72px;bottom:120px">
      <div class="pill" style="border:2px solid #ffffffaa;color:#fff;font-size:24px;font-weight:600">{esc(c['category'])}</div>
      <div style="font-weight:900;font-size:96px;line-height:1.15;letter-spacing:-.04em;margin-top:30px">{esc(s['title'])}</div></div>
    <div class="foot" style="bottom:56px"><span>{esc(c['source'])}</span><span class="swipe" style="background:{ACCENT};color:{INK};font-size:28px;padding:14px 26px">옆으로 넘기기 <i>→</i></span></div>"""

def body(s, c, i, n):
    swipe = f'<div class="swipe" style="position:absolute;right:40px;top:40px;z-index:6;background:#0E0E0Ecc;color:#fff;font-size:24px;padding:12px 22px">{i:02d} / {n:02d} · 넘기기 <i style="color:{ACCENT}">→</i></div>' if i < n else ''
    return f"""{swipe}
    <div class="visual">{('<img src="file://'+str(s['image'])+'" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">') if s.get('image') else VISUALS[s['visual']]()}{'' if s['visual'] in ('intro','gauge') else '''<div style="position:absolute;right:40px;bottom:24px;font-size:18px;font-weight:600;color:#00000066">예시 이미지</div>'''}</div>
    <div class="panel"><div class="num">{s['num']}</div>
      <div class="title">{esc(s['title'])}</div>
      <div class="body">{esc(s['body'])}</div></div>
    <div class="foot"><span>{esc(s.get('source', c['source']))}</span><span class="brand" style="font-size:20px;color:#fff">{SPARK}AI SULAB</span></div>"""

def cta(s, c, i, n):
    COMMENT_BOX = (f"""<div class="cvt" style="animation-delay:.8s;position:absolute;left:72px;right:72px;top:860px;background:#1B1B1B;border:2px solid #ffffff1f;border-radius:30px;padding:34px 40px;display:flex;align-items:center;gap:24px">
      <div style="width:70px;height:70px;border-radius:50%;background:#333"></div>
      <div style="flex:1;font-size:34px;font-weight:600;color:#888">댓글 달기… <span class="kw" style="color:#fff;background:{ACCENT}22;border:2px solid {ACCENT};border-radius:12px;padding:2px 16px;color:{ACCENT};font-weight:800">{esc(c['dm_keyword'])}</span></div>
      <div class="pill" style="background:{ACCENT};color:{INK}">게시</div></div>""") if c.get("dm_keyword") else ""
    return f"""
    <div style="position:absolute;left:0;right:0;top:56px;text-align:center" class="brand">{SPARK}<b>AI</b> SULAB</div>
    <div class="cvt" style="animation-delay:.2s;position:absolute;left:72px;right:72px;top:220px">
      <div style="font-weight:900;font-size:104px;line-height:1.15;letter-spacing:-.04em">{esc(s['title'])}</div>
      <div style="font-weight:600;font-size:36px;line-height:1.6;color:#BDBDBD;margin-top:44px">{esc(s['body'])}</div></div>
    {COMMENT_BOX}
    <div class="cvt" style="animation-delay:1.2s;position:absolute;left:72px;top:{1050 if c.get("dm_keyword") else 720}px;display:flex;gap:16px">
      <div class="pill" style="background:#ffffff14;color:#fff">📌 저장</div><div class="pill" style="background:#ffffff14;color:#fff">↗ 공유</div><div class="pill" style="background:#ffffff14;color:#fff">+ 팔로우 @ai.sulab</div></div>
    <div class="foot"><span>Content curated by @ai.sulab</span><span class="brand" style="font-size:20px;color:#666">{SPARK}AI SULAB</span></div>"""

TYPES = {"cover": cover, "body": body, "cta": cta}

def render_video(pg, hp, mp4, seconds=9, fps=30, start=0.0):
    import subprocess, tempfile
    pg.goto(hp.resolve().as_uri()); pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(200)
    with tempfile.TemporaryDirectory() as td:
        for f in range(int(round(seconds * fps))):
            t = (start + f / fps) * 1000
            pg.evaluate(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={t}}})")
            pg.screenshot(path=f"{td}/{f:04d}.jpg", type="jpeg", quality=92)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{td}/%04d.jpg",
                        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                        "-vf", "scale=in_range=full:out_range=limited,format=yuv420p",
                        "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p", "-color_range", "tv", "-b:v", "3M", "-maxrate", "3.5M", "-bufsize", "7M", "-g", "60", "-x264-params", "open-gop=0:scenecut=0", "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
                        "-movflags", "+faststart", str(mp4)], check=True)


def launch_browser(p):
    for kwargs in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
        try:
            return p.chromium.launch(**kwargs)
        except Exception:
            continue
    return p.chromium.launch()


def _use_guide_engine(c):
    theme = str(c.get("theme", "")).strip().lower()
    if theme in ("guide", "editorial", "blueprint", "clean", "studio", "midnight", "light"):
        return True
    if c.get("palette"):
        return True
    return False


def main(post_dir, video=None, cover_video_only=None):
    post_dir = pathlib.Path(post_dir)
    c = json.loads((post_dir / "content.json").read_text(encoding="utf-8"))
    c["_post_dir"] = str(post_dir.resolve())
    out = post_dir / "slides"; out.mkdir(exist_ok=True)
    n = len(c["slides"])
    do_video = VIDEO if video is None else video
    cover_only = COVER_VIDEO_ONLY if cover_video_only is None else cover_video_only
    css, types = BASE_CSS, TYPES
    use_guide = _use_guide_engine(c)
    if use_guide:
        import guide
        css, types = guide.CSS, guide.TYPES
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(c["slides"], 1):
            doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{types[s['type']](s, c, i, n)}</body></html>"
            hp = out / f"{i:02d}.html"; hp.write_text(doc, encoding="utf-8")
            pg.goto(hp.resolve().as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
            pg.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=5500})")
            pg.screenshot(path=str(out / f"{i:02d}.png"))
            if do_video and (not cover_only or i == 1):
                is_cover = s.get("type") == "cover"
                # 표지는 첫 프레임부터 제목이 보이도록(레거시 테마는 1.2s 시작, 멀티 테마는 0.0s부터 완성 고정)
                vid_sec = 5.5 if is_cover else 9.0
                vid_start = 0.0 if (use_guide or not is_cover) else 1.2
                render_video(pg, hp, out / f"{i:02d}.mp4", seconds=vid_sec, start=vid_start)
            print("rendered", i)
        b.close()

VIDEO = "--video" in sys.argv
COVER_VIDEO_ONLY = "--cover-video-only" in sys.argv

if __name__ == "__main__":
    main(sys.argv[1])
