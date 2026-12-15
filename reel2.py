"""AI SULAB 릴스 렌더러 v3: content.json → 9:16(1080x1920) 멀티 테마 + 보이스/자막 싱크 릴스.

특징:
- guide.py의 5종 멀티 테마(editorial, blueprint, clean, studio, midnight) 자동 연동 (검정+라임 고정 해제)
- 첫 장면 0.00초부터 제목·구조 레이어 고정 노출 (백지 썸네일 방지)
- 페이지 넘김 효과음 완전 제거, 기본 무음(인스타/틱톡 무료 음원 선택용) + 지정 BGM(--bgm) + 보이스(--voice suri/female/male)
- 하단 1줄 발화 자막을 bottom: 330px 안전 영역에 배치해 틱톡/릴스/쇼츠 하단 캡션 겹침 방지
- 마지막 장 CTA 채널 중립 표기(+ 팔로우 AI SULAB)

사용법:
  python reel2.py posts/<게시물 폴더>
  python reel2.py posts/<게시물 폴더> --voice suri
  python reel2.py posts/<게시물 폴더> --voice female --bgm assets/bgm/track.mp3
"""
import argparse
import asyncio
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import wave
try:
    import numpy as np
except ImportError:  # unit tests import pure-python helpers without numpy
    np = None
try:
    from playwright.sync_api import sync_playwright
except ImportError:  # unit tests import pure-python helpers without playwright
    sync_playwright = None
import render as R
import guide as G

W, H, FPS = 1080, 1920, 30
XF = 0.4
SR = 48000
INK, ACCENT, PAPER, SPARK, esc = R.INK, R.ACCENT, R.PAPER, R.SPARK, R.esc


def _guide_css():
    css = G.CSS.split("*{margin:0;padding:0;box-sizing:border-box}", 1)[1]
    css = re.sub(r"body\{[^}]*\}", "", css, count=1)
    return (
        css.replace(".txt{", ".gtxt{")
        .replace(".foot{", ".gfoot{")
        .replace(".brand{", ".gbrand{")
        .replace(".pill{", ".gpill{")
    )


CSS = (
    R.BASE_CSS.replace("width:1080px;height:1350px", f"width:{W}px;height:{H}px")
    + """
.reel-root{position:absolute;inset:0;background:var(--bg,#FAF7F2);color:var(--ink,#1C1917);overflow:hidden}
.prog{position:absolute;left:56px;right:56px;top:172px;display:flex;gap:8px;z-index:9}
.prog span{flex:1;height:7px;border-radius:4px;background:var(--border,#E2D5C8);overflow:hidden}
.prog span i{display:block;height:100%;background:var(--accent,#E85D2A)}
@keyframes grow{from{width:0}to{width:100%}}
.hdr{position:absolute;left:60px;right:60px;top:208px;display:flex;justify-content:space-between;align-items:center;z-index:9}
.cat{font-weight:800;font-size:24px;color:var(--accent,#E85D2A);border:1.5px solid var(--border,#E2D5C8);background:var(--accent-soft,#FDE6DC);border-radius:40px;padding:8px 22px}
.vbox{position:absolute;left:44px;top:286px;width:992px;height:660px;border-radius:36px;overflow:hidden;background:var(--surface,#fff);color:var(--ink,#1C1917);border:1.5px solid var(--border,#E2D5C8);box-shadow:0 20px 50px #00000012}
.vbox .visual{top:0;left:0;transform:scale(.9185);transform-origin:0 0;border-radius:0}
.txt{position:absolute;left:68px;right:148px;top:988px}
.step{display:inline-flex;align-items:center;gap:12px;font-weight:900;font-size:27px;color:var(--accent-ink,#fff);background:var(--accent,#E85D2A);border-radius:40px;padding:8px 22px}
.t1{font-weight:900;font-size:74px;line-height:1.15;letter-spacing:-.035em;margin-top:22px;color:var(--ink,#1C1917)}
.b1{font-weight:500;font-size:35px;line-height:1.52;color:var(--body,#44403C);margin-top:20px;letter-spacing:-.015em}
.src{font-size:22px;color:var(--muted,#78716C);font-weight:500;margin-top:22px}
.u{animation:up .6s cubic-bezier(.2,.8,.2,1) both}
.voice-sub-wrap{position:absolute;left:56px;right:56px;bottom:330px;display:flex;justify-content:center;pointer-events:none;z-index:20}
.voice-sub{position:absolute;bottom:0;max-width:940px;background:rgba(15,23,42,.93);color:#E2E8F0;font-weight:800;font-size:44px;line-height:1.28;letter-spacing:-.025em;padding:18px 34px;border-radius:24px;text-align:center;box-shadow:0 18px 44px rgba(0,0,0,.24);border:1.5px solid rgba(255,255,255,.16);opacity:0;animation:cue-pop var(--d) linear var(--s) both;white-space:nowrap}
.voice-sub .kw-hi{color:#FDBA74;font-weight:900}
@keyframes cue-pop{0%{opacity:0;transform:translateY(10px) scale(.97)}10%{opacity:1;transform:translateY(0) scale(1)}92%{opacity:1;transform:translateY(0) scale(1)}100%{opacity:0;transform:translateY(-4px) scale(.98)}}
@keyframes kenburns{0%{transform:scale(1.0)}100%{transform:scale(1.05)}}
@keyframes beat{0%,100%{scale:1}50%{scale:1.05}}
"""
    + _guide_css()
)


VOICE_PRESETS = {
    "female": ("ko-KR-SunHiNeural", "+10%", "+0Hz", "highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=120,loudnorm=I=-16:TP=-1.5:LRA=11"),
    "male": ("ko-KR-HyunsuMultilingualNeural", "+8%", "+0Hz", "highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=120,loudnorm=I=-16:TP=-1.5:LRA=11"),
    "male_classic": ("ko-KR-InJoonNeural", "+10%", "+0Hz", "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11"),
    "suri": ("ko-KR-SunHiNeural", "+12%", "+0Hz", "highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=120,loudnorm=I=-16:TP=-1.5:LRA=11"),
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


def resolve_bgm(post, c, bgm_arg=None):
    raw = bgm_arg if bgm_arg is not None else c.get("bgm")
    if not raw:
        for ext in ("mp3", "wav", "m4a", "aac"):
            cand = post / f"bgm.{ext}"
            if cand.exists():
                return "file", cand
        return "none", None
    val = str(raw).strip()
    if val.lower() in ("none", "silent", "off", "mute"):
        return "none", None
    for cand in (pathlib.Path(val), post / val, R.ROOT / val, R.ROOT / "assets" / "bgm" / val):
        if cand.exists() and cand.is_file():
            return "file", cand.resolve()
    raise FileNotFoundError(f"BGM file not found: {val}")


def prog(i, n, dur):
    segs = "".join(
        '<span><i style="width:100%"></i></span>'
        if k < i
        else (f'<span><i style="animation:grow {dur}s linear both"></i></span>' if k == i else "<span></span>")
        for k in range(n)
    )
    return f'<div class="prog">{segs}</div>'


def hdr(c, pal):
    spark = G.spark_svg(pal["accent"])
    mascot_uri = G._mascot_uri(c)
    av = f'<img src="{mascot_uri}" alt="Suri" style="width:46px;height:46px;border-radius:50%;object-fit:cover;border:2px solid var(--accent);margin-right:10px">' if mascot_uri else ""
    return f'<div class="hdr"><div class="brand" style="display:inline-flex;align-items:center;font-size:28px;color:var(--ink)">{av}{spark}<b>AI</b> SULAB</div><div class="cat">{esc(c.get("category", "AI GUIDE"))}</div></div>'


def scene_hook(s, c, i, n, dur, pal):
    layers = G._cover_layers(c)[:3]
    icon = s.get("icon", "✦")
    art_uri = G._cover_art_uri(s, c)
    subtitle = G.strip_hl(s.get("subtitle") or "")
    if art_uri:
        mini_html = "".join(
            f"""<div class="cover-layer" style="--at:{0.3 + idx * 0.55:.2f}s;padding:18px 24px;border-radius:20px;gap:16px">
              <div class="lnum" style="width:46px;height:46px;border-radius:13px;font-size:22px">{num}</div>
              <div style="flex:1;min-width:0;font-weight:800;font-size:28px;line-height:1.2;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{esc(ttl)}</div>
              <div class="lstat" style="font-size:19px;padding:7px 14px">{esc(tag[:16])}</div>
            </div>"""
            for idx, (num, ttl, tag) in enumerate(layers[:2])
        )
        middle = f"""
      <div style="position:absolute;left:64px;right:64px;top:730px;display:flex;flex-direction:column;gap:20px">
        <div style="width:100%;height:460px;border-radius:30px;overflow:hidden;border:2px solid var(--border);box-shadow:0 22px 54px #00000018">
          <img src="{art_uri}" alt="cover" style="width:100%;height:100%;object-fit:cover;animation:kenburns {dur:.2f}s ease-out both">
        </div>
        {mini_html}
        <div class="src" style="margin-top:4px">{esc(c.get('source',''))}</div>
      </div>"""
    else:
        layer_html = "".join(
            f"""<div class="cover-layer" style="--at:{0.4 + idx * 0.85:.2f}s;padding:24px 28px">
              <div class="lnum">{num}</div>
              <div style="flex:1;font-weight:800;font-size:34px;line-height:1.25;color:var(--ink)">{esc(ttl)}</div>
              <div class="lstat">{esc(tag[:16])}</div>
            </div>"""
            for idx, (num, ttl, tag) in enumerate(layers)
        )
        middle = f"""
      <div style="position:absolute;left:64px;right:64px;top:790px;display:flex;flex-direction:column;gap:22px">
        <div style="font:700 22px Consolas,Menlo,monospace;color:var(--muted);letter-spacing:.08em">STRUCTURE · {len(layers)} KEY STEPS</div>
        {layer_html}
        <div class="src" style="margin-top:12px">{esc(c.get('source',''))}</div>
      </div>"""
    return f"""<div class="reel-root" style="{G.theme_vars(pal)}">
      <div class="pat"></div>
      {prog(i, n, dur)}{hdr(c, pal)}
      <div style="position:absolute;left:64px;right:64px;top:305px">
        <div style="display:inline-flex;align-items:center;gap:14px;margin-bottom:20px">
          <span style="display:inline-flex;align-items:center;justify-content:center;width:54px;height:54px;border-radius:16px;background:var(--surface);border:1.5px solid var(--border);font-size:30px">{icon}</span>
          <span style="font:700 22px Consolas,Menlo,monospace;color:var(--muted);letter-spacing:.08em">{pal['label']}</span>
        </div>
        <div style="font-weight:900;font-size:86px;line-height:1.14;letter-spacing:-.045em;color:var(--ink)">{G.hl(s.get('title',''))}</div>
        {f'<div style="font-weight:600;font-size:32px;color:var(--body);margin-top:20px;line-height:1.45">{esc(subtitle)}</div>' if subtitle else ''}
      </div>
      {middle}
    </div>"""


def scene_body(s, c, i, n, dur, pal):
    vis_key = s.get("visual", "steps")
    if vis_key in G.DEMOS:
        stage = f'<div style="position:absolute;left:32px;right:32px;top:36px;bottom:36px">{G.DEMOS[vis_key](s)}</div>'
    elif vis_key in R.VISUALS:
        stage = f'<div class="visual" style="height:740px">{R.VISUALS[vis_key]()}</div>'
    else:
        stage = f'<div style="position:absolute;left:32px;right:32px;top:36px;bottom:36px">{G.d_steps(s)}</div>'
    lines = [l for l in str(s.get("body", "")).split("\n") if l.strip()]
    body_html = " ".join(G.hl(l) for l in lines[:-1]) + (f' <b style="color:var(--ink)">{G.hl(lines[-1])}</b>' if lines else "")
    step_num = i
    total_body = max(1, n - 2)
    return f"""<div class="reel-root" style="{G.theme_vars(pal)}">
      <div class="pat"></div>
      {prog(i, n, dur)}{hdr(c, pal)}
      <div class="vbox"><div class="pat"></div>{stage}</div>
      <div class="txt">
        <div class="u step" style="animation-delay:.12s">{step_num:02d} / {total_body:02d}</div>
        <div class="u t1" style="animation-delay:.22s">{G.hl(s.get('title',''))}</div>
        <div class="u b1" style="animation-delay:.38s">{body_html}</div>
        <div class="u src" style="animation-delay:.55s">{esc(s.get('source', c.get('source','')))}</div>
      </div>
    </div>"""


def scene_cta(s, c, i, n, dur, pal):
    lines = [l for l in str(s.get("body", "")).split("\n") if l.strip()]
    kw = c.get("dm_keyword")
    dm = (
        f"""<div class="u" style="animation-delay:.7s;margin-top:46px;background:var(--surface);border:2px solid var(--border);border-radius:28px;padding:28px 34px;display:flex;align-items:center;gap:20px;box-shadow:0 16px 40px #00000010">
      <div style="font-size:38px">💬</div><div style="flex:1;font-size:34px;font-weight:700;color:var(--body)">댓글에 <span style="color:var(--accent);border:2px solid var(--accent);background:var(--accent-soft);border-radius:12px;padding:2px 14px">{esc(kw)}</span></div>
      <div class="pill" style="background:var(--accent);color:var(--accent-ink);font-size:24px">DM 발송</div></div>"""
        if kw
        else ""
    )
    return f"""<div class="reel-root" style="{G.theme_vars(pal)}">
      <div class="pat"></div>
      {prog(i, n, dur)}{hdr(c, pal)}
      <div style="position:absolute;left:68px;right:68px;top:340px">
        <div class="pill" style="background:var(--accent-soft);color:var(--accent);border:1.5px solid var(--border);margin-bottom:26px">SAVE &amp; APPLY</div>
        <div class="u" style="animation-delay:.1s;font-weight:900;font-size:102px;line-height:1.12;letter-spacing:-.045em;color:var(--ink)">{G.hl(s.get('title',''))}</div>
        <div class="u" style="animation-delay:.35s;font-weight:600;font-size:40px;line-height:1.55;color:var(--body);margin-top:44px">{'<br>'.join(esc(l) for l in lines[:3])}</div>
        {dm}
        <div class="u" style="animation-delay:.95s;margin-top:44px;display:inline-block;background:var(--accent);color:var(--accent-ink);font-weight:900;font-size:40px;padding:18px 38px;border-radius:60px"><span style="display:inline-block;animation:beat 1s ease-in-out 1.8s infinite">+ 팔로우 AI SULAB</span></div>
        <div class="u" style="animation-delay:1.15s;font-weight:600;font-size:30px;color:var(--muted);margin-top:28px">매일 실전 AI 툴 · 워크플로우</div>
      </div>
    </div>"""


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
    t_clean = G.strip_hl(s.get("title", ""))
    b_lines = [G.strip_hl(l) for l in str(s.get("body", "")).split("\n") if l.strip()]
    items = []
    if t_clean:
        items.append({"say": t_clean, "sub": t_clean, "hl": ""})
    if b_lines:
        items.append({"say": b_lines[0], "sub": b_lines[0], "hl": ""})
    return items or [{"say": "AI SULAB 가이드", "sub": "AI SULAB 가이드", "hl": ""}]


_EMOJI_SYMBOL_RE = re.compile(
    r"[\U0001F000-\U0001FAFF\u2600-\u27BF\u2300-\u23FF\u2B00-\u2BFF\u2190-\u21FF\u25A0-\u25FF\uFE0E\uFE0F\u200D\u20E3]+"
)


def _clean_sub_text(text):
    """자막용 정제: 이모지·기호 제거해 깔끔한 한 줄 자막 유지."""
    cleaned = _EMOJI_SYMBOL_RE.sub("", str(text or ""))
    return re.sub(r"\s+", " ", cleaned).strip()


def _clean_tts_text(text):
    """TTS 발화용 정제: 이모지·특수기호·중복 영문 괄호를 자연스러운 한국어 구어체로 변환.
    예: '📋' -> 제거(클립보드 낭독 방지), '서브에이전트(Subagents)' -> '서브에이전트',
        'A · B' -> 'A, B', '제목: 내용' -> '제목, 내용', '@ai.sulab' -> '에이아이 수랩'.
    """
    t = G.strip_hl(text or "")
    t = _EMOJI_SYMBOL_RE.sub(" ", t)
    # Remove redundant English gloss inside parentheses right after Korean word
    t = re.sub(r"(?<=[가-힣])\s*\([A-Za-z0-9._\-\s/·+]+\)", "", t)
    # Brand & common tech shorthand read naturally in Korean
    t = re.sub(r"@ai\.sulab\b", "에이아이 수랩", t, flags=re.I)
    t = re.sub(r"\bAI\s*SULAB\b", "에이아이 수랩", t, flags=re.I)
    t = re.sub(r"\.md\b", " 마크다운", t, flags=re.I)
    t = re.sub(r"\bYAML\b", "야믈", t, flags=re.I)
    # Punctuation & symbols that Edge-TTS reads awkwardly ("플러스", "콜론", "점")
    t = re.sub(r"\s*\+\s*", " 그리고 ", t)
    t = re.sub(r"\s*[·•・|]\s*", ", ", t)
    t = re.sub(r"(?<!\d):(?!\d)\s*", ", ", t)
    t = re.sub(r"[“”\"'`~*#<>]", " ", t)
    t = re.sub(r"\s*,\s*,+", ", ", t)
    t = re.sub(r"\s+", " ", t).strip(" ,")
    return t


def _karaoke_chunks(text, start_t, end_t):
    """문장을 2~4단어 묶음으로 쪼개고 0.7~1.4초 단위로 현재 읽는 핵심어를 강조하는 노래방식 자막 큐."""
    clean = _clean_sub_text(text)
    words = clean.split()
    if not words:
        return []
    groups = []
    cur = []
    for w in words:
        cand = " ".join(cur + [w])
        if cur and (len(cur) >= 3 or len(cand) > 15):
            groups.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        groups.append(cur)
    total_chars = max(1, sum(len("".join(g)) for g in groups))
    span = max(0.45, end_t - start_t)
    t = start_t
    out = []
    for g in groups:
        gdur = max(0.35, span * (len("".join(g)) / total_chars))
        # Highlight the last/most informative word inside each 2~3 word chunk
        hi_idx = max(range(len(g)), key=lambda k: len(g[k]))
        rendered = " ".join(
            f'<span class="kw-hi">{esc(w)}</span>' if k == hi_idx else esc(w)
            for k, w in enumerate(g)
        )
        out.append((t, min(end_t, t + gdur), rendered))
        t += gdur
    return out


def voice_sub_html(cues):
    if not cues:
        return ""
    items = []
    for st, en, sub, hl_kw in cues:
        chunks = _karaoke_chunks(sub, st, en)
        if not chunks:
            continue
        for cst, cen, rendered in chunks:
            dur = max(0.25, cen - cst)
            items.append(f'<div class="voice-sub" style="--s:{cst:.3f}s;--d:{dur:.3f}s">{rendered}</div>')
    return f'<div class="voice-sub-wrap">{"".join(items)}</div>'


async def _synth_all(td, slides, voice_spec):
    import edge_tts
    vdir = pathlib.Path(td) / "voice"
    vdir.mkdir(exist_ok=True)
    lead, gap, tail = 0.10, 0.18, 0.26
    results = []
    for i, s in enumerate(slides):
        spec = (VOICE_PRESETS["suri"] if s.get("type") in ("cover", "cta") else VOICE_PRESETS["female"]) if voice_spec[0] == "suri_hybrid" else voice_spec
        vname, rate, pitch, extra_af = spec
        items = slide_narration_items(s)
        cues = []
        chunks = [np.zeros((int(SR * lead), 2), dtype=np.int16)]
        cur = lead
        for j, it in enumerate(items):
            say_text = _clean_tts_text(it["say"])
            if not say_text:
                continue
            mp3 = vdir / f"s{i}_{j}.mp3"
            wav = vdir / f"s{i}_{j}.wav"
            last_err = None
            for _ in range(3):
                try:
                    await asyncio.wait_for(edge_tts.Communicate(say_text, voice=vname, rate=rate, pitch=pitch).save(str(mp3)), timeout=45)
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
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-af", af, "-ar", str(SR), "-ac", "2", "-sample_fmt", "s16", str(wav)],
                check=True,
            )
            with wave.open(str(wav), "rb") as wf:
                raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).reshape(-1, 2)
            dur = len(raw) / SR
            cues.append((cur, cur + dur + 0.06, it["sub"], it["hl"]))
            chunks.append(raw)
            cur += dur
            if j < len(items) - 1:
                chunks.append(np.zeros((int(SR * gap), 2), dtype=np.int16))
                cur += gap
        chunks.append(np.zeros((int(SR * tail), 2), dtype=np.int16))
        cur += tail
        results.append((max(2.6, round(cur, 2)), np.vstack(chunks), cues))
    return results


def scenes(c, pal, dur_overrides=None):
    sl = c["slides"]
    n = len(sl)
    durs = {"cover": 4.2, "cta": 5.5}
    out = []
    for i, s in enumerate(sl):
        d = dur_overrides[i] if dur_overrides else (durs.get(s["type"]) or round(max(5.0, 4.4 + len(s.get("body", "")) / 35), 1))
        fn = {"cover": scene_hook, "cta": scene_cta}.get(s["type"], scene_body)
        out.append((d, fn(s, c, i, n, d, pal)))
    return out


def render_scene(pg, html_doc, path, dur, td, idx):
    hp = pathlib.Path(td) / f"s{idx}.html"
    hp.write_text(html_doc, encoding="utf-8")
    pg.goto(hp.resolve().as_uri())
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(200)
    fdir = pathlib.Path(td) / f"f{idx}"
    fdir.mkdir()
    total = int(round((dur + XF) * FPS))
    for f in range(total):
        t = (f / FPS) * 1000
        pg.evaluate(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={t}}})")
        pg.screenshot(path=str(fdir / f"{f:04d}.jpg"), type="jpeg", quality=92)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(fdir / "%04d.jpg"),
         "-vf", "scale=in_range=full:out_range=limited,format=yuv420p",
         "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-color_range", "tv", str(path)],
        check=True,
    )


def main(post_dir, bgm=None, voice=None, out_name="reel.mp4"):
    import html as _html
    globals()["html"] = _html
    post = pathlib.Path(post_dir)
    c = json.loads((post / "content.json").read_text(encoding="utf-8"))
    c["_post_dir"] = str(post.resolve())
    pal = G.resolve_palette(c)
    bgm_mode, bgm_path = resolve_bgm(post, c, bgm_arg=bgm)
    voice_spec = resolve_voice(c, voice_arg=voice)
    bgm_volume = float(c.get("bgm_volume", 0.14 if voice_spec else 0.35))
    out_mp4 = post / out_name
    with tempfile.TemporaryDirectory() as td:
        voice_data = asyncio.run(_synth_all(td, c["slides"], voice_spec)) if voice_spec else None
        dur_overrides = [vd[0] for vd in voice_data] if voice_data else None
        sc = scenes(c, pal, dur_overrides=dur_overrides)
        with sync_playwright() as p:
            b = R.launch_browser(p)
            pg = b.new_page(viewport={"width": W, "height": H})
            clips = []
            for idx, (d, body_html) in enumerate(sc):
                if voice_data:
                    body_html += voice_sub_html(voice_data[idx][2])
                doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body_html}</body></html>"
                cp = pathlib.Path(td) / f"c{idx}.mp4"
                render_scene(pg, doc, cp, d, td, idx)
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
                w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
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
        else:
            audio_inputs = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            audio_map = f"{audio_idx}:a"

        fc.append(f"[{prev}]scale=in_range=limited:out_range=limited,format=yuv420p[vout]")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", *inputs, *audio_inputs,
             "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", audio_map,
             "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p", "-color_range", "tv", "-r", str(FPS),
             "-b:v", "6M", "-maxrate", "7M", "-bufsize", "14M", "-g", "60", "-x264-params", "open-gop=0",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart",
             str(out_mp4)],
            check=True,
        )
    if out_name == "reel.mp4":
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.0", "-i", str(out_mp4), "-frames:v", "1", "-q:v", "2",
             str(post / "reel_cover.jpg")],
            check=True,
        )
    vlabel = voice_spec[0] if voice_spec else "none"
    print(f"reel: {out_mp4} ({total:.1f}s, palette={pal['name']}, voice={vlabel}, bgm={bgm_mode})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("post_dir", help="posts/<게시물 폴더>")
    ap.add_argument("--bgm", default=None, help="무음(none) 또는 지정 음원 파일 경로")
    ap.add_argument("--voice", default=None, help="내레이션 음성: suri, suri_hybrid, female, male, edge-tts 음성명, none")
    ap.add_argument("--out", default="reel.mp4", help="출력 파일명 (기본 reel.mp4)")
    args = ap.parse_args()
    main(args.post_dir, bgm=args.bgm, voice=args.voice, out_name=args.out)
