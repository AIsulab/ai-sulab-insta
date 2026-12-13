"""AI SULAB v2 범용 릴스 렌더러: content.json → 9:16(1080x1920) 전용 릴스 영상.

사용법:
  python reel2.py posts/<게시물 폴더>
  python reel2.py posts/<게시물 폴더> --voice female --out reel_female.mp4
  python reel2.py posts/<게시물 폴더> --voice male --out reel_male.mp4
  python reel2.py posts/<게시물 폴더> --bgm assets/bgm/트랙.mp3
결과: posts/<게시물 폴더>/reel.mp4 (+ reel_cover.jpg)
"""
import argparse
import asyncio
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
.blueprint .prog span{{background:var(--th-border,#B6C3CD)}}
.blueprint .prog span i{{background:var(--th-accent,#2563EB)}}
.blueprint .cat{{color:var(--th-accent,#2563EB);border-color:var(--th-border,#A9BAC6);background:var(--th-accent-soft,#DCE8F7)}}
.blueprint .vbox{{background:var(--th-bg,#F6F3EC);border:1px solid var(--th-border,#B6C3CD)}}
.blueprint .step{{color:var(--th-ink,#1C2630);background:var(--th-accent-soft,#DCE8F7);border:1px solid var(--th-border,#A9BAC6)}}
.blueprint .t1{{color:var(--th-ink,#1C2630)}}
.blueprint .b1{{color:var(--th-body,#43525F)}}
.blueprint .src{{color:var(--th-muted,#536572)}}
.blueprint .hl{{color:var(--th-ink,#1C2630);background:var(--th-accent-soft,#DCE8F7)}}
.voice-sub-wrap{{position:absolute;left:56px;right:56px;bottom:235px;display:flex;justify-content:center;pointer-events:none;z-index:20}}
.voice-sub{{position:absolute;bottom:0;max-width:940px;background:rgba(15,23,42,.92);color:#FFFFFF;font-weight:800;font-size:42px;line-height:1.32;letter-spacing:-.025em;padding:18px 34px;border-radius:24px;text-align:center;box-shadow:0 18px 44px rgba(0,0,0,.22);border:1.5px solid rgba(255,255,255,.14);opacity:0;animation:cue-pop var(--d) linear var(--s) both}}
.voice-sub .vh{{color:#7DD3FC}}
@keyframes cue-pop{{0%{{opacity:0;transform:translateY(14px)}}8%{{opacity:1;transform:translateY(0)}}94%{{opacity:1;transform:translateY(0)}}100%{{opacity:0;transform:translateY(-4px)}}}}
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


VOICE_PRESETS = {
    "female": ("ko-KR-SunHiNeural", "+16%", "+0Hz", ""),
    "male": ("ko-KR-InJoonNeural", "+16%", "+0Hz", ""),
    "male_multi": ("ko-KR-HyunsuMultilingualNeural", "+12%", "+0Hz", ""),
    "suri": ("ko-KR-SunHiNeural", "+15%", "+28Hz", "aresample=48000,asetrate=48000*1.12,aresample=48000,atempo=0.8929,highpass=f=120"),
    "suri_hybrid": "hybrid",
}


def resolve_voice(c, voice_arg=None):
    raw = voice_arg if voice_arg is not None else c.get("voice")
    if not raw:
        return None
    val = str(raw).strip()
    low = val.lower()
    if low in ("none", "off", "silent", "mute"):
        return None
    if low == "suri_hybrid":
        return ("suri_hybrid", None, None, None)
    if low in VOICE_PRESETS:
        return VOICE_PRESETS[low]
    return (val, "+14%", "+0Hz", "")


def slide_narration_items(s):
    lines = s.get("narration_lines")
    if isinstance(lines, list) and lines:
        out = []
        for item in lines:
            if isinstance(item, dict) and item.get("say"):
                out.append({
                    "say": str(item["say"]).strip(),
                    "sub": str(item.get("sub") or item["say"]).strip(),
                    "hl": str(item.get("hl") or "").strip(),
                })
            elif isinstance(item, str) and item.strip():
                out.append({"say": item.strip(), "sub": item.strip(), "hl": ""})
        if out:
            return out
    parts = [p.strip() for p in [s.get("title", "").replace("\n", " "), s.get("body", "").replace("\n", " ")] if p.strip()]
    return [{"say": p, "sub": p, "hl": ""} for p in parts[:2]]


def voice_sub_html(cues):
    if not cues:
        return ""
    items = []
    for st, en, sub, hl in cues:
        dur = max(0.2, en - st)
        txt = R.highlight_text(sub, hl, style="color:#7DD3FC") if hl else esc(sub)
        items.append(f'<div class="voice-sub" style="--s:{st:.3f}s;--d:{dur:.3f}s">{txt}</div>')
    return f'<div class="voice-sub-wrap">{"".join(items)}</div>'


async def _synth_all(td, slides, voice_spec):
    import edge_tts
    vdir = pathlib.Path(td) / "voice"
    vdir.mkdir(exist_ok=True)
    lead = 0.15
    gap = 0.16
    tail = 0.38
    results = []
    for i, s in enumerate(slides):
        if voice_spec[0] == "suri_hybrid":
            spec = VOICE_PRESETS["suri"] if s.get("type") in ("cover", "cta") else VOICE_PRESETS["female"]
        else:
            spec = voice_spec
        vname, rate, pitch, extra_af = spec
        items = slide_narration_items(s)
        cues = []
        chunks = [np.zeros((int(SR * lead), 2), dtype=np.int16)]
        cur = lead
        for j, it in enumerate(items):
            mp3 = vdir / f"s{i}_{j}.mp3"
            wav = vdir / f"s{i}_{j}.wav"
            last_err = None
            for _ in range(3):
                try:
                    await asyncio.wait_for(
                        edge_tts.Communicate(it["say"], voice=vname, rate=rate, pitch=pitch).save(str(mp3)),
                        timeout=45,
                    )
                    last_err = None
                    break
                except Exception as exc:
                    last_err = exc
                    await asyncio.sleep(1.0)
            if last_err:
                raise last_err
            trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
            af = f"{extra_af},{trim}" if extra_af else trim
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3),
                    "-af", af,
                    "-ar", str(SR), "-ac", "2", "-sample_fmt", "s16", str(wav),
                ],
                check=True,
            )
            with wave.open(str(wav), "rb") as wf:
                raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).reshape(-1, 2)
            dur = len(raw) / SR
            cues.append((cur, cur + dur + 0.12, it["sub"], it["hl"]))
            chunks.append(raw)
            cur += dur
            if j < len(items) - 1:
                chunks.append(np.zeros((int(SR * gap), 2), dtype=np.int16))
                cur += gap
        chunks.append(np.zeros((int(SR * tail), 2), dtype=np.int16))
        cur += tail
        scene_pcm = np.vstack(chunks)
        scene_dur = max(3.2, round(cur, 2))
        results.append((scene_dur, scene_pcm, cues))
    return results


def scenes(c, dur_overrides=None):
    sl = c["slides"]
    n = len(sl)
    durs = {"cover": 4.2, "cta": 5.5}
    out = []
    for i, s in enumerate(sl):
        d = dur_overrides[i] if dur_overrides else (durs.get(s["type"]) or round(max(5.0, 4.4 + len(s.get("body", "")) / 35), 1))
        fn = {"cover": scene_hook, "cta": scene_cta}.get(s["type"], scene_body)
        out.append((d, fn(s, c, i, n, d)))
    return out


def render_scene(pg, html_doc, path, dur, td, idx, start_offset=None):
    hp = pathlib.Path(td) / f"s{idx}.html"
    hp.write_text(html_doc, encoding="utf-8")
    pg.goto(hp.resolve().as_uri())
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(200)
    start = (1.2 if idx == 0 else 0.0) if start_offset is None else start_offset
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


def music(total, cuts=None):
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
    out = out[: int(SR * total)]
    fade = min(len(out), int(SR * 1.2))
    out[-fade:] *= np.linspace(1, 0, fade)
    out[: min(len(out), int(SR * 0.05))] *= np.linspace(0, 1, min(len(out), int(SR * 0.05)))
    out = out / (np.abs(out).max() + 1e-9) * 0.6
    return np.stack([out, out], 1)


def resolve_bgm(post, c, bgm_arg=None):
    """Return ('none', None), ('synth', None), or ('file', Path)."""
    raw = bgm_arg if bgm_arg is not None else c.get("bgm")
    if not raw:
        for ext in ("mp3", "wav", "m4a", "aac"):
            cand = post / f"bgm.{ext}"
            if cand.exists():
                return "file", cand
        return "none", None
    val = str(raw).strip()
    low = val.lower()
    if low in ("none", "silent", "off", "mute"):
        return "none", None
    if low == "synth":
        return "synth", None
    for cand in (
        pathlib.Path(val),
        post / val,
        R.ROOT / val,
        R.ROOT / "assets" / "bgm" / val,
    ):
        if cand.exists() and cand.is_file():
            return "file", cand.resolve()
    raise FileNotFoundError(f"BGM file not found: {val}")


def main(post_dir, bgm=None, voice=None, out_name="reel.mp4"):
    post = pathlib.Path(post_dir)
    c = json.loads((post / "content.json").read_text(encoding="utf-8"))
    bgm_mode, bgm_path = resolve_bgm(post, c, bgm_arg=bgm)
    voice_spec = resolve_voice(c, voice_arg=voice)
    bgm_volume = float(c.get("bgm_volume", 0.14 if voice_spec else 0.35))
    out_mp4 = post / out_name
    with tempfile.TemporaryDirectory() as td:
        voice_data = asyncio.run(_synth_all(td, c["slides"], voice_spec)) if voice_spec else None
        dur_overrides = [vd[0] for vd in voice_data] if voice_data else None
        sc = scenes(c, dur_overrides=dur_overrides)
        with sync_playwright() as p:
            b = R.launch_browser(p)
            pg = b.new_page(viewport={"width": W, "height": H})
            clips = []
            theme = R.get_theme(c)
            for idx, (d, body_html) in enumerate(sc):
                if theme:
                    body_html = R.apply_theme_markup(body_html, theme)
                if voice_data:
                    body_html += voice_sub_html(voice_data[idx][2])
                if theme and theme.get("light"):
                    body_attr = f' class="blueprint" style="{R.theme_css_vars(theme)}"'
                elif theme:
                    body_attr = f' style="{R.theme_css_vars(theme)};background:{theme["bg"]}"'
                else:
                    body_attr = ""
                doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body{body_attr}>{body_html}</body></html>"
                cp = pathlib.Path(td) / f"c{idx}.mp4"
                render_scene(pg, doc, cp, d, td, idx, start_offset=(0.0 if voice_data else None))
                clips.append((cp, d))
                print(f"scene {idx + 1}/{len(sc)} ({d}s)")
            b.close()

        inputs = sum([["-i", str(cp)] for cp, _ in clips], [])
        fc, prev, off, starts = [], "0:v", 0.0, [0.0]
        trans = ["slideleft"] * max(1, len(clips) - 2) + ["fade"]
        for k in range(1, len(clips)):
            off += clips[k - 1][1]
            starts.append(off)
            lab = f"v{k}"
            fc.append(f"[{prev}][{k}:v]xfade=transition={trans[(k - 1) % len(trans)]}:duration={XF}:offset={off:.3f}[{lab}]")
            prev = lab
        total = sum(d for _, d in clips) + XF
        audio_idx = len(clips)

        if voice_data:
            master = np.zeros((int(SR * (total + 1.0)), 2), dtype=np.float32)
            for idx, (_, pcm, _) in enumerate(voice_data):
                pos = int(starts[idx] * SR)
                end = min(len(master), pos + len(pcm))
                master[pos:end] += pcm[: end - pos].astype(np.float32) / 32767.0
            master = np.clip(master[: int(SR * total)], -0.98, 0.98)
            vwav = pathlib.Path(td) / "voice_master.wav"
            with wave.open(str(vwav), "wb") as w:
                w.setnchannels(2)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes((master * 32767).astype(np.int16).tobytes())
            if bgm_mode == "file":
                audio_inputs = ["-i", str(vwav), "-stream_loop", "-1", "-i", str(bgm_path)]
                fade_out_at = max(0.0, total - 1.5)
                fc.append(
                    f"[{audio_idx}:a]volume=1.0[va];"
                    f"[{audio_idx+1}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume={bgm_volume:.2f},"
                    f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_at:.2f}:d=1.5[ba];"
                    f"[va][ba]amix=inputs=2:normalize=0,alimiter=limit=0.95[aout]"
                )
                audio_map = "[aout]"
            else:
                audio_inputs = ["-i", str(vwav)]
                audio_map = f"{audio_idx}:a"
        elif bgm_mode == "file":
            audio_inputs = ["-stream_loop", "-1", "-i", str(bgm_path)]
            fade_out_at = max(0.0, total - 1.5)
            fc.append(
                f"[{audio_idx}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,"
                f"volume={bgm_volume:.2f},afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_at:.2f}:d=1.5[aout]"
            )
            audio_map = "[aout]"
        elif bgm_mode == "synth":
            wav = pathlib.Path(td) / "a.wav"
            a = (music(total) * 32767).astype(np.int16)
            with wave.open(str(wav), "wb") as w:
                w.setnchannels(2)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes(a.tobytes())
            audio_inputs = ["-i", str(wav)]
            audio_map = f"{audio_idx}:a"
        else:
            audio_inputs = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            audio_map = f"{audio_idx}:a"

        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", *inputs, *audio_inputs,
                "-filter_complex", ";".join(fc), "-map", f"[{prev}]", "-map", audio_map,
                "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-b:v", "6M", "-maxrate", "7M", "-bufsize", "14M", "-g", "60", "-x264-params", "open-gop=0",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
        )
    if out_name == "reel.mp4":
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", "-ss", "1.8",
                "-i", str(out_mp4), "-frames:v", "1", "-q:v", "2",
                str(post / "reel_cover.jpg"),
            ],
            check=True,
        )
    vlabel = voice_spec[0] if voice_spec else "none"
    print(f"reel: {out_mp4} ({total:.1f}s, voice={vlabel}, bgm={bgm_mode})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("post_dir", help="posts/<게시물 폴더>")
    ap.add_argument("--bgm", default=None, help="무음(none), 지정 음원 파일 경로, 또는 synth")
    ap.add_argument("--voice", default=None, help="내레이션 음성: female, male, male_classic, edge-tts 음성명, 또는 none")
    ap.add_argument("--out", default="reel.mp4", help="출력 파일명 (기본 reel.mp4)")
    args = ap.parse_args()
    main(args.post_dir, bgm=args.bgm, voice=args.voice, out_name=args.out)
