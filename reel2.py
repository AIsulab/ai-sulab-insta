"""AI SULAB v2 범용 릴스 렌더러: content.json → 9:16(1080x1920) 전용 릴스 영상.

사용법: python reel2.py posts/<게시물 폴더>
결과: posts/<게시물 폴더>/reel.mp4 (+ reel_cover.jpg)
"""
import json
import pathlib
import subprocess
import sys
import tempfile
import wave
import numpy as np
from playwright.sync_api import sync_playwright
import render as R

W, H, FPS = 1080, 1920, 30
XF = 0.4
INK, ACCENT, PAPER, SPARK, esc = R.INK, R.ACCENT, R.PAPER, R.SPARK, R.esc

CSS = (
    R.BASE_CSS.replace("width:1080px;height:1350px", f"width:{W}px;height:{H}px")
    + f"""
.prog{{position:absolute;left:56px;right:56px;top:176px;display:flex;gap:8px;z-index:9}}
.prog span{{flex:1;height:7px;border-radius:4px;background:#ffffff33;overflow:hidden}}
.prog span i{{display:block;height:100%;background:{ACCENT}}}
@keyframes grow{{from{{width:0}}to{{width:100%}}}}
.hdr{{position:absolute;left:60px;right:60px;top:210px;display:flex;justify-content:space-between;align-items:center;z-index:9}}
.cat{{font-weight:700;font-size:25px;color:{ACCENT};border:2px solid {ACCENT}80;background:{ACCENT}15;border-radius:40px;padding:8px 22px}}
.vbox{{position:absolute;left:44px;top:290px;width:992px;height:680px;border-radius:44px;overflow:hidden;background:{PAPER}}}
.vbox .visual{{top:0;left:0;transform:scale(.9185);transform-origin:0 0;border-radius:0}}
.txt{{position:absolute;left:72px;right:150px;top:1015px}}
.step{{display:inline-flex;align-items:center;gap:12px;font-weight:900;font-size:28px;color:{INK};background:{ACCENT};border-radius:40px;padding:8px 22px}}
.t1{{font-weight:900;font-size:74px;line-height:1.16;letter-spacing:-.035em;margin-top:24px}}
.b1{{font-weight:500;font-size:36px;line-height:1.55;color:#D9D9D9;margin-top:22px;letter-spacing:-.015em}}
.src{{font-size:23px;color:#8a8a8a;font-weight:500;margin-top:26px}}
.u{{animation:up .6s cubic-bezier(.2,.8,.2,1) both}}
.hl{{color:{INK};background:{ACCENT};padding:0 14px;border-radius:14px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
@keyframes zoomin{{from{{scale:1.1}}to{{scale:1}}}}
@keyframes beat{{0%,100%{{scale:1}}50%{{scale:1.06}}}}
"""
)


def prog(i, n, dur):
    segs = "".join(
        '<span><i style="width:100%"></i></span>'
        if k < i
        else (f'<span><i style="animation:grow {dur}s linear both"></i></span>' if k == i else "<span></span>")
        for k in range(n)
    )
    return f'<div class="prog">{segs}</div>'


def hdr(c):
    return f'<div class="hdr"><div class="brand" style="font-size:28px">{SPARK}<b>AI</b> SULAB</div><div class="cat">{esc(c.get("category", "AI GUIDE"))}</div></div>'


def one_line(t):
    return esc(str(t or "").replace("\n", " "))


def scene_hook(s, c, i, n, dur):
    cards = s.get("cover_cards") or [
        {"tag": "AI TOOL", "title": "핵심 기능"},
        {"tag": "WORKFLOW", "title": "자동 세팅"},
        {"tag": "PRO TIP", "title": "실전 적용"},
    ]
    hero_badge = s.get("hero_badge") or c.get("category", "AI GUIDE").split("|")[0].strip()
    cs = "".join(
        f'<div class="cv" style="animation-delay:{k*.08}s,{1+k*.3}s;position:absolute;left:{70+k*320}px;top:{330+(1-abs(k-1))*-50}px;width:300px;height:315px;border-radius:34px;'
        f'background:{["#1B1B1F","#25252B","#1B1B1F"][k]};border:2px solid #ffffff1f;padding:34px;transform:rotate({(-6,0,6)[k]}deg)">'
        f'<div style="font-size:24px;color:{ACCENT};font-weight:700">{esc(card.get("tag",""))}</div>'
        f'<div style="font-weight:800;font-size:42px;margin-top:22px;line-height:1.18">{esc(card.get("title",""))}</div></div>'
        for k, card in enumerate(cards[:3])
    )
    parts = s.get("title", "AI GUIDE").split("\n", 1)
    t1 = esc(parts[0])
    t2 = R.highlight_text(parts[1], s.get("highlight", ""), style=f"color:{INK};background:{ACCENT};padding:0 14px;border-radius:14px") if len(parts) > 1 else ""
    return f"""<div style="position:absolute;inset:0;background:radial-gradient(1000px 900px at 50% 30%,#33461a,#0E0E0E 70%);animation:zoomin {dur}s linear both"></div>
    {prog(i, n, dur)}{hdr(c)}{cs}
    <div class="cv" style="animation-delay:.25s,1.6s;position:absolute;left:50%;top:605px;transform:translateX(-50%);background:{ACCENT};color:{INK};font-weight:900;font-size:96px;letter-spacing:-.04em;padding:12px 48px;border-radius:36px;white-space:nowrap;box-shadow:0 30px 80px #c6ff3d40">{esc(hero_badge)}</div>
    <div style="position:absolute;left:66px;right:66px;top:940px">
      <div class="u" style="animation-delay:.35s;font-weight:900;font-size:102px;line-height:1.12;letter-spacing:-.045em">{t1}</div>
      {f'<div class="u" style="animation-delay:.58s;font-weight:900;font-size:88px;line-height:1.18;letter-spacing:-.045em;margin-top:12px">{t2}</div>' if t2 else ''}
      <div class="u" style="animation-delay:.95s;font-weight:600;font-size:38px;color:#cfcfcf;margin-top:36px">{esc(s.get("subtitle",""))}</div>
      <div class="u src" style="animation-delay:1.15s">{esc(c.get("source",""))}</div>
    </div>"""


def scene_body(s, c, i, n, dur):
    vis = R.render_visual(s, c)
    title_html = R.highlight_text(s.get("title", ""), s.get("highlight", ""), style=f"color:{ACCENT}")
    return f"""{prog(i, n, dur)}{hdr(c)}
    <div class="vbox"><div class="visual" style="height:740px">{vis}</div></div>
    <div class="txt">
      <div class="u step" style="animation-delay:.15s">{esc(s.get('num', i))} / {max(1, n-2)}</div>
      <div class="u t1" style="animation-delay:.25s">{title_html}</div>
      <div class="u b1" style="animation-delay:.42s">{one_line(s.get('body',''))}</div>
      <div class="u src" style="animation-delay:.6s">{esc(s.get('source', c.get('source', '')))}</div>
    </div>"""


def scene_cta(s, c, i, n, dur):
    cover_cards = c["slides"][0].get("cover_cards") or [
        {"tag": "AI TOOL", "title": "핵심 기능"},
        {"tag": "WORKFLOW", "title": "자동 세팅"},
        {"tag": "PRO TIP", "title": "실전 적용"},
    ]
    colors = ["#E8F9C4", "#DCEBFF", "#FFE8CC"]
    cs = "".join(
        f'<div class="cv" style="animation-delay:{.45+k*.15}s,{1.5+k*.3}s;flex:1;background:#fff;color:{INK};border-radius:30px;padding:28px 24px;transform:rotate({(-3,2,-2)[k]}deg)">'
        f'<div class="pill" style="background:{colors[k % 3]};font-size:20px">{esc(card.get("tag",""))}</div>'
        f'<div style="font-weight:800;font-size:36px;margin-top:22px;line-height:1.18">{esc(card.get("title",""))}</div></div>'
        for k, card in enumerate(cover_cards[:3])
    )
    dm_kw = c.get("dm_keyword")
    cta_title = s.get("title", "저장해 두고\n바로 써먹으세요")
    sub_cta = (
        f'댓글에 <span class="hl">{esc(dm_kw)}</span> 남기면 정리본 보내드려요'
        if dm_kw
        else "저장해두고 필요할 때 꺼내 보세요 📌"
    )
    return f"""<div style="position:absolute;inset:0;background:radial-gradient(900px 800px at 50% 80%,#24310f,#0E0E0E 70%)"></div>
    {prog(i, n, dur)}{hdr(c)}
    <div style="position:absolute;left:72px;right:72px;top:330px">
      <div class="u" style="animation-delay:.1s;font-weight:900;font-size:108px;line-height:1.12;letter-spacing:-.045em">{esc(cta_title)}</div>
      <div style="display:flex;gap:22px;margin-top:64px">{cs}</div>
      <div class="u" style="animation-delay:1.05s;font-weight:700;font-size:44px;line-height:1.4;margin-top:76px">{sub_cta}</div>
      <div class="u" style="animation-delay:1.35s;margin-top:40px;display:inline-block;background:{ACCENT};color:{INK};font-weight:900;font-size:44px;padding:20px 40px;border-radius:60px"><span style="display:inline-block;animation:beat 1s ease-in-out 2s infinite">+ 팔로우 @ai.sulab</span></div>
      <div class="u" style="animation-delay:1.55s;font-weight:600;font-size:32px;color:#9a9a9a;margin-top:30px">매일 최신 AI 툴 · 실전 워크플로우</div>
    </div>"""


def scenes(c):
    sl = c["slides"]
    n = len(sl)
    durs = {"cover": 3.6, "cta": 4.4}
    out = []
    for i, s in enumerate(sl):
        d = durs.get(s["type"]) or round(3.0 + len(s.get("body", "")) / 50, 1)
        fn = {"cover": scene_hook, "cta": scene_cta}.get(s["type"], scene_body)
        out.append((d, fn(s, c, i, n, d)))
    return out


def render_scene(pg, html_doc, path, dur, td, idx):
    hp = pathlib.Path(td) / f"s{idx}.html"
    hp.write_text(html_doc, encoding="utf-8")
    pg.goto(hp.resolve().as_uri())
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(200)
    start = 1.2 if idx == 0 else 0.0
    fdir = pathlib.Path(td) / f"f{idx}"
    fdir.mkdir()
    total = int(round((dur + XF) * FPS))
    for f in range(total):
        t = (start + f / FPS) * 1000
        pg.evaluate(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={t}}})")
        pg.screenshot(path=str(fdir / f"{f:04d}.jpg"), type="jpeg", quality=92)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
            "-i", str(fdir / "%04d.jpg"),
            "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(path),
        ],
        check=True,
    )


SR = 48000


def tone(freq, dur, amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    return amp * (np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(4 * np.pi * freq * t) + 0.12 * np.sin(6 * np.pi * freq * t))


def env(x, a=0.01, r=0.3):
    n = len(x)
    e = np.ones(n)
    ai, ri = min(n, int(SR * a)), min(n, int(SR * r))
    if ai > 0:
        e[:ai] = np.linspace(0, 1, ai)
    if ri > 0:
        e[-ri:] *= np.linspace(1, 0, ri)
    return x * e


def music(total, cuts):
    bpm = 108
    beat = 60 / bpm
    out = np.zeros(int(SR * (total + 1)))

    def add(sig, at):
        i = int(at * SR)
        if i >= len(out):
            return
        j = min(len(out), i + len(sig))
        out[i:j] += sig[: j - i]

    prog_ = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]
    m2f = lambda m: 440 * 2 ** ((m - 69) / 12)
    bar = beat * 4
    t = 0
    k = 0
    rng = np.random.default_rng(7)
    while t < total + 1:
        root, ch = prog_[k % 4]
        for note in ch:
            add(env(tone(m2f(note), bar, 0.05), 0.25, 0.6), t)
        for b in range(4):
            bt = t + b * beat
            add(env(tone(m2f(root - 12), beat * 0.9, 0.16), 0.005, 0.25), bt)
            kt = np.arange(int(SR * 0.25)) / SR
            add(0.55 * np.sin(2 * np.pi * (50 + 90 * np.exp(-kt * 28)) * kt) * np.exp(-kt * 14), bt)
            hh = rng.standard_normal(int(SR * 0.05)) * np.exp(-np.arange(int(SR * 0.05)) / SR * 90) * 0.05
            add(np.diff(hh, prepend=0), bt + beat / 2)
            add(env(tone(m2f(ch[(b * 2) % 3] + 12), beat * 0.45, 0.035), 0.005, 0.2), bt)
            add(env(tone(m2f(ch[(b * 2 + 1) % 3] + 12), beat * 0.45, 0.03), 0.005, 0.2), bt + beat / 2)
        t += bar
        k += 1
    for ct in cuts:
        d = 0.45
        n_ = int(SR * d)
        x = rng.standard_normal(n_)
        f = np.linspace(0.02, 0.4, n_)
        y = np.zeros(n_)
        acc = 0
        for i_ in range(n_):
            acc += f[i_] * (x[i_] - acc)
            y[i_] = acc
        y *= np.sin(np.linspace(0, np.pi, n_)) ** 2 * 0.35
        add(y, max(0, ct - d * 0.6))
    out = out[: int(SR * total)]
    fade = min(len(out), int(SR * 1.2))
    out[-fade:] *= np.linspace(1, 0, fade)
    out[: min(len(out), int(SR * 0.05))] *= np.linspace(0, 1, min(len(out), int(SR * 0.05)))
    out = out / (np.abs(out).max() + 1e-9) * 0.6
    return np.stack([out, out], 1)


def main(post_dir):
    post = pathlib.Path(post_dir)
    c = json.loads((post / "content.json").read_text(encoding="utf-8"))
    sc = scenes(c)
    with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
        b = R.launch_browser(p)
        pg = b.new_page(viewport={"width": W, "height": H})
        clips = []
        for idx, (d, body_html) in enumerate(sc):
            doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body_html}</body></html>"
            cp = pathlib.Path(td) / f"c{idx}.mp4"
            render_scene(pg, doc, cp, d, td, idx)
            clips.append((cp, d))
            print(f"scene {idx + 1}/{len(sc)} ({d}s)")
        b.close()

        inputs = sum([["-i", str(cp)] for cp, _ in clips], [])
        fc, prev, off, cuts = [], "0:v", 0.0, []
        trans = ["slideleft"] * max(1, len(clips) - 2) + ["fade"]
        for k in range(1, len(clips)):
            off += clips[k - 1][1]
            cuts.append(off)
            lab = f"v{k}"
            fc.append(f"[{prev}][{k}:v]xfade=transition={trans[(k - 1) % len(trans)]}:duration={XF}:offset={off:.3f}[{lab}]")
            prev = lab
        total = sum(d for _, d in clips) + XF
        wav = pathlib.Path(td) / "a.wav"
        a = (music(total, cuts) * 32767).astype(np.int16)
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(a.tobytes())
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", str(wav),
                "-filter_complex", ";".join(fc), "-map", f"[{prev}]", "-map", f"{len(clips)}:a",
                "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-b:v", "6M", "-maxrate", "7M", "-bufsize", "14M", "-g", "60", "-x264-params", "open-gop=0",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                str(post / "reel.mp4"),
            ],
            check=True,
        )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-ss", "1.8",
            "-i", str(post / "reel.mp4"), "-frames:v", "1", "-q:v", "2",
            str(post / "reel_cover.jpg"),
        ],
        check=True,
    )
    print(f"reel: {post / 'reel.mp4'} ({total:.1f}s)")


if __name__ == "__main__":
    main(sys.argv[1])
