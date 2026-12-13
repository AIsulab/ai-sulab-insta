"""AI SULAB v2 범용 캐러셀 렌더러: content.json → 1080x1350 PNG + 움직이는 MP4.

사용법:
  python render.py posts/<post-id>
  python render.py posts/<post-id> --video

content.json의 theme: blueprint 또는 light → 밝은 설계도; 생략 시 기존 다크 테마.
"""
import html
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent
FONT_DIR = ROOT / "node_modules/pretendard/dist/web/static/woff2"
ACCENT = "#C6FF3D"   # SULAB 라임
ACCENT_DARK = "#24310F"
INK = "#0E0E0E"
PAPER = "#F4F2EC"
SPARK = (
    '<svg viewBox="0 0 24 24" style="width:.95em;height:.95em;vertical-align:-.12em;margin-right:.45em">'
    '<path d="M12 0 L14.2 9.8 L24 12 L14.2 14.2 L12 24 L9.8 14.2 L0 12 L9.8 9.8 Z" fill="#C6FF3D"/></svg>'
)


def esc(t):
    return html.escape(str(t or "")).replace("\n", "<br>")


def highlight_text(text, kw, style=f"color:{ACCENT}"):
    safe = esc(text)
    if kw and kw in text:
        safe = safe.replace(html.escape(kw), f'<span style="{style}">{html.escape(kw)}</span>', 1)
    return safe


def format_body_lines(text):
    lines = [ln.strip() for ln in str(text or "").split("\n") if ln.strip()]
    if len(lines) <= 1:
        return esc(text)
    head = "<br>".join(html.escape(ln) for ln in lines[:-1])
    tail = f'<span style="color:#FFFFFF;font-weight:700">{html.escape(lines[-1])}</span>'
    return f"{head}<br>{tail}"


def build_fonts_css():
    if not FONT_DIR.exists():
        return ""
    base_uri = FONT_DIR.resolve().as_uri()
    return "".join(
        f"@font-face{{font-family:P;src:url('{base_uri}/Pretendard-{n}.woff2');font-weight:{w}}}"
        for n, w in [
            ("Regular", 400),
            ("Medium", 500),
            ("SemiBold", 600),
            ("Bold", 700),
            ("ExtraBold", 800),
            ("Black", 900),
        ]
    )


BASE_CSS = (
    build_fonts_css()
    + f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;font-family:P,'Malgun Gothic','Apple SD Gothic Neo',sans-serif;
  background:{INK};color:#fff;overflow:hidden;word-break:keep-all;-webkit-font-smoothing:antialiased}}
.brand{{font-weight:800;letter-spacing:.18em;font-size:24px}}
.brand b{{color:{ACCENT}}}
.visual{{position:absolute;left:0;top:0;width:1080px;height:740px;background:{PAPER};overflow:hidden;color:{INK}}}
.visual .grid{{position:absolute;inset:0;background-image:linear-gradient(#0000000c 1px,transparent 1px),linear-gradient(90deg,#0000000c 1px,transparent 1px);background-size:54px 54px}}
.panel{{position:absolute;left:0;top:740px;width:1080px;height:610px;padding:48px 72px}}
.num-row{{display:flex;align-items:center;gap:16px}}
.num{{display:inline-flex;width:54px;height:54px;border-radius:50%;background:{ACCENT};color:{INK};font-weight:900;font-size:28px;align-items:center;justify-content:center}}
.subpill{{display:inline-block;padding:8px 20px;border-radius:40px;background:#ffffff14;border:1.5px solid #ffffff26;color:#E5E5E5;font-weight:700;font-size:22px}}
.title{{font-weight:800;font-size:58px;line-height:1.22;letter-spacing:-.025em;margin-top:20px}}
.body{{font-weight:500;font-size:30px;line-height:1.62;color:#C8C8C8;margin-top:20px;letter-spacing:-.01em}}
.foot{{position:absolute;left:72px;right:72px;bottom:48px;display:flex;justify-content:space-between;align-items:center;font-size:21px;color:#8A8A8A;font-weight:500}}
.card{{position:absolute;background:#fff;border-radius:28px;box-shadow:0 24px 60px #0000001e}}
.pill{{display:inline-block;padding:10px 22px;border-radius:40px;font-weight:700;font-size:23px}}
.demo-tag{{position:absolute;right:34px;bottom:22px;font-size:18px;font-weight:700;color:#00000055;z-index:4}}
"""
    + """
@keyframes up{from{opacity:0;translate:0 40px}to{opacity:1;translate:0 0}}
@keyframes pop{0%{opacity:0;scale:.84}70%{opacity:1;scale:1.03}100%{opacity:1;scale:1}}
@keyframes float{0%,100%{translate:0 0}50%{translate:0 -10px}}
@keyframes fill{from{width:0}}
@keyframes pulse{0%,100%{scale:1}50%{scale:1.06}}
@keyframes nudge{0%,100%{translate:0 0}50%{translate:10px 0}}
.visual>*:not(.grid):not(.demo-tag){animation:pop .7s cubic-bezier(.2,.8,.2,1) both,float 3.4s ease-in-out 1.4s infinite}
.visual>*:nth-child(2){animation-delay:.05s,1.4s}
.visual>*:nth-child(3){animation-delay:.25s,1.8s}
.visual>*:nth-child(4){animation-delay:.45s,2.2s}
.visual>*:nth-child(5){animation-delay:.65s,2.6s}
.panel>*{animation:up .65s cubic-bezier(.2,.8,.2,1) both}
.panel>*:nth-child(1){animation-delay:.25s}
.panel>*:nth-child(2){animation-delay:.45s}
.panel>*:nth-child(3){animation-delay:.68s}
.foot{animation:up .65s .95s both}
.seq{animation:up .55s cubic-bezier(.2,.8,.2,1) both}
.bar{animation:fill 1.5s cubic-bezier(.2,.8,.2,1) .6s both}
.cv{animation:pop .8s cubic-bezier(.2,.8,.2,1) both,float 3.4s ease-in-out infinite}
.cvt{animation:up .75s cubic-bezier(.2,.8,.2,1) both}
.kw{display:inline-block;animation:pulse 1.2s ease-in-out 1.5s infinite}
.swipe{display:inline-flex;align-items:center;gap:10px;font-weight:800;border-radius:40px}
.swipe i{font-style:normal;display:inline-block;animation:nudge 1s ease-in-out infinite}
"""
)


# Motion uses CSS animation time only, so Playwright frame seeking stays deterministic.
MOTION_CSS = """
@keyframes reveal-char{from{visibility:hidden}to{visibility:visible}}
@keyframes active-window{0%,99.99%{opacity:1}100%{opacity:0}}
@keyframes hide-wait{from{opacity:1}to{opacity:0}}
@keyframes done-state{from{opacity:0}to{opacity:1}}
@keyframes focus-window{0%,99.99%{outline-color:var(--ui-accent,#28705A)}100%{outline-color:transparent}}
@keyframes caret-blink{0%,49%{opacity:1}50%,100%{opacity:0}}
.typed{white-space:pre-wrap;overflow-wrap:anywhere}
.typed-char{position:relative;visibility:hidden;animation:reveal-char .001s step-end var(--at) both}
.typed-char::after{content:"";position:absolute;right:-2px;top:0;height:1.1em;border-right:2px solid currentColor;opacity:0;animation:active-window var(--tick) linear var(--at)}
.stage{position:relative;outline:3px solid transparent;outline-offset:5px;animation:focus-window var(--span) linear var(--start)}
.stage-status{position:relative;height:28px;margin-top:16px;font-size:19px;font-weight:700;line-height:28px;text-align:left}
.stage-status span{position:absolute;inset:0}
.stage-wait{animation:hide-wait .001s step-end var(--start) both}
.stage-run{opacity:0;color:var(--ui-accent,#28705A);animation:active-window var(--span) linear var(--start)}
.stage-done{animation:done-state .001s step-end var(--end) both}
.stage-cursor{position:absolute;right:12px;bottom:10px;font-size:27px;opacity:0;color:var(--ui-accent,#28705A);animation:active-window var(--span) linear var(--start);pointer-events:none}
.stage-cursor i{font-style:normal;animation:caret-blink .65s linear infinite}
.blueprint .card{border:1px solid var(--th-border,#B6C3CD);border-radius:10px!important;box-shadow:4px 4px 0 #2637440c!important}
.blueprint .visual{background:var(--th-bg,#F6F3EC);border-bottom:1px solid var(--th-border,#B6C3CD)}
.blueprint .panel{background:var(--th-bg,#F6F3EC)}
.blueprint .pill,.blueprint .subpill{border-radius:5px!important}
.blueprint .grid{background-image:linear-gradient(var(--th-grid,#31567712) 1px,transparent 1px),linear-gradient(90deg,var(--th-grid,#31567712) 1px,transparent 1px)!important}
.blueprint{--ui-accent:var(--th-accent,#215FCC);background-color:var(--th-bg,#F6F3EC);color:var(--th-ink,#202C35);background-image:linear-gradient(var(--th-grid-soft,#3156770b) 1px,transparent 1px),linear-gradient(90deg,var(--th-grid-soft,#3156770b) 1px,transparent 1px);background-size:54px 54px}
.blueprint .brand b{color:var(--th-accent,#215FCC)}
.blueprint .body{color:var(--th-body,#43525F)}
.blueprint .subpill{color:var(--th-body,#43525F);border-color:var(--th-border,#B6C3CD);background:var(--th-chip,#EDF1F3)}
.blueprint .num{background:var(--th-accent-soft,#DCE8F7);color:var(--th-ink,#202C35);border:1px solid var(--th-border,#A9BED4);border-radius:5px}
.blueprint .foot{color:var(--th-muted,#536572)}
.blueprint .sheet-label{position:absolute;left:28px;top:20px;color:var(--th-muted,#536572);font:16px Consolas,monospace;letter-spacing:.06em;z-index:10}
.blueprint .sheet-frame{position:absolute;inset:12px;border:1px solid var(--th-border,#9CAFB9);opacity:.45;pointer-events:none;z-index:10}
"""
BASE_CSS += MOTION_CSS


def typed_text(text, start, duration):
    text = str(text or "")
    tick = duration / max(1, len(text))
    chars = []
    for i, ch in enumerate(text):
        if ch == "\n":
            chars.append("<br>")
        else:
            chars.append(f'<span class="typed-char" style="--at:{start+i*tick:.4f}s;--tick:{tick:.4f}s">{html.escape(ch)}</span>')
    return '<span class="typed">' + ''.join(chars) + '</span>'


def stage_ui(index, count=3):
    slot = 4.8 / max(1, count)
    start = .6 + index * slot
    duration = slot * .9
    end = start + duration
    style = f'--start:{start:.2f}s;--span:{duration:.2f}s;--end:{end:.2f}s'
    markup = ('<div class="stage-status"><span class="stage-wait">○ 대기</span>'
              '<span class="stage-run">◌ 진행 중</span><span class="stage-done">✓ 완료</span></div>'
              '<span class="stage-cursor"><i>↖</i></span>')
    return style, markup


THEMES = {
    "blueprint": {
        "light": True, "label": "FIELD MANUAL",
        "bg": "#F6F3EC", "ink": "#1C2630", "body": "#43525F", "muted": "#536572",
        "accent": "#2563EB", "accent_soft": "#DCE8F7", "chip": "#E2EAF1", "border": "#A9BAC6",
        "grid": "#31567712", "grid_soft": "#3156770b",
    },
    "editorial": {
        "light": True, "label": "EDITORIAL GUIDE",
        "bg": "#FAF7F2", "ink": "#1F1A17", "body": "#4B413B", "muted": "#6B5E56",
        "accent": "#E85D2A", "accent_soft": "#FDE6DC", "chip": "#F4E5DB", "border": "#D6C7BC",
        "grid": "#7A543E10", "grid_soft": "#7A543E08",
    },
    "clean": {
        "light": True, "label": "CLEAN STUDIO",
        "bg": "#FFFFFF", "ink": "#16161D", "body": "#444454", "muted": "#646478",
        "accent": "#6D28D9", "accent_soft": "#EDE9FE", "chip": "#F3F0FF", "border": "#D4D4E4",
        "grid": "#4C1D9510", "grid_soft": "#4C1D9508",
    },
    "studio": {
        "light": True, "label": "AI BRIEFING",
        "bg": "#F1F6FD", "ink": "#0F172A", "body": "#334155", "muted": "#52657A",
        "accent": "#0284C7", "accent_soft": "#DBEAFE", "chip": "#E0F2FE", "border": "#B6CEE6",
        "grid": "#0369A112", "grid_soft": "#0369A10a",
    },
    "midnight": {
        "light": False, "label": "DEV MODE",
        "bg": "#0E1117", "ink": "#FFFFFF", "body": "#C8D0DC", "muted": "#8A96A8",
        "accent": "#F97316", "accent_soft": "#2A1C14", "chip": "#1E2430", "border": "#2D3748",
        "grid": "#ffffff10", "grid_soft": "#ffffff08",
    },
}


def get_theme(c):
    name = str((c or {}).get("theme", "")).strip().lower()
    if name == "light":
        name = "blueprint"
    return THEMES.get(name)


def theme_css_vars(theme):
    if not theme:
        return ""
    return (
        f"--th-bg:{theme['bg']};--th-ink:{theme['ink']};--th-body:{theme['body']};"
        f"--th-muted:{theme['muted']};--th-accent:{theme['accent']};--th-accent-soft:{theme['accent_soft']};"
        f"--th-chip:{theme['chip']};--th-border:{theme['border']};--th-grid:{theme['grid']};--th-grid-soft:{theme['grid_soft']}"
    )


def apply_theme_markup(markup, theme):
    """Recolor generated style attributes only; never replace editorial text or URLs."""
    if not theme:
        return markup
    if not theme.get("light"):
        return (
            markup.replace("#C6FF3D", theme["accent"])
            .replace("#c6ff3d", theme["accent"])
            .replace("#0E0E0E", theme["bg"])
            .replace("#0e0e0e", theme["bg"])
        )

    def recolor(match):
        declarations = []
        for declaration in match.group(1).split(';'):
            key, sep, value = declaration.partition(':')
            if sep:
                def color(m):
                    token = m.group().lower()
                    raw = token[1:]
                    if len(raw) in (3, 4):
                        raw = ''.join(ch * 2 for ch in raw)
                    rgb, alpha = raw[:6], raw[6:]
                    if key.strip() in ('color', 'fill'):
                        target = theme["accent"] if rgb == 'c6ff3d' else theme["ink"]
                    elif rgb == 'c6ff3d':
                        target = theme["accent_soft"]
                    elif rgb in ('e8f9c4', 'dcebff', 'ffe8cc', '4ade80', 'ff5f56', 'ffbd2e', '27c93f'):
                        target = theme["chip"]
                    else:
                        target = theme["bg"] if key.strip().startswith('background') else theme["border"]
                    return target + alpha
                value = re.sub(r'#[0-9a-fA-F]{3,8}\b', color, value)
            declarations.append(key + sep + value)
        return 'style="' + ';'.join(declarations) + '"'

    markup = re.sub(r'style="([^"]*)"', recolor, markup)
    return markup.replace('fill="#C6FF3D"', f'fill="{theme["accent"]}"')


def blueprint_markup(markup):
    return apply_theme_markup(markup, THEMES["blueprint"])


def slide_document(s, c, i, n):
    theme = get_theme(c)
    markup = TYPES[s['type']](s, c, i, n)
    if theme:
        markup = apply_theme_markup(markup, theme)
    if theme and theme.get("light"):
        markup += (
            f'<div class="sheet-label">AI SULAB / {theme["label"]} · SHEET {i:02d}/{n:02d} · X:000 Y:000</div>'
            '<div class="sheet-frame"></div>'
        )
        body_attr = f' class="blueprint" style="{theme_css_vars(theme)}"'
    elif theme:
        body_attr = f' style="{theme_css_vars(theme)};background:{theme["bg"]}"'
    else:
        body_attr = ''
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE_CSS}</style></head><body{body_attr}>{markup}</body></html>"


# ---------- 6종 범용 데이터 기반 비주얼 컴포넌트 ----------
def v_cards(s, c):
    vd = s.get("visual_data") or {}
    headline = vd.get("headline") or s.get("title", "AI GUIDE")
    badge = vd.get("badge") or c.get("category", "AI")
    items = vd.get("items") or [
        {"tag": "STEP 1", "title": "핵심 기능", "sub": "자동 실행"},
        {"tag": "STEP 2", "title": "실전 적용", "sub": "시간 단축"},
        {"tag": "STEP 3", "title": "결과 확인", "sub": "품질 향상"},
    ]
    colors = ["#E8F9C4", "#DCEBFF", "#FFE8CC"]
    cards_html = ""
    for i, it in enumerate(items[:3]):
        rot = (-3, 2, -2)[i]
        top = 290 + (i % 2) * 34
        stage_style, status = stage_ui(i, len(items[:3]))
        cards_html += (
            f'<div class="card" style="left:{92 + i * 310}px;top:{top}px;width:276px;height:310px;padding:30px;transform:rotate({rot}deg)"><div class="stage" style="{stage_style}">'
            f'<div class="pill" style="background:{colors[i % 3]};font-size:20px">{esc(it.get("tag", f"0{i+1}"))}</div>'
            f'<div style="font-weight:900;font-size:38px;margin-top:28px;line-height:1.18;letter-spacing:-.02em">{esc(it.get("title", ""))}</div>'
            f'<div style="font-weight:600;font-size:22px;color:#666;margin-top:16px;line-height:1.4">{esc(it.get("sub", ""))}</div>'
            f"{status}</div></div>"
        )
    return (
        f'<div class="grid"></div>'
        f'<div style="position:absolute;left:72px;right:72px;top:115px;text-align:center">'
        f'<div class="pill" style="background:{INK};color:{ACCENT};font-size:22px">{esc(badge)}</div>'
        f'<div style="font-weight:900;font-size:66px;letter-spacing:-.04em;margin-top:18px;line-height:1.15">{esc(headline)}</div>'
        f'</div>{cards_html}<div class="demo-tag">예시 화면 · 모의 UI</div>'
    )


def v_terminal(s, c):
    vd = s.get("visual_data") or {}
    win_title = vd.get("title") or "terminal — ai-workflow"
    lines = vd.get("lines") or [
        {"type": "cmd", "text": "$ claude \"최신 AI 워크플로우 자동화 만들어줘\""},
        {"type": "out", "text": "Analyzing repository & configuring tools..."},
        {"type": "ok", "text": "✓ Done in 2.4s — Ready to run"},
    ]
    rows = ""
    for idx, ln in enumerate(lines[:6]):
        t = ln.get("type", "out")
        count = len(lines[:6])
        duration = 4.8 / max(1, count)
        delay = .4 + idx * duration
        txt = typed_text(ln.get("text", ""), delay, duration * .92)
        if t == "cmd":
            color = ACCENT
            weight = 700
        elif t == "ok":
            color = "#4ADE80"
            weight = 800
        elif t == "warn":
            color = "#FBBF24"
            weight = 700
        else:
            color = "#D4D4D8"
            weight = 500
        rows += (
            f'<div class="seq" style="animation-delay:{delay:.2f}s;font-family:Consolas,Menlo,P,monospace;'
            f'font-size:27px;line-height:1.55;color:{color};font-weight:{weight};margin-bottom:14px">{txt}</div>'
        )
    return f"""<div class="grid"></div>
    <div style="position:absolute;left:88px;top:115px;width:904px;height:520px;border-radius:30px;background:#141417;box-shadow:0 32px 80px #00000040;overflow:hidden;border:2px solid #2A2A32">
      <div style="height:66px;background:#1E1E24;padding:0 28px;display:flex;align-items:center;gap:12px;border-bottom:1px solid #2D2D36">
        <span style="width:18px;height:18px;border-radius:50%;background:#FF5F56"></span>
        <span style="width:18px;height:18px;border-radius:50%;background:#FFBD2E"></span>
        <span style="width:18px;height:18px;border-radius:50%;background:#27C93F"></span>
        <span style="margin-left:18px;font-size:22px;font-weight:700;color:#A1A1AA">{esc(win_title)}</span>
      </div>
      <div style="padding:36px 40px">{rows}</div>
    </div>
    <div class="demo-tag">설명용 연출</div>"""


def v_workflow(s, c):
    vd = s.get("visual_data") or {}
    nodes = vd.get("nodes") or [
        {"icon": "⚡", "label": "트리거", "sub": "자동 감지"},
        {"icon": "🤖", "label": "AI 처리", "sub": "요약·생성"},
        {"icon": "🚀", "label": "자동 배포", "sub": "즉시 반영"},
    ]
    caption = vd.get("caption") or "한 번 세팅하면 매일 자동 실행"
    items_html = []
    for i, nd in enumerate(nodes[:3]):
        delay = 0.4 + i * 0.35
        stage_style, status = stage_ui(i, len(nodes[:3]))
        bg = ACCENT if i == len(nodes[:3]) - 1 else "#FFFFFF"
        items_html.append(
            f'<div class="seq" style="animation-delay:{delay:.2f}s;width:255px;background:{bg};border-radius:28px;padding:34px 24px;text-align:center;box-shadow:0 20px 50px #00000018">'
            f'<div class="stage" style="{stage_style}"><div style="font-size:56px">{esc(nd.get("icon", "⚡"))}</div>'
            f'<div style="font-weight:900;font-size:34px;margin-top:16px;color:{INK}">{esc(nd.get("label", ""))}</div>'
            f'<div style="font-weight:600;font-size:22px;color:#555;margin-top:10px">{esc(nd.get("sub", ""))}</div>'
            f"{status}</div></div>"
        )
        if i < len(nodes[:3]) - 1:
            items_html.append(f'<div style="font-size:44px;font-weight:900;color:{INK}">→</div>')
    return f"""<div class="grid"></div>
    <div style="position:absolute;left:56px;right:56px;top:170px;display:flex;align-items:center;justify-content:center;gap:18px">
      {''.join(items_html)}
    </div>
    <div class="seq" style="animation-delay:1.4s;position:absolute;left:50%;top:535px;transform:translateX(-50%);background:{INK};color:{ACCENT};padding:16px 34px;border-radius:50px;font-weight:800;font-size:26px;white-space:nowrap">
      {esc(caption)}
    </div><div class="demo-tag">예시 화면 · 모의 UI</div>"""


def v_compare(s, c):
    vd = s.get("visual_data") or {}
    left = vd.get("left") or {"badge": "BEFORE", "title": "기존 방식", "items": ["수동 반복 작업", "시간 1시간 이상 소요"]}
    right = vd.get("right") or {"badge": "AFTER", "title": "AI 적용 후", "items": ["클릭 한 번 자동화", "3분 만에 완료"]}
    l_rows = "".join(
        f'<div style="font-size:26px;font-weight:600;color:#555;margin-top:16px">✕ {esc(x)}</div>'
        for x in left.get("items", [])[:3]
    )
    r_rows = "".join(
        f'<div style="font-size:26px;font-weight:700;color:#fff;margin-top:16px"><span style="color:{ACCENT}">✓</span> {esc(x)}</div>'
        for x in right.get("items", [])[:3]
    )
    return f"""<div class="grid"></div>
    <div class="card" style="left:76px;top:145px;width:440px;height:470px;padding:38px;background:#FFFFFF">
      <div class="pill" style="background:#F1F1F1;color:#666;font-size:20px">{esc(left.get("badge", "BEFORE"))}</div>
      <div style="font-weight:900;font-size:42px;margin-top:20px;color:{INK}">{esc(left.get("title", "기존 방식"))}</div>
      <div style="margin-top:26px">{l_rows}</div>
    </div>
    <div class="card" style="left:564px;top:145px;width:440px;height:470px;padding:38px;background:{INK};color:#fff;border:3px solid {ACCENT}">
      <div class="pill" style="background:{ACCENT};color:{INK};font-size:20px">{esc(right.get("badge", "AFTER"))}</div>
      <div style="font-weight:900;font-size:42px;margin-top:20px;color:#fff">{esc(right.get("title", "AI 적용 후"))}</div>
      <div style="margin-top:26px">{r_rows}</div>
    </div>"""


def v_metric(s, c):
    vd = s.get("visual_data") or {}
    label = vd.get("label") or "핵심 변화 지표"
    value = vd.get("value") or "10x"
    unit = vd.get("unit") or ""
    percent = min(100, max(10, int(vd.get("percent", 85))))
    pills = vd.get("pills") or ["핵심 포인트", "바로 적용 가능"]
    pill_html = "".join(
        f'<div class="pill" style="background:{ACCENT if idx == 0 else "#ECECEC"};color:{INK};font-size:22px">{esc(p)}</div>'
        for idx, p in enumerate(pills[:3])
    )
    return f"""<div class="grid"></div>
    <div class="card" style="left:110px;top:140px;width:860px;height:480px;padding:52px 58px">
      <div style="font-weight:700;font-size:28px;color:#666">{esc(label)}</div>
      <div style="display:flex;align-items:baseline;gap:14px;margin-top:16px">
        <span style="font-weight:900;font-size:132px;letter-spacing:-.05em;color:{INK}">{esc(value)}</span>
        <span style="font-weight:800;font-size:44px;color:#444">{esc(unit)}</span>
      </div>
      <div style="height:34px;border-radius:20px;background:#EAEAEA;margin-top:18px;overflow:hidden">
        <div class="bar" style="width:{percent}%;height:100%;background:{INK};border-radius:20px"></div>
      </div>
      <div style="display:flex;gap:12px;margin-top:34px;flex-wrap:wrap">{pill_html}</div>
    </div>"""


def v_prompt_box(s, c):
    vd = s.get("visual_data") or {}
    p_label = vd.get("prompt_label") or "PROMPT"
    prompt = vd.get("prompt") or "핵심 작업 프롬프트를 입력해 주세요"
    r_label = vd.get("result_label") or "AI OUTPUT"
    result = vd.get("result") or "자동 생성된 결과물이 바로 출력됩니다."
    tags = vd.get("tags") or ["복사해서 바로 사용"]
    tag_html = "".join(f'<div class="pill" style="background:#fff;font-size:20px">{esc(t)}</div>' for t in tags[:3])
    return f"""<div class="grid"></div>
    <div class="card" style="left:96px;top:115px;width:888px;padding:34px 40px;background:{INK};color:#fff">
      <div style="font-size:22px;font-weight:800;color:{ACCENT};letter-spacing:.08em">{esc(p_label)}</div>
      <div class="seq" style="animation-delay:.45s;font-size:31px;font-weight:700;margin-top:14px;line-height:1.45">"{typed_text(prompt, .45, 1.8)}"</div>
    </div>
    <div class="card" style="left:96px;top:375px;width:888px;padding:32px 40px;background:#FFFFFF;border:2px solid #E5E5E5">
      <div style="font-size:21px;font-weight:800;color:#666;letter-spacing:.08em">{esc(r_label)}</div>
      <div class="seq" style="animation-delay:1.05s;font-size:29px;font-weight:700;color:{INK};margin-top:12px;line-height:1.45">{typed_text(result, 2.5, 3.0)}</div>
      <div class="seq" style="animation-delay:5.55s;display:flex;gap:10px;margin-top:22px">{tag_html}</div>
    </div>
    <div class="demo-tag">설명용 연출</div>"""


VISUALS = {
    "cards": v_cards,
    "terminal": v_terminal,
    "workflow": v_workflow,
    "compare": v_compare,
    "metric": v_metric,
    "prompt_box": v_prompt_box,
}


def render_visual(s, c):
    vkey = s.get("visual", "cards")
    fn = VISUALS.get(vkey, v_cards)
    return fn(s, c)


# ---------- 슬라이드 타입 ----------
def cover(s, c, i, n):
    if s.get("image"):
        img_uri = pathlib.Path(s["image"]).resolve().as_uri()
        bg = f'<img class="cv" style="animation-delay:0s,0s;position:absolute;inset:0;width:100%;height:100%;object-fit:cover" src="{img_uri}">'
    else:
        cards = s.get("cover_cards") or [
            {"tag": "AI TOOL", "title": "핵심 기능"},
            {"tag": "WORKFLOW", "title": "자동 세팅"},
            {"tag": "PRO TIP", "title": "실전 적용"},
        ]
        hero_badge = s.get("hero_badge") or c.get("category", "AI GUIDE").split("|")[0].strip()
        bg = (
            '<div style="position:absolute;inset:0;background:radial-gradient(920px 720px at 50% 30%,#2d3f14,#0E0E0E 72%)"></div>'
            + "".join(
                f'<div class="cv" style="animation-delay:{.1+k*.18}s,{1.2+k*.35}s;position:absolute;left:{90+k*305}px;top:{225+(1-abs(k-1))*-40}px;width:285px;height:295px;border-radius:30px;'
                f'background:{["#1B1B1F","#25252B","#1B1B1F"][k]};border:2px solid #ffffff1c;padding:32px;transform:rotate({(-6,0,6)[k]}deg)">'
                f'<div style="font-size:22px;color:{ACCENT};font-weight:700">{esc(card.get("tag",""))}</div>'
                f'<div style="font-weight:800;font-size:40px;margin-top:24px;line-height:1.18">{esc(card.get("title",""))}</div></div>'
                for k, card in enumerate(cards[:3])
            )
            + f'<div class="cv" style="animation-delay:.7s,2.1s;position:absolute;left:50%;top:465px;transform:translateX(-50%);background:{ACCENT};color:{INK};font-weight:900;font-size:74px;letter-spacing:-.04em;padding:10px 44px;border-radius:32px;white-space:nowrap;box-shadow:0 24px 60px #c6ff3d33">{esc(hero_badge)}</div>'
        )

    title_html = highlight_text(s.get("title", ""), s.get("highlight", ""), style=f"color:{ACCENT}")
    subtitle = s.get("subtitle", "")
    sub_html = (
        f'<div style="font-weight:600;font-size:32px;color:#CFCFCF;margin-top:22px;line-height:1.45">{esc(subtitle)}</div>'
        if subtitle
        else ""
    )
    return f"""{bg}
    <div style="position:absolute;left:0;right:0;bottom:0;height:760px;background:linear-gradient(transparent,#000000ee 54%)"></div>
    <div style="position:absolute;left:0;right:0;top:56px;text-align:center" class="brand">{SPARK}<b>AI</b> SULAB</div>
    <div class="cvt" style="animation-delay:.95s;position:absolute;left:72px;right:72px;bottom:135px">
      <div class="pill" style="border:2px solid {ACCENT};background:{ACCENT}18;color:{ACCENT};font-size:24px;font-weight:800">{esc(c.get('category', 'AI GUIDE'))}</div>
      <div style="font-weight:900;font-size:88px;line-height:1.15;letter-spacing:-.04em;margin-top:26px">{title_html}</div>
      {sub_html}
    </div>
    <div class="foot" style="bottom:52px"><span>{esc(c.get('source', ''))}</span><span class="swipe" style="background:{ACCENT};color:{INK};font-size:26px;padding:12px 24px">옆으로 넘기기 <i>→</i></span></div>"""


def body(s, c, i, n):
    swipe = (
        f'<div class="swipe" style="position:absolute;right:40px;top:38px;z-index:6;background:#0E0E0Edd;color:#fff;font-size:23px;padding:11px 22px">'
        f'{i:02d} / {n:02d} · 넘기기 <i style="color:{ACCENT}">→</i></div>'
        if i < n
        else ""
    )
    if s.get("image"):
        img_uri = pathlib.Path(s["image"]).resolve().as_uri()
        vis_html = f'<img src="{img_uri}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">'
    else:
        vis_html = render_visual(s, c)
    pill_html = f'<div class="subpill">{esc(s["pill"])}</div>' if s.get("pill") else ""
    title_html = highlight_text(s.get("title", ""), s.get("highlight", ""), style=f"color:{ACCENT}")
    return f"""{swipe}
    <div class="visual">{vis_html}</div>
    <div class="panel">
      <div class="num-row"><div class="num">{esc(s.get('num', i-1))}</div>{pill_html}</div>
      <div class="title">{title_html}</div>
      <div class="body">{format_body_lines(s.get('body', ''))}</div>
    </div>
    <div class="foot"><span>{esc(s.get('source', c.get('source', '')))}</span><span class="brand" style="font-size:20px;color:#fff">{SPARK}AI SULAB</span></div>"""


def cta(s, c, i, n):
    dm_kw = c.get("dm_keyword")
    cta_title = s.get("title", "저장해 두고\n바로 써먹으세요")
    comment_box = (
        f"""<div class="cvt" style="animation-delay:.75s;position:absolute;left:72px;right:72px;top:810px;background:#1A1A1F;border:2px solid #ffffff22;border-radius:30px;padding:34px 40px;display:flex;align-items:center;gap:24px">
      <div style="width:68px;height:68px;border-radius:50%;background:{ACCENT};color:{INK};display:flex;align-items:center;justify-content:center;font-weight:900;font-size:30px">AI</div>
      <div style="flex:1;font-size:33px;font-weight:600;color:#999">댓글에 <span class="kw" style="background:{ACCENT}22;border:2px solid {ACCENT};border-radius:12px;padding:3px 18px;color:{ACCENT};font-weight:900">{esc(dm_kw)}</span> 입력</div>
      <div class="pill" style="background:{ACCENT};color:{INK}">전송</div></div>"""
        if dm_kw
        else ""
    )
    return f"""
    <div style="position:absolute;inset:0;background:radial-gradient(900px 700px at 50% 85%,{ACCENT_DARK},{INK} 72%)"></div>
    <div style="position:absolute;left:0;right:0;top:56px;text-align:center" class="brand">{SPARK}<b>AI</b> SULAB</div>
    <div class="cvt" style="animation-delay:.2s;position:absolute;left:72px;right:72px;top:210px">
      <div class="pill" style="background:{ACCENT}20;color:{ACCENT};border:1.5px solid {ACCENT}">SAVE &amp; FOLLOW</div>
      <div style="font-weight:900;font-size:96px;line-height:1.15;letter-spacing:-.04em;margin-top:26px">{esc(cta_title)}</div>
      <div style="font-weight:600;font-size:35px;line-height:1.6;color:#C8C8C8;margin-top:38px">{esc(s.get('body', ''))}</div>
    </div>
    {comment_box}
    <div class="cvt" style="animation-delay:1.1s;position:absolute;left:72px;top:{1020 if dm_kw else 780}px;display:flex;gap:16px">
      <div class="pill" style="background:#ffffff18;color:#fff">📌 저장하기</div>
      <div class="pill" style="background:#ffffff18;color:#fff">↗ 공유하기</div>
      <div class="pill" style="background:{ACCENT};color:{INK}">+ 팔로우 @ai.sulab</div>
    </div>
    <div class="foot"><span>Daily AI Tools &amp; Workflows · @ai.sulab</span><span class="brand" style="font-size:20px;color:#777">{SPARK}AI SULAB</span></div>"""


TYPES = {"cover": cover, "body": body, "cta": cta}


def render_video(pg, hp, mp4, seconds=9, fps=30):
    pg.goto(hp.resolve().as_uri())
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(180)
    with tempfile.TemporaryDirectory() as td:
        for f in range(int(round(seconds * fps))):
            t = f * 1000 / fps
            pg.evaluate(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={t}}})")
            pg.screenshot(path=f"{td}/{f:04d}.jpg", type="jpeg", quality=92)
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
                "-i", f"{td}/%04d.jpg",
                "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                "-c:v", "libx264", "-profile:v", "high", "-level", "4.0",
                "-pix_fmt", "yuv420p", "-b:v", "3M", "-maxrate", "3.5M", "-bufsize", "7M",
                "-g", "60", "-x264-params", "open-gop=0:scenecut=0",
                "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
                "-movflags", "+faststart", str(mp4),
            ],
            check=True,
        )


def launch_browser(p):
    for kwargs in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
        try:
            return p.chromium.launch(**kwargs)
        except Exception:
            continue
    return p.chromium.launch()


def main(post_dir, video=False):
    post_dir = pathlib.Path(post_dir)
    c = json.loads((post_dir / "content.json").read_text(encoding="utf-8"))
    out = post_dir / "slides"
    out.mkdir(exist_ok=True)
    n = len(c["slides"])
    with sync_playwright() as p:
        b = launch_browser(p)
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for i, s in enumerate(c["slides"], 1):
            doc = slide_document(s, c, i, n)
            hp = out / f"{i:02d}.html"
            hp.write_text(doc, encoding="utf-8")
            pg.goto(hp.resolve().as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(250)
            pg.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=8500})")
            pg.screenshot(path=str(out / f"{i:02d}.png"))
            if video:
                render_video(pg, hp, out / f"{i:02d}.mp4")
            print(f"rendered slide {i}/{n}")
        b.close()


if __name__ == "__main__":
    main(sys.argv[1], video=("--video" in sys.argv))
