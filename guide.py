"""AI SULAB 멀티 테마 가이드·뉴스 캐러셀 렌더러 (DgpstZ0EgiS 구조 + 5종 멀티 테마).

- 검정+라임 이모지 박스 고정을 해제하고 5종 고가독성 멀티 테마(editorial, blueprint, clean, studio, midnight) 지원
- 표지(cover)는 0.00초 첫 프레임부터 제목·전체 구조 맵이 100% 보이도록 고정해 인스타 그리드 백지 썸네일 원천 방지
- 표지 중앙에는 이모지 1개 대신 본문 슬라이드 흐름을 압축한 '전체 구조 레이어 카드'를 자동 배치해 한눈에 스토리 전달
- 제목·본문에서 ==핵심어== 로 감싼 부분은 테마 포인트 컬러로 강조
- 본문 시연 부품: prompt, steps, chat, window, stat (기존 content.json 100% 호환)
"""
import hashlib
import pathlib
import re
from render import FONTS, ROOT, esc

PALETTES = {
    "editorial": {
        "name": "editorial",
        "label": "EDITORIAL GUIDE",
        "dark": False,
        "bg": "#FAF7F2",
        "surface": "#FFFFFF",
        "surface_alt": "#F3ECE3",
        "ink": "#1C1917",
        "body": "#44403C",
        "muted": "#78716C",
        "accent": "#E85D2A",
        "accent_soft": "#FDE6DC",
        "accent_ink": "#FFFFFF",
        "border": "#E2D5C8",
        "grid": "#7A543E12",
    },
    "blueprint": {
        "name": "blueprint",
        "label": "FIELD MANUAL",
        "dark": False,
        "bg": "#F6F3EC",
        "surface": "#FFFFFF",
        "surface_alt": "#EDF1F5",
        "ink": "#1C2630",
        "body": "#43525F",
        "muted": "#64748B",
        "accent": "#2563EB",
        "accent_soft": "#DCE8F7",
        "accent_ink": "#FFFFFF",
        "border": "#C5D2DD",
        "grid": "#31567714",
    },
    "clean": {
        "name": "clean",
        "label": "CLEAN STUDIO",
        "dark": False,
        "bg": "#FFFFFF",
        "surface": "#FAFAFC",
        "surface_alt": "#F3F0FF",
        "ink": "#16161D",
        "body": "#444454",
        "muted": "#6E6E85",
        "accent": "#6D28D9",
        "accent_soft": "#EDE9FE",
        "accent_ink": "#FFFFFF",
        "border": "#DFDCEB",
        "grid": "#4C1D950f",
    },
    "studio": {
        "name": "studio",
        "label": "AI BRIEFING",
        "dark": False,
        "bg": "#F1F6FD",
        "surface": "#FFFFFF",
        "surface_alt": "#E5EFFB",
        "ink": "#0F172A",
        "body": "#334155",
        "muted": "#64748B",
        "accent": "#0284C7",
        "accent_soft": "#DBEAFE",
        "accent_ink": "#FFFFFF",
        "border": "#C3D7EC",
        "grid": "#0369A112",
    },
    "midnight": {
        "name": "midnight",
        "label": "DEV MODE",
        "dark": True,
        "bg": "#0E1117",
        "surface": "#161B22",
        "surface_alt": "#1F2630",
        "ink": "#F8FAFC",
        "body": "#CBD5E1",
        "muted": "#94A3B8",
        "accent": "#F97316",
        "accent_soft": "#3B1E0D",
        "accent_ink": "#FFFFFF",
        "border": "#2D3748",
        "grid": "#ffffff0f",
    },
}

PILLAR_ROTATION = {
    "NEWS": ("studio", "blueprint"),
    "WEEKLY": ("studio", "editorial"),
    "GUIDE": ("editorial", "blueprint"),
    "PROMPT": ("clean", "editorial"),
    "WORKFLOW": ("blueprint", "clean"),
}


def resolve_palette(c):
    c = c or {}
    for key in ("palette", "theme"):
        val = str(c.get(key, "")).strip().lower()
        if val == "light":
            return PALETTES["blueprint"]
        if val in PALETTES:
            return PALETTES[val]
    pillar = str(c.get("pillar", "")).strip().upper()
    choices = PILLAR_ROTATION.get(pillar, ("editorial", "blueprint", "clean", "studio"))
    seed = str(c.get("id") or c.get("category") or "ai-sulab")
    idx = int(hashlib.md5(seed.encode("utf-8")).hexdigest(), 16) % len(choices)
    return PALETTES[choices[idx]]


def spark_svg(color):
    return (
        '<svg viewBox="0 0 24 24" style="width:.95em;height:.95em;vertical-align:-.12em;margin-right:.45em">'
        f'<path d="M12 0 L14.2 9.8 L24 12 L14.2 14.2 L12 24 L9.8 14.2 L0 12 L9.8 9.8 Z" fill="{color}"/></svg>'
    )


def strip_hl(t):
    return re.sub(r"==(.+?)==", r"\1", str(t or "")).replace("\n", " ").strip()


def hl(t):
    """==말== → 테마 포인트 강조. 줄바꿈 유지."""
    t = esc(str(t or ""))
    return re.sub(r"==(.+?)==", lambda m: f'<span class="hl">{m.group(1)}</span>', t)


def theme_vars(pal):
    return (
        f"--bg:{pal['bg']};--surface:{pal['surface']};--surface-alt:{pal['surface_alt']};"
        f"--ink:{pal['ink']};--body:{pal['body']};--muted:{pal['muted']};"
        f"--accent:{pal['accent']};--accent-soft:{pal['accent_soft']};--accent-ink:{pal['accent_ink']};"
        f"--border:{pal['border']};--grid:{pal['grid']}"
    )


CSS = FONTS + """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;font-family:P,'Malgun Gothic','Apple SD Gothic Neo',sans-serif;
  background:var(--bg,#FAF7F2);color:var(--ink,#1C1917);overflow:hidden;word-break:keep-all;-webkit-font-smoothing:antialiased}
.pat{position:absolute;inset:0;background-image:linear-gradient(var(--grid,#7A543E12) 1px,transparent 1px),linear-gradient(90deg,var(--grid,#7A543E12) 1px,transparent 1px);background-size:54px 54px;pointer-events:none}
.frame{position:absolute;inset:16px;border:1.5px solid var(--border,#E2D5C8);border-radius:18px;pointer-events:none;z-index:2;opacity:.75}
.hl{background:linear-gradient(transparent 54%,var(--accent-soft,#FDE6DC) 54%,var(--accent-soft,#FDE6DC) 95%,transparent 95%);color:var(--accent,#E85D2A);padding:0 5px;font-weight:900}
.hl-pill{background:var(--accent,#E85D2A);color:var(--accent-ink,#fff);padding:2px 14px;border-radius:14px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.brand{font-weight:800;letter-spacing:.16em;font-size:22px;color:var(--ink,#1C1917)}
.brand b{color:var(--accent,#E85D2A)}
.sheet-meta{position:absolute;left:42px;top:36px;font:600 17px Consolas,Menlo,monospace;color:var(--muted,#78716C);letter-spacing:.06em;z-index:5}
.numc{width:82px;height:82px;border-radius:22px;background:var(--accent,#E85D2A);color:var(--accent-ink,#fff);font-weight:900;font-size:40px;display:flex;align-items:center;justify-content:center;flex-shrink:0;box-shadow:0 12px 26px #00000018}
.ttl{font-weight:900;font-size:62px;line-height:1.18;letter-spacing:-.035em;color:var(--ink,#1C1917)}
.sub{display:inline-block;margin-top:18px;background:var(--accent-soft,#FDE6DC);color:var(--ink,#1C1917);border:1.5px solid var(--border,#E2D5C8);font-weight:800;font-size:25px;padding:9px 22px;border-radius:14px}
.sub b{color:var(--accent,#E85D2A)}
.stage{position:absolute;left:60px;right:60px;top:395px;height:555px}
.win{position:absolute;inset:0;background:var(--surface,#fff);border-radius:28px;box-shadow:0 24px 60px #00000014;border:1.5px solid var(--border,#E2D5C8);overflow:hidden}
.bar{height:58px;background:var(--surface-alt,#F3ECE3);border-bottom:1.5px solid var(--border,#E2D5C8);display:flex;align-items:center;padding:0 24px;gap:10px}
.bar i{width:14px;height:14px;border-radius:50%;background:var(--border,#E2D5C8);display:block}
.bar span{margin-left:14px;font-weight:700;font-size:21px;color:var(--muted,#78716C)}
.demo{position:absolute;right:20px;top:-42px;font-size:19px;font-weight:600;color:var(--muted,#78716C)}
.txt{position:absolute;left:72px;right:72px;top:990px;font-weight:500;font-size:30px;line-height:1.58;color:var(--body,#44403C)}
.txt .last{display:block;font-weight:800;color:var(--ink,#1C1917);margin-top:8px}
.txt .last:before{content:"→ ";color:var(--accent,#E85D2A)}
.foot{position:absolute;left:72px;right:72px;bottom:44px;display:flex;justify-content:space-between;align-items:center;gap:18px;font-size:20px;color:var(--muted,#78716C);font-weight:500;z-index:5}
.foot>span:first-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.foot .brand{white-space:nowrap;flex-shrink:0}
.mascot-chip{width:54px;height:54px;border-radius:50%;object-fit:cover;border:2px solid var(--accent,#E85D2A);box-shadow:0 6px 16px #00000018;background:var(--surface,#fff);flex-shrink:0}
.hero-art{width:100%;height:420px;border-radius:28px;overflow:hidden;border:2px solid var(--border,#E2D5C8);box-shadow:0 22px 54px #00000018;position:relative;background:var(--surface,#fff)}
.hero-art img{width:100%;height:100%;object-fit:cover;display:block}
.cmp-strike{text-decoration:line-through;text-decoration-thickness:3px;text-decoration-color:#DC262699;opacity:.72}
.win.dark-term .hl{background:rgba(251,191,36,.18);color:#FBBF24;padding:0 6px;border-radius:6px}
.swipe{position:absolute;right:40px;top:36px;z-index:6;display:inline-flex;align-items:center;gap:10px;font-weight:800;border-radius:40px;background:var(--ink,#1C1917);color:var(--bg,#FAF7F2);font-size:23px;padding:11px 22px}
.swipe i{font-style:normal;color:var(--accent,#E85D2A);display:inline-block;animation:nudge 1s ease-in-out infinite}
.pill{display:inline-block;padding:10px 22px;border-radius:40px;font-weight:800;font-size:23px}
.cover-layer{display:flex;align-items:center;gap:22px;background:var(--surface,#fff);border:2px solid var(--border,#E2D5C8);border-radius:24px;padding:24px 28px;box-shadow:0 12px 30px #0000000a;animation:layer-glow 1.1s ease-in-out var(--at,0.4s) both}
.cover-layer .lnum{width:56px;height:56px;border-radius:16px;background:var(--accent-soft,#FDE6DC);color:var(--accent,#E85D2A);font-weight:900;font-size:26px;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.cover-layer .lstat{margin-left:auto;font-size:20px;font-weight:800;color:var(--accent,#E85D2A);background:var(--accent-soft,#FDE6DC);padding:8px 16px;border-radius:12px;white-space:nowrap}
@keyframes layer-glow{0%{border-color:var(--border,#E2D5C8);transform:scale(1)}35%{border-color:var(--accent,#E85D2A);transform:scale(1.018);box-shadow:0 16px 36px #00000016}100%{border-color:var(--accent,#E85D2A);transform:scale(1)}}
@keyframes up{from{opacity:0;translate:0 36px}to{opacity:1;translate:0 0}}
@keyframes pop{0%{opacity:0;scale:.86}70%{opacity:1;scale:1.03}100%{opacity:1;scale:1}}
@keyframes float{0%,100%{translate:0 0}50%{translate:0 -10px}}
@keyframes nudge{0%,100%{translate:0 0}50%{translate:10px 0}}
@keyframes type{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0 0 0 0)}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes check{from{scale:0}to{scale:1}}
@keyframes press{0%,100%{scale:1}50%{scale:.93}}
.u{animation:up .65s cubic-bezier(.2,.8,.2,1) both}
.p{animation:pop .65s cubic-bezier(.2,.8,.2,1) both}
"""


# ---------- 시연 부품 ----------
def bar(app):
    return f'<div class="bar"><i></i><i></i><i></i><span>{esc(app)}</span></div>'


def d_prompt(s):
    lines = esc(s.get("prompt", ""))
    return f"""<div class="win p" style="animation-delay:.25s">{bar(s.get('app','Claude'))}
      <div style="padding:36px 42px">
        <div style="font-weight:700;font-size:23px;color:var(--muted)">📋 복사해서 붙여 넣기</div>
        <div style="margin-top:20px;background:var(--surface-alt);border:1.5px solid var(--border);border-radius:20px;padding:28px 32px;font-size:30px;font-weight:600;line-height:1.55;min-height:240px;color:var(--ink)">
          <div style="animation:type 2.4s steps(8) .8s both">{lines}<span style="display:inline-block;width:3px;height:34px;background:var(--accent);vertical-align:-6px;margin-left:4px;animation:blink 1s infinite"></span></div></div>
        <div style="display:flex;justify-content:flex-end;gap:14px;margin-top:24px">
          <div class="pill" style="background:var(--surface-alt);color:var(--body);border:1px solid var(--border)">⌘C 복사</div>
          <div class="pill" style="background:var(--accent);color:var(--accent-ink);animation:press .5s 3.2s both">보내기 ↑</div></div>
      </div></div>"""


def d_steps(s):
    items = "".join(
        f"""<div class="u" style="animation-delay:{.55+k*.55}s;display:flex;align-items:center;gap:22px;padding:22px 26px;border-radius:20px;background:var(--surface-alt);border:1.5px solid var(--border);margin-bottom:16px">
          <div style="width:48px;height:48px;border-radius:14px;background:var(--accent);color:var(--accent-ink);display:flex;align-items:center;justify-content:center;font-weight:900;font-size:26px;flex-shrink:0;animation:check .4s {.95+k*.55}s both">✓</div>
          <div style="font-weight:700;font-size:30px;color:var(--ink)">{hl(t)}</div></div>"""
        for k, t in enumerate(s.get("steps", [])[:4])
    )
    return f'<div class="win p" style="animation-delay:.25s">{bar(s.get("app","설정"))}<div style="padding:30px 36px">{items}</div></div>'


def d_chat(s):
    out = []
    for k, (who, t) in enumerate(s.get("chat", [])[:4]):
        me = who == "me"
        bg = "var(--surface-alt)" if me else "var(--ink)"
        fg = "var(--ink)" if me else "var(--bg)"
        out.append(
            f"""<div class="u" style="animation-delay:{.55+k*.7}s;display:flex;justify-content:{'flex-end' if me else 'flex-start'};margin-bottom:18px">
          <div style="max-width:740px;font-size:28px;font-weight:600;line-height:1.5;padding:18px 26px;border-radius:{'24px 24px 6px 24px' if me else '24px 24px 24px 6px'};background:{bg};color:{fg};border:1.5px solid var(--border)">{'' if me else '<span style="color:var(--accent);font-weight:900">✦ </span>'}{hl(t)}</div></div>"""
        )
    return f'<div class="win p" style="animation-delay:.25s">{bar(s.get("app","Claude"))}<div style="padding:30px 36px">{"".join(out)}</div></div>'


def d_window(s):
    menu = "".join(
        f'<div style="padding:16px 20px;border-radius:14px;font-weight:700;font-size:25px;margin-bottom:8px;{"background:var(--accent);color:var(--accent-ink);animation:pop .5s 1.0s both" if k == s.get("pick", 0) else "color:var(--muted)"}">{esc(m)}</div>'
        for k, m in enumerate(s.get("menu", [])[:6])
    )
    panel = "".join(
        f'<div class="u" style="animation-delay:{1.4+k*.4}s;background:var(--surface-alt);border:1px solid var(--border);border-radius:16px;padding:20px 24px;font-size:26px;font-weight:600;color:var(--ink);margin-bottom:14px">{hl(p)}</div>'
        for k, p in enumerate(s.get("panel", [])[:4])
    )
    return f"""<div class="win p" style="animation-delay:.25s">{bar(s.get('app','Claude'))}
      <div style="display:flex;height:calc(100% - 58px)"><div style="width:290px;border-right:1.5px solid var(--border);padding:24px 18px">{menu}</div>
      <div style="flex:1;padding:30px 32px">{panel}</div></div></div>"""


def d_stat(s):
    chips = "".join(
        f'<div class="pill u" style="animation-delay:{1.4+k*.25}s;background:{"var(--accent)" if k==0 else "var(--surface-alt)"};color:{"var(--accent-ink)" if k==0 else "var(--ink)"};border:1px solid var(--border)">{esc(ch)}</div>'
        for k, ch in enumerate(s.get("chips", [])[:3])
    )
    return f"""<div class="win p" style="animation-delay:.25s;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:24px">
      <div style="font-weight:700;font-size:28px;color:var(--muted)">{esc(s.get('label',''))}</div>
      <div style="display:flex;align-items:baseline;gap:12px;margin-top:8px"><span class="p" style="animation-delay:.7s;font-weight:900;font-size:196px;letter-spacing:-.06em;line-height:1;color:var(--accent)">{esc(s.get('stat',''))}</span><span style="font-weight:800;font-size:52px;color:var(--ink)">{esc(s.get('unit',''))}</span></div>
      <div style="display:flex;gap:14px;margin-top:28px;flex-wrap:wrap;justify-content:center">{chips}</div></div>"""


def _resolve_img_uri(c, rel):
    if not rel:
        return ""
    s = str(rel).strip()
    if s.startswith(("http://", "https://", "file://", "data:")):
        return s
    cand = []
    if c and c.get("_post_dir"):
        cand.append(pathlib.Path(c["_post_dir"]) / s)
    cand.append(ROOT / s)
    cand.append(pathlib.Path(s))
    for p in cand:
        try:
            if p.exists() and p.is_file():
                return p.resolve().as_uri()
        except OSError:
            pass
    return ""


def _mascot_uri(c):
    if c and c.get("mascot") is False:
        return ""
    return _resolve_img_uri(c, (c or {}).get("mascot_image") or "assets/mascot/suri.png")


def _cover_art_uri(s, c):
    rel = s.get("cover_image") or s.get("image") or (c or {}).get("cover_image")
    return _resolve_img_uri(c, rel)


def d_compare(s):
    before_lbl = esc(s.get("before_label", "기존 방식 (뻔한 요청)"))
    before_txt = esc(s.get("before", "그냥 알아서 잘 정리해 줘"))
    before_note = esc(s.get("before_note", "맥락이 섞여 매번 다시 지시"))
    after_lbl = esc(s.get("after_label", "고도화 방식 (전담 역할)"))
    after_txt = hl(s.get("after", "읽기 전용 전담 직원에게 맡겨 ==핵심 3줄==만 보고"))
    after_note = esc(s.get("after_note", "독립 창 처리 · 결과 품질 일정"))
    return f"""<div class="win p" style="animation-delay:.2s">{bar(s.get('app','Before vs After'))}
      <div style="padding:26px 34px;display:flex;flex-direction:column;gap:18px;height:calc(100% - 58px);justify-content:center">
        <div class="u" style="animation-delay:.35s;background:var(--surface-alt);border:1.5px solid var(--border);border-radius:22px;padding:24px 28px">
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
            <span style="font-weight:800;font-size:21px;color:var(--muted)">✕ {before_lbl}</span>
            <span style="font-size:19px;font-weight:700;color:#B91C1C;background:#FEE2E2;padding:5px 14px;border-radius:10px">{before_note}</span>
          </div>
          <div class="cmp-strike" style="font-size:30px;font-weight:700;line-height:1.4;color:var(--body)">“{before_txt}”</div>
        </div>
        <div style="display:flex;justify-content:center;margin:-6px 0">
          <div style="width:44px;height:44px;border-radius:50%;background:var(--ink);color:var(--bg);display:flex;align-items:center;justify-content:center;font-weight:900;font-size:22px">↓</div>
        </div>
        <div class="u" style="animation-delay:.85s;background:var(--surface);border:2.5px solid var(--accent);border-radius:22px;padding:26px 28px;box-shadow:0 14px 32px #00000012">
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
            <span style="font-weight:900;font-size:22px;color:var(--accent)">✓ {after_lbl}</span>
            <span style="font-size:19px;font-weight:800;color:var(--accent-ink);background:var(--accent);padding:5px 14px;border-radius:10px">{after_note}</span>
          </div>
          <div style="font-size:31px;font-weight:800;line-height:1.4;color:var(--ink)">“{after_txt}”</div>
        </div>
      </div></div>"""


def d_terminal(s):
    badge = esc(s.get("badge", "실행 완료!"))
    cmd = esc(s.get("command", "> code-improver 에이전트로 검토해 줘"))
    status = esc(s.get("status", "전담 직원이 독립 창에서 분석 중..."))
    lines = s.get("output", ["문제점 3건 탐지", "수정 코드 제안 완료", "원본 파일 수정 0건 (읽기 전용)"])[:4]
    done = esc(s.get("done", "→ 핵심 요약 3줄 보고 완료"))
    cards = s.get("cards", ["reviewer.md", "researcher.md", "writer.md"])[:3]
    out_html = "".join(
        f'<div class="u" style="animation-delay:{0.9 + k * 0.45:.2f}s;font-size:25px;font-weight:600;color:#F1F5F9;line-height:1.5;margin-top:8px">• {hl(ln)}</div>'
        for k, ln in enumerate(lines)
    )
    card_html = "".join(
        f"""<div class="p" style="animation-delay:{1.1 + k * 0.45:.2f}s;background:#FFFFFF;border-radius:14px;padding:12px 14px;box-shadow:0 12px 24px #00000055;transform:rotate({(-4, 3, -2)[k]}deg);margin-bottom:14px">
          <div style="background:#181C24;color:#FBBF24;font:700 18px Consolas,Menlo,monospace;padding:6px 10px;border-radius:8px;margin-bottom:8px">{esc(cd)}</div>
          <div style="height:6px;background:#CBD5E1;border-radius:4px;margin-bottom:6px;width:90%"></div>
          <div style="height:6px;background:#E2E8F0;border-radius:4px;width:68%"></div>
        </div>"""
        for k, cd in enumerate(cards)
    )
    return f"""<div class="win dark-term p" style="animation-delay:.2s;background:#14181F;border-color:#2A3140">
      <div class="bar" style="background:#1C222D;border-bottom-color:#2A3140"><i></i><i></i><i></i><span style="color:#94A3B8">{esc(s.get('app','Claude Code · 실행 화면'))}</span>
        <span class="p" style="animation-delay:2.2s;margin-left:auto;background:#FBBF24;color:#111827;font-weight:900;font-size:18px;padding:5px 14px;border-radius:20px">{badge}</span>
      </div>
      <div style="display:flex;height:calc(100% - 58px);padding:26px 28px;gap:24px;align-items:center">
        <div style="flex:1;min-width:0">
          <div class="u" style="animation-delay:.35s;font:700 26px Consolas,Menlo,monospace;color:#FBBF24;line-height:1.4">{cmd}</div>
          <div class="u" style="animation-delay:.65s;font-size:21px;font-weight:600;color:#94A3B8;margin-top:12px">● {status}</div>
          <div style="margin-top:14px">{out_html}</div>
          <div class="u" style="animation-delay:2.2s;font-size:23px;font-weight:800;color:#4ADE80;margin-top:16px">{done}</div>
        </div>
        <div style="width:230px;flex-shrink:0">{card_html}</div>
      </div></div>"""


DEMOS = {
    "prompt": d_prompt,
    "steps": d_steps,
    "chat": d_chat,
    "window": d_window,
    "stat": d_stat,
    "compare": d_compare,
    "terminal": d_terminal,
}


def _cover_layers(c):
    """표지 중앙에 들어갈 구조 요약 레이어(3~4개)를 본문 슬라이드에서 자동 추출한다."""
    custom = c["slides"][0].get("cover_cards")
    if custom:
        return [
            (f"0{idx+1}", strip_hl(card.get("title", "")), strip_hl(card.get("tag", "")))
            for idx, card in enumerate(custom[:4])
        ]
    body_slides = [sl for sl in c.get("slides", []) if sl.get("type") == "body"]
    layers = []
    for idx, sl in enumerate(body_slides[:4], 1):
        title = strip_hl(sl.get("title", ""))
        sub = strip_hl(sl.get("sub") or sl.get("app") or f"STEP {idx}")
        layers.append((f"0{idx}", title, sub))
    if not layers:
        layers = [("01", "핵심 변화 요약", "OVERVIEW"), ("02", "바로 따라 하는 단계", "GUIDE"), ("03", "복붙 프롬프트", "PROMPT")]
    return layers


# ---------- 슬라이드 ----------
def cover(s, c, i, n):
    pal = resolve_palette(c)
    spark = spark_svg(pal["accent"])
    label = esc(c.get("category") or f"AI GUIDE | {c.get('tool', 'AI')}")
    icon = s.get("icon", "✦")
    subtitle = strip_hl(s.get("subtitle") or "")
    layers = _cover_layers(c)
    art_uri = _cover_art_uri(s, c)
    mascot_uri = _mascot_uri(c)
    badge_icon = (
        f'<img class="mascot-chip" src="{mascot_uri}" alt="Suri">'
        if mascot_uri
        else f'<span style="display:inline-flex;align-items:center;justify-content:center;width:48px;height:48px;border-radius:14px;background:var(--surface);border:1.5px solid var(--border);font-size:26px">{icon}</span>'
    )
    if art_uri:
        # v4 매거진 히어로 표지: 0.00초 고정 히어로 아트워크 + 3단계 핵심 요약 칩
        mini_cards = "".join(
            f"""<div class="cover-layer" style="--at:{0.35 + idx * 0.55:.2f}s;padding:16px 20px;border-radius:18px;gap:14px">
              <div class="lnum" style="width:42px;height:42px;border-radius:12px;font-size:20px">{num}</div>
              <div style="flex:1;min-width:0;font-weight:800;font-size:25px;line-height:1.2;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{esc(ttl)}</div>
              <div class="lstat" style="font-size:18px;padding:6px 13px">{esc(tag[:16])}</div>
            </div>"""
            for idx, (num, ttl, tag) in enumerate(layers[:3])
        )
        middle_html = f"""
      <div style="position:absolute;left:72px;right:72px;top:435px;display:flex;flex-direction:column;gap:20px">
        <div class="hero-art">
          <img src="{art_uri}" alt="cover visual">
        </div>
        <div style="display:flex;flex-direction:column;gap:12px">
          {mini_cards}
        </div>
      </div>"""
        title_size = "78px"
    else:
        layer_html = "".join(
            f"""<div class="cover-layer" style="--at:{0.45 + idx * 0.85:.2f}s">
              <div class="lnum">{num}</div>
              <div style="flex:1;min-width:0">
                <div style="font-weight:800;font-size:32px;line-height:1.25;color:var(--ink)">{esc(ttl)}</div>
              </div>
              <div class="lstat">{esc(tag[:18])}</div>
            </div>"""
            for idx, (num, ttl, tag) in enumerate(layers)
        )
        middle_html = f"""
      <div style="position:absolute;left:72px;right:72px;top:515px;display:flex;flex-direction:column;gap:20px">
        <div style="font:700 20px Consolas,Menlo,monospace;color:var(--muted);letter-spacing:.08em">STRUCTURE OVERVIEW · {len(layers)} STEPS</div>
        {layer_html}
      </div>"""
        title_size = "84px"
    # 0.00초 첫 프레임부터 제목·히어로 비주얼·구조 카드·푸터 전부 opacity:1 고정 (백지 썸네일 원천 차단)
    return f"""<div style="position:absolute;inset:0;{theme_vars(pal)};background:var(--bg);color:var(--ink)">
      <div class="pat"></div><div class="frame"></div>
      <div class="sheet-meta">AI SULAB / {pal['label']} · 01/{n:02d}</div>
      <div style="position:absolute;right:44px;top:32px" class="brand">{spark}<b>AI</b> SULAB</div>

      <div style="position:absolute;left:72px;right:72px;top:112px">
        <div style="display:flex;align-items:center;gap:14px">
          <span class="pill" style="background:var(--accent-soft);color:var(--accent);border:1.5px solid var(--border);font-size:23px;padding:9px 22px">{label}</span>
          {badge_icon}
        </div>
        <div style="font-weight:900;font-size:{title_size};line-height:1.15;letter-spacing:-.04em;margin-top:22px;color:var(--ink)">{hl(s.get('title',''))}</div>
        {f'<div style="font-weight:600;font-size:28px;color:var(--body);margin-top:14px;line-height:1.4">{esc(subtitle)}</div>' if subtitle else ''}
      </div>
      {middle_html}
      <div class="foot" style="bottom:44px">
        <span>{esc(c.get('source',''))}</span>
        <span style="display:inline-flex;flex-shrink:0;white-space:nowrap;gap:10px;background:var(--accent);color:var(--accent-ink);font-size:26px;font-weight:800;padding:13px 26px;border-radius:40px">옆으로 넘기기 <i style="font-style:normal;animation:nudge 1s infinite">→</i></span>
      </div>
    </div>"""


def body(s, c, i, n):
    pal = resolve_palette(c)
    spark = spark_svg(pal["accent"])
    lines = [l for l in str(s.get("body", "")).split("\n") if l.strip()]
    txt = "<br>".join(hl(l) for l in lines[:-1]) + (f'<span class="last">{hl(lines[-1])}</span>' if lines else "")
    subt = hl(s["sub"]).replace('<span class="hl">', "<b>").replace("</span>", "</b>") if s.get("sub") else ""
    sub = f'<div class="sub u" style="animation-delay:.2s">{subt}</div>' if subt else ""
    swipe = f'<div class="swipe">{i:02d} / {n:02d} · 넘기기 <i>→</i></div>' if i < n else ""
    # 슬라이드 배열 순서 기준 자동 번호 (인쇄 번호 불일치 원천 방지)
    step_num = i - 1
    vis_key = s.get("visual", "steps")
    demo_html = DEMOS[vis_key](s) if vis_key in DEMOS else d_steps(s)
    return f"""<div style="position:absolute;inset:0;{theme_vars(pal)};background:var(--bg);color:var(--ink)">
      <div class="pat"></div><div class="frame"></div>
      <div class="sheet-meta">AI SULAB / {pal['label']} · {i:02d}/{n:02d}</div>
      {swipe}
      <div style="position:absolute;left:72px;right:72px;top:108px">
        <div style="display:flex;align-items:center;gap:24px"><div class="numc p">{step_num:02d}</div>
          <div class="ttl u" style="animation-delay:.1s">{hl(s.get('title',''))}</div></div>{sub}</div>
      <div class="stage"><div class="demo">설명용 연출</div>{demo_html}</div>
      <div class="txt u" style="animation-delay:.85s">{txt}</div>
      <div class="foot"><span>{esc(s.get('source', c.get('source','')))}</span><span class="brand" style="font-size:20px">{spark}AI SULAB</span></div>
    </div>"""


def cta(s, c, i, n):
    pal = resolve_palette(c)
    spark = spark_svg(pal["accent"])
    kw = c.get("dm_keyword")
    mascot_uri = _mascot_uri(c)
    mascot_box = (
        f'<img src="{mascot_uri}" alt="Suri" style="width:96px;height:96px;border-radius:50%;object-fit:cover;border:3px solid var(--accent);box-shadow:0 12px 28px #00000018">'
        if mascot_uri
        else ""
    )
    box = f"""<div class="u" style="animation-delay:.55s;margin-top:46px;background:var(--surface);border:2px solid var(--border);border-radius:28px;padding:26px 32px;display:flex;align-items:center;gap:20px;box-shadow:0 18px 42px #00000012">
      <div style="width:60px;height:60px;border-radius:50%;background:var(--accent-soft);display:flex;align-items:center;justify-content:center;font-size:28px;flex-shrink:0">💬</div>
      <div style="flex:1;font-size:30px;font-weight:700;color:var(--muted)">댓글 달기… <span style="color:var(--accent);border:2px solid var(--accent);background:var(--accent-soft);border-radius:12px;padding:3px 16px;font-weight:900;margin-left:6px">{esc(kw)}</span></div>
      <div class="pill" style="background:var(--accent);color:var(--accent-ink);font-size:24px;padding:12px 26px">게시</div></div>
      <div class="u" style="animation-delay:.75s;font-size:26px;color:var(--body);margin-top:16px;font-weight:700">✦ {esc(c.get('dm_gift','전체 자료를 DM으로 보내드려요'))}</div>""" if kw else ""
    body_html = esc(s.get("body", "")).replace("\n", "<br>")
    return f"""<div style="position:absolute;inset:0;{theme_vars(pal)};background:var(--bg);color:var(--ink)">
      <div class="pat"></div><div class="frame"></div>
      <div class="sheet-meta">AI SULAB / {pal['label']} · {i:02d}/{n:02d}</div>
      <div style="position:absolute;right:44px;top:32px" class="brand">{spark}<b>AI</b> SULAB</div>
      <div style="position:absolute;left:72px;right:72px;top:195px">
        <div style="display:flex;align-items:center;gap:20px;margin-bottom:28px">
          {mascot_box}
          <div class="pill" style="background:var(--accent-soft);color:var(--accent);border:1.5px solid var(--border)">SAVE &amp; APPLY · AI SULAB</div>
        </div>
        <div class="u" style="font-weight:900;font-size:90px;line-height:1.15;letter-spacing:-.04em;color:var(--ink)">{hl(s.get('title',''))}</div>
        <div class="u" style="animation-delay:.25s;font-weight:600;font-size:34px;line-height:1.6;color:var(--body);margin-top:34px">{body_html}</div>
        {box}
        <div class="u" style="animation-delay:.95s;display:flex;gap:16px;margin-top:44px;flex-wrap:wrap">
          <div class="pill" style="background:var(--surface);color:var(--ink);border:1.5px solid var(--border)">📌 저장하기</div>
          <div class="pill" style="background:var(--surface);color:var(--ink);border:1.5px solid var(--border)">↗ 공유하기</div>
          <div class="pill" style="background:var(--accent);color:var(--accent-ink)">+ 팔로우 AI SULAB</div></div></div>
      <div class="foot"><span>Daily AI Tools &amp; Workflows · AI SULAB</span><span class="brand" style="font-size:20px">{spark}AI SULAB</span></div>
    </div>"""


TYPES = {"cover": cover, "body": body, "cta": cta}
