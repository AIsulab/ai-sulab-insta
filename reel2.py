"""AI SULAB 릴스 렌더러 v2: content.json → 9:16(1080x1920) 전용 릴스 영상.

캐러셀을 붙여 넣는 방식(reel.py)이 아니라 세로 화면 전용으로 장면을 다시 짠다.
- 첫 장면: 큰 훅 문장 + 비주얼 (첫 프레임부터 내용이 보이게)
- 본문 장면: 위 비주얼 / 아래 큰 제목·설명, 상단 진행 막대
- 장면 전환: 부드러운 밀기 전환 + 효과음, 배경음 자동 생성(저작권 없음)
- 인스타 UI 안전 영역(위 230px, 아래 380px, 오른쪽 버튼 줄)을 피해서 배치

사용법: python3 reel2.py posts/<게시물 폴더>
결과: posts/<게시물 폴더>/reel.mp4 (+ reel_cover.jpg)
"""
import json, sys, pathlib, subprocess, tempfile, wave, re
import numpy as np
from playwright.sync_api import sync_playwright
import render as R
import guide as G

W, H, FPS = 1080, 1920, 30
XF = 0.4  # 전환 길이(초)
INK, ACCENT, PAPER, SPARK, esc = R.INK, R.ACCENT, R.PAPER, R.SPARK, R.esc

def _guide_css():
    css = G.CSS.split("*{margin:0;padding:0;box-sizing:border-box}",1)[1]
    css = re.sub(r"body\{[^}]*\}", "", css, count=1)
    return css.replace(".txt{", ".gtxt{").replace(".foot{", ".gfoot{").replace(".brand{", ".gbrand{").replace(".pill{", ".gpill{")

CSS = R.BASE_CSS.replace("width:1080px;height:1350px", f"width:{W}px;height:{H}px") + f"""
.prog{{position:absolute;left:56px;right:56px;top:176px;display:flex;gap:8px;z-index:9}}
.prog span{{flex:1;height:7px;border-radius:4px;background:#ffffff33;overflow:hidden}}
.prog span i{{display:block;height:100%;background:{ACCENT}}}
@keyframes grow{{from{{width:0}}to{{width:100%}}}}
.hdr{{position:absolute;left:60px;right:60px;top:210px;display:flex;justify-content:space-between;align-items:center;z-index:9}}
.cat{{font-weight:700;font-size:26px;color:#cfcfcf;border:2px solid #ffffff40;border-radius:40px;padding:8px 22px}}
.vbox{{position:absolute;left:44px;top:290px;width:992px;height:680px;border-radius:44px;overflow:hidden;background:{PAPER};color:{INK}}}
.vbox .visual{{top:0;left:0;transform:scale(.9185);transform-origin:0 0;border-radius:0}}
.txt{{position:absolute;left:72px;right:150px;top:1020px}}
.step{{display:inline-flex;align-items:center;gap:12px;font-weight:800;font-size:30px;color:{INK};background:{ACCENT};border-radius:40px;padding:8px 22px}}
.t1{{font-weight:900;font-size:84px;line-height:1.15;letter-spacing:-.035em;margin-top:28px}}
.b1{{font-weight:500;font-size:39px;line-height:1.55;color:#D9D9D9;margin-top:26px;letter-spacing:-.015em}}
.src{{font-size:24px;color:#8a8a8a;font-weight:500;margin-top:30px}}
.u{{animation:up .6s cubic-bezier(.2,.8,.2,1) both}}
.hl{{color:{INK};background:{ACCENT};padding:0 14px;border-radius:14px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
@keyframes zoomin{{from{{scale:1.12}}to{{scale:1}}}}
@keyframes wipe{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
.wipe{{animation:wipe .55s cubic-bezier(.7,0,.2,1) both}}
@keyframes beat{{0%,100%{{scale:1}}50%{{scale:1.06}}}}
""" + _guide_css()

def prog(i, n, dur):
    segs = "".join(
        f'<span><i style="width:100%"></i></span>' if k < i else
        (f'<span><i style="animation:grow {dur}s linear both"></i></span>' if k == i else '<span></span>')
        for k in range(n))
    return f'<div class="prog">{segs}</div>'

def hdr(c):
    return f'<div class="hdr"><div class="brand" style="font-size:28px">{SPARK}<b>AI</b> SULAB</div><div class="cat">{esc(c["category"])}</div></div>'

def one_line(t):
    return esc(t.replace("\n", " "))

def scene_hook(s, c, i, n, dur):
    cards = [("에이닷올", "📞 전화·문자"), ("톡톡박사", "💬 카카오톡"), ("이음큐브", "📺 TV")]
    cs = "".join(
        f'<div class="cv" style="animation-delay:{k*.08}s,{1+k*.3}s;position:absolute;left:{70+k*320}px;top:{330+(1-abs(k-1))*-50}px;width:300px;height:320px;border-radius:34px;'
        f'background:{["#1E1E1E","#272727","#1E1E1E"][k]};border:2px solid #ffffff1f;padding:36px;transform:rotate({(-6,0,6)[k]}deg)">'
        f'<div style="font-size:26px;color:#9a9a9a;font-weight:600">{sub}</div><div style="font-weight:800;font-size:48px;margin-top:24px">{nm}</div></div>'
        for k, (nm, sub) in enumerate(cards))
    t1, t2 = s["title"].split("\n", 1)
    t2 = esc(t2).replace("무료", '<span class="hl">무료</span>')
    return f"""<div style="position:absolute;inset:0;background:radial-gradient(1000px 900px at 50% 30%,#33461a,#0E0E0E 70%);animation:zoomin {dur}s linear both"></div>
    {prog(i, n, dur)}{hdr(c)}{cs}
    <div class="cv" style="animation-delay:.25s,1.6s;position:absolute;left:50%;top:600px;transform:translateX(-50%);background:{ACCENT};color:{INK};font-weight:900;font-size:150px;letter-spacing:-.05em;padding:0 52px;border-radius:40px;box-shadow:0 30px 80px #c6ff3d40">12.15</div>
    <div style="position:absolute;left:66px;right:60px;top:960px">
      <div class="u" style="animation-delay:.35s;font-weight:900;font-size:118px;line-height:1.1;letter-spacing:-.045em">{esc(t1)}</div>
      <div class="u" style="animation-delay:.6s;font-weight:900;font-size:94px;line-height:1.18;letter-spacing:-.045em;margin-top:10px;white-space:nowrap">{t2}</div>
      <div class="u" style="animation-delay:1s;font-weight:600;font-size:40px;color:#cfcfcf;margin-top:40px">{esc(s.get("subtitle",""))}</div>
      <div class="u src" style="animation-delay:1.2s">{esc(c["source"])}</div>
    </div>"""

def scene_guide_hook(s, c, i, n, dur):
    return f"""<div style="position:absolute;inset:0;background:radial-gradient(1000px 900px at 50% 30%,#33461a,#0E0E0E 70%);animation:zoomin {dur}s linear both"></div>
    {prog(i, n, dur)}{hdr(c)}
    <div class="cv" style="animation-delay:0s,1s;position:absolute;left:310px;top:330px;width:460px;height:460px;border-radius:120px;background:linear-gradient(145deg,#2a2a2a,#121212);box-shadow:0 40px 90px #000a,0 0 0 2px #ffffff14;display:flex;align-items:center;justify-content:center;font-size:250px">{s.get('icon','✨')}</div>
    <div class="dark" style="position:absolute;left:66px;right:60px;top:900px">
      <div class="u" style="animation-delay:.3s;font-weight:900;font-size:100px;line-height:1.16;letter-spacing:-.045em">{G.hl(s['title'])}</div>
      <div class="u src" style="animation-delay:.9s">{esc(c["source"])}</div></div>"""

def scene_body(s, c, i, n, dur):
    if c.get("theme") == "guide":
        lines = [l for l in s["body"].split("\n") if l.strip()]
        return f"""{prog(i, n, dur)}{hdr(c)}
    <div class="vbox" style="background:#F4F1E8"><div class="pat"></div><div style="position:absolute;left:36px;right:36px;top:40px;bottom:40px">{G.DEMOS[s["visual"]](s)}</div></div>
    <div class="txt dark">
      <div class="u step" style="animation-delay:.15s">{s['num']} / {n-2}</div>
      <div class="u t1" style="animation-delay:.25s">{G.hl(s['title'])}</div>
      <div class="u b1" style="animation-delay:.42s">{' '.join(G.hl(l) for l in lines[:-1])} <b style="color:#fff">{G.hl(lines[-1]) if lines else ''}</b></div>
    </div>"""
    vis = R.VISUALS[s["visual"]]()
    tag = '' if s["visual"] in ("intro", "gauge") else '<div style="position:absolute;right:30px;bottom:22px;font-size:20px;font-weight:600;color:#00000066;z-index:3">예시 이미지</div>'
    return f"""{prog(i, n, dur)}{hdr(c)}
    <div class="vbox"><div class="visual" style="height:740px">{vis}</div>{tag}</div>
    <div class="txt">
      <div class="u step" style="animation-delay:.15s">{s['num']} / {n-2}</div>
      <div class="u t1" style="animation-delay:.25s">{esc(s['title'])}</div>
      <div class="u b1" style="animation-delay:.42s">{one_line(s['body'])}</div>
      <div class="u src" style="animation-delay:.6s">{esc(s.get('source', c['source']))}</div>
    </div>"""

def scene_cta(s, c, i, n, dur):
    chips = c.get("cta_chips") or []
    cs = "".join(f'<div class="cv" style="animation-delay:{.5+k*.15}s,{1.5+k*.3}s;flex:1;background:#fff;color:{INK};border-radius:30px;padding:30px 26px;transform:rotate({(-3,2,-2)[k%3]}deg)">'
                 f'<div class="pill" style="background:{col};font-size:22px">{co}</div><div style="font-weight:800;font-size:44px;margin-top:26px">{nm}</div></div>'
                 for k, (nm, co, col) in enumerate(chips[:3]))
    lines = [l for l in s["body"].split("\n") if l.strip()]
    kw = c.get("dm_keyword")
    dm = (f'''<div class="u" style="animation-delay:1s;margin-top:60px;background:#1B1B1B;border:2px solid #ffffff1f;border-radius:30px;padding:30px 36px;display:flex;align-items:center;gap:22px">
      <div style="font-size:40px">💬</div><div style="flex:1;font-size:38px;font-weight:700;color:#bbb">댓글에 <span style="color:{ACCENT};border:2px solid {ACCENT};border-radius:12px;padding:0 14px">{esc(kw)}</span></div>
      <div class="pill" style="background:{ACCENT};color:{INK};font-size:26px">DM 발송</div></div>''') if kw else ""
    return f"""<div style="position:absolute;inset:0;background:radial-gradient(900px 800px at 50% 80%,#24310f,#0E0E0E 70%)"></div>
    {prog(i, n, dur)}{hdr(c)}
    <div class="dark" style="position:absolute;left:72px;right:72px;top:330px">
      <div class="u" style="animation-delay:.1s;font-weight:900;font-size:120px;line-height:1.12;letter-spacing:-.045em">{G.hl(s['title'])}</div>
      {f'<div style="display:flex;gap:22px;margin-top:70px">{cs}</div>' if cs else ''}
      <div class="u" style="animation-delay:1.1s;font-weight:700;font-size:46px;margin-top:70px">{esc(lines[0]) if lines else ''}</div>
      {dm}
      <div class="u" style="animation-delay:1.4s;margin-top:40px;display:inline-block;background:{ACCENT};color:{INK};font-weight:900;font-size:44px;padding:20px 40px;border-radius:60px"><span style="display:inline-block;animation:beat 1s ease-in-out 2s infinite">+ 팔로우 @ai.sulab</span></div>
      <div class="u" style="animation-delay:1.6s;font-weight:600;font-size:32px;color:#9a9a9a;margin-top:30px">매일 쉬운 AI 소식</div>
    </div>"""

def scenes(c):
    sl = c["slides"]; n = len(sl)
    durs = {"cover": 3.6, "cta": 4.4}
    out = []
    for i, s in enumerate(sl):
        d = durs.get(s["type"]) or round(3.2 + len(s["body"]) / 45, 1)
        hook = scene_guide_hook if c.get("theme") == "guide" else scene_hook
        fn = {"cover": hook, "cta": scene_cta}.get(s["type"], scene_body)
        out.append((d, fn(s, c, i, n, d)))
    return out

def render_scene(pg, html_doc, path, dur, td, idx):
    hp = pathlib.Path(td) / f"s{idx}.html"; hp.write_text(html_doc)
    pg.goto(f"file://{hp}"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
    start = 1.3 if idx == 0 else 0.0   # 첫 장면은 첫 프레임부터 내용이 다 보이게 (썸네일·첫인상)
    fdir = pathlib.Path(td) / f"f{idx}"; fdir.mkdir()
    total = int(round((dur + XF) * FPS))
    for f in range(total):
        t = (start + f / FPS) * 1000
        pg.evaluate(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={t}}})")
        pg.screenshot(path=str(fdir / f"{f:04d}.jpg"), type="jpeg", quality=93)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fdir / "%04d.jpg"),
                    "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(path)], check=True)

# ---------- 소리: 배경음(자동 생성) + 전환 효과음 ----------
SR = 48000
def tone(freq, dur, amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    return amp * (np.sin(2*np.pi*freq*t) + .3*np.sin(4*np.pi*freq*t) + .12*np.sin(6*np.pi*freq*t))

def env(x, a=.01, r=.3):
    n = len(x); e = np.ones(n)
    ai, ri = int(SR*a), int(SR*r)
    e[:ai] = np.linspace(0, 1, ai); e[-ri:] *= np.linspace(1, 0, ri)
    return x * e

def music(total, cuts):
    bpm = 104; beat = 60 / bpm
    out = np.zeros(int(SR * (total + 1)))
    def add(sig, at):
        i = int(at * SR)
        if i >= len(out): return
        j = min(len(out), i + len(sig)); out[i:j] += sig[:j-i]
    prog_ = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]  # Am F C G
    m2f = lambda m: 440 * 2 ** ((m - 69) / 12)
    bar = beat * 4; t = 0; k = 0
    rng = np.random.default_rng(7)
    while t < total + 1:
        root, ch = prog_[k % 4]
        for note in ch:  # 패드
            add(env(tone(m2f(note), bar, .05), .25, .6), t)
        for b in range(4):  # 베이스 + 킥 + 하이햇 + 아르페지오
            bt = t + b * beat
            add(env(tone(m2f(root - 12), beat * .9, .16), .005, .25), bt)
            kt = np.arange(int(SR * .25)) / SR
            add(.55 * np.sin(2*np.pi*(50 + 90*np.exp(-kt*28))*kt) * np.exp(-kt*14), bt)
            hh = rng.standard_normal(int(SR * .05)) * np.exp(-np.arange(int(SR*.05))/SR*90) * .05
            add(np.diff(hh, prepend=0), bt + beat / 2)
            add(env(tone(m2f(ch[(b*2) % 3] + 12), beat * .45, .035), .005, .2), bt)
            add(env(tone(m2f(ch[(b*2+1) % 3] + 12), beat * .45, .03), .005, .2), bt + beat / 2)
        t += bar; k += 1
    for ct in cuts:  # 전환 효과음: 짧고 가벼운 '슉' + 맑은 '톡'
        d = .22; n_ = int(SR * d); x = rng.standard_normal(n_)
        f = np.linspace(.15, .6, n_); y = np.zeros(n_); acc = 0
        for i_ in range(n_): acc += f[i_] * (x[i_] - acc); y[i_] = acc
        y = np.diff(y, prepend=0) * np.sin(np.linspace(0, np.pi, n_)) ** 3 * .5  # 고음 쪽만 남겨 가볍게
        add(y, max(0, ct - d * .5))
        pt = np.arange(int(SR * .12)) / SR
        ph = 2*np.pi*np.cumsum(700 + 900*(1 - np.exp(-pt*40))) / SR  # 700→1600Hz로 올라가는 톡
        add((np.sin(ph) + .25*np.sin(2*ph)) * np.exp(-pt*38) * .32, ct)
    out = out[:int(SR * total)]
    fade = int(SR * 1.2); out[-fade:] *= np.linspace(1, 0, fade)
    out[:int(SR*.05)] *= np.linspace(0, 1, int(SR*.05))
    out = out / (np.abs(out).max() + 1e-9) * .6
    return np.stack([out, out], 1)

def main(post_dir):
    post = pathlib.Path(post_dir)
    c = json.loads((post / "content.json").read_text())
    sc = scenes(c)
    with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        clips = []
        for idx, (d, body) in enumerate(sc):
            doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
            cp = pathlib.Path(td) / f"c{idx}.mp4"; render_scene(pg, doc, cp, d, td, idx); clips.append((cp, d))
            print("scene", idx + 1, "/", len(sc), d, "s")
        b.close()
        # 전환 연결
        inputs = sum([["-i", str(cp)] for cp, _ in clips], [])
        fc, prev, off, cuts = [], "0:v", 0.0, []
        trans = ["slideleft"] * (len(clips) - 2) + ["fade"]
        for k in range(1, len(clips)):
            off += clips[k-1][1]; cuts.append(off)
            lab = f"v{k}"
            fc.append(f"[{prev}][{k}:v]xfade=transition={trans[(k-1) % len(trans)]}:duration={XF}:offset={off:.3f}[{lab}]")
            prev = lab
        total = sum(d for _, d in clips) + XF
        wav = pathlib.Path(td) / "a.wav"
        a = (music(total, cuts) * 32767).astype(np.int16)
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", str(wav),
                        "-filter_complex", ";".join(fc), "-map", f"[{prev}]", "-map", f"{len(clips)}:a",
                        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p", "-r", str(FPS),
                        "-b:v", "6M", "-maxrate", "7M", "-bufsize", "14M", "-g", "60", "-x264-params", "open-gop=0",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                        str(post / "reel.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "2.2", "-i", str(post / "reel.mp4"), "-frames:v", "1", "-q:v", "2",
                    str(post / "reel_cover.jpg")], check=True)
    print("reel:", post / "reel.mp4", f"{total:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1])
