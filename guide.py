"""AI SULAB 가이드형(GUIDE·PROMPT) 캐러셀 테마.

content.json 에 "theme": "guide" 를 넣으면 render.py 가 이 모듈을 쓴다.
제목·본문에서 ==핵심어== 로 감싼 부분은 강조색으로 바뀐다.
본문 슬라이드는 visual 값으로 시연 화면 부품을 고른다(데이터만 바꾸면 매일 재사용):
  prompt  : {"prompt": "복붙할 문장", "app": "Claude"}            프롬프트 입력창 + 복사 버튼
  steps   : {"steps": ["설정 열기", "…", "…"], "app": "Claude"}     체크되는 단계 목록
  chat    : {"chat": [["me","질문"],["ai","답"],…], "app": "ChatGPT"} 대화
  window  : {"app": "Claude", "menu": ["프로젝트","…"], "pick": 0, "panel": ["…","…"]}  앱 화면
  stat    : {"stat": "72", "unit": "개", "label": "…", "chips": ["…"]}  큰 숫자
"""
import re
from render import FONTS, ACCENT, INK, SPARK, esc

CREAM = "#F4F1E8"
DEEP = "#1F2A07"     # 크림 배경 위 강조 글자색 (라임 배경과 짝)

def hl(t):
    """==말== → 강조. 줄바꿈 유지."""
    t = esc(t)
    return re.sub(r"==(.+?)==", lambda m: f'<span class="hl">{m.group(1)}</span>', t)

CSS = FONTS + f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;font-family:P,sans-serif;background:{CREAM};color:{INK};overflow:hidden;word-break:keep-all;-webkit-font-smoothing:antialiased}}
.pat{{position:absolute;inset:0;opacity:.07;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cpath d='M60 38 L64.4 55.6 L82 60 L64.4 64.4 L60 82 L55.6 64.4 L38 60 L55.6 55.6 Z' fill='%230E0E0E'/%3E%3C/svg%3E");background-size:120px 120px}}
.hl{{background:linear-gradient(transparent 52%,{ACCENT} 52%,{ACCENT} 92%,transparent 92%);padding:0 4px}}
.dark .hl{{background:{ACCENT};color:{INK};padding:0 14px;border-radius:14px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.brand{{font-weight:800;letter-spacing:.18em;font-size:22px}}
.brand b{{color:{ACCENT}}}
.numc{{width:84px;height:84px;border-radius:50%;background:{INK};color:{ACCENT};font-weight:900;font-size:44px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 24px #0000002a}}
.ttl{{font-weight:900;font-size:66px;line-height:1.18;letter-spacing:-.035em}}
.sub{{display:inline-block;margin-top:20px;background:{INK};color:#fff;font-weight:700;font-size:26px;padding:10px 24px;border-radius:40px}}
.sub b{{color:{ACCENT}}}
.stage{{position:absolute;left:60px;right:60px;top:400px;height:560px}}
.win{{position:absolute;inset:0;background:#fff;border-radius:34px;box-shadow:0 30px 70px #0000001f,0 0 0 2px #0000000d;overflow:hidden}}
.bar{{height:62px;background:#F7F7F5;border-bottom:2px solid #0000000a;display:flex;align-items:center;padding:0 26px;gap:10px}}
.bar i{{width:16px;height:16px;border-radius:50%;background:#E3E3DF;display:block}}
.bar span{{margin-left:16px;font-weight:700;font-size:22px;color:#8a8a85}}
.demo{{position:absolute;right:26px;top:-46px;font-size:20px;font-weight:600;color:#00000066}}
.txt{{position:absolute;left:72px;right:72px;top:1000px;font-weight:500;font-size:31px;line-height:1.6;color:#3a3a36}}
.txt .last{{display:block;font-weight:800;color:{INK};margin-top:6px}}
.txt .last:before{{content:"→ ";color:#6E9E00}}
.foot{{position:absolute;left:72px;right:72px;bottom:46px;display:flex;justify-content:space-between;align-items:center;font-size:20px;color:#8a8a85;font-weight:500}}
.swipe{{position:absolute;right:40px;top:40px;z-index:6;display:inline-flex;align-items:center;gap:10px;font-weight:800;border-radius:40px;background:{INK};color:#fff;font-size:24px;padding:12px 22px}}
.swipe i{{font-style:normal;color:{ACCENT};display:inline-block;animation:nudge 1s ease-in-out infinite}}
.pill{{display:inline-block;padding:10px 22px;border-radius:40px;font-weight:700;font-size:24px}}
@keyframes up{{from{{opacity:0;translate:0 40px}}to{{opacity:1;translate:0 0}}}}
@keyframes pop{{0%{{opacity:0;scale:.85}}70%{{opacity:1;scale:1.03}}100%{{opacity:1;scale:1}}}}
@keyframes float{{0%,100%{{translate:0 0}}50%{{translate:0 -14px}}}}
@keyframes nudge{{0%,100%{{translate:0 0}}50%{{translate:10px 0}}}}
@keyframes type{{from{{clip-path:inset(0 0 100% 0)}}to{{clip-path:inset(0 0 0 0)}}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes check{{from{{scale:0}}to{{scale:1}}}}
@keyframes press{{0%,100%{{scale:1}}50%{{scale:.92}}}}
@keyframes count{{from{{--n:0}}}}
.u{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
.p{{animation:pop .7s cubic-bezier(.2,.8,.2,1) both}}
"""

# ---------- 시연 부품 ----------
def bar(app):
    return f'<div class="bar"><i></i><i></i><i></i><span>{esc(app)}</span></div>'

def d_prompt(s):
    lines = esc(s["prompt"])
    return f"""<div class="win p" style="animation-delay:.3s">{bar(s.get('app','Claude'))}
      <div style="padding:40px 44px">
        <div style="font-weight:700;font-size:24px;color:#8a8a85">📋 복사해서 붙여 넣기</div>
        <div style="margin-top:22px;background:{CREAM};border:2px solid #0000000f;border-radius:24px;padding:30px 34px;font-size:32px;font-weight:600;line-height:1.55;min-height:250px">
          <div style="animation:type 2.4s steps(6) .9s both">{lines}<span style="display:inline-block;width:3px;height:36px;background:{INK};vertical-align:-6px;margin-left:4px;animation:blink 1s infinite"></span></div></div>
        <div style="display:flex;justify-content:flex-end;gap:14px;margin-top:26px">
          <div class="pill" style="background:#EFEFEA;color:#6b6b66">⌘C 복사</div>
          <div class="pill" style="background:{INK};color:{ACCENT};animation:press .5s 3.3s both">보내기 ↑</div></div>
      </div></div>"""

def d_steps(s):
    items = "".join(
        f"""<div class="u" style="animation-delay:{.6+k*.45}s;display:flex;align-items:center;gap:24px;padding:26px 30px;border-radius:22px;background:{'#F7FBEA' if True else '#fff'};border:2px solid #0000000a;margin-bottom:18px">
          <div style="width:52px;height:52px;border-radius:50%;background:{INK};color:{ACCENT};display:flex;align-items:center;justify-content:center;font-weight:900;font-size:28px;animation:check .4s {1+k*.45}s both">✓</div>
          <div style="font-weight:700;font-size:32px">{hl(t)}</div></div>"""
        for k, t in enumerate(s["steps"][:4]))
    return f'<div class="win p" style="animation-delay:.3s">{bar(s.get("app","설정"))}<div style="padding:34px 40px">{items}</div></div>'

def d_chat(s):
    out = []
    for k, (who, t) in enumerate(s["chat"][:4]):
        me = who == "me"
        out.append(f"""<div class="u" style="animation-delay:{.6+k*.7}s;display:flex;justify-content:{'flex-end' if me else 'flex-start'};margin-bottom:20px">
          <div class="{'' if me else 'dark'}" style="max-width:720px;font-size:29px;font-weight:600;line-height:1.5;padding:20px 28px;border-radius:{'28px 28px 8px 28px' if me else '28px 28px 28px 8px'};background:{'#EDEDE8' if me else INK};color:{INK if me else '#fff'}">{'' if me else f'<span style="color:{ACCENT};font-weight:800">✦ </span>'}{hl(t)}</div></div>""")
    return f'<div class="win p" style="animation-delay:.3s">{bar(s.get("app","Claude"))}<div style="padding:34px 40px">{"".join(out)}</div></div>'

def d_window(s):
    menu = "".join(
        f'<div style="padding:18px 22px;border-radius:16px;font-weight:700;font-size:26px;margin-bottom:8px;{"background:"+ACCENT+";animation:pop .5s 1.1s both" if k == s.get("pick", 0) else "color:#6b6b66"}">{esc(m)}</div>'
        for k, m in enumerate(s.get("menu", [])[:6]))
    panel = "".join(
        f'<div class="u" style="animation-delay:{1.5+k*.35}s;background:#F7F7F5;border-radius:18px;padding:22px 26px;font-size:27px;font-weight:600;margin-bottom:16px">{hl(p)}</div>'
        for k, p in enumerate(s.get("panel", [])[:4]))
    return f"""<div class="win p" style="animation-delay:.3s">{bar(s.get('app','Claude'))}
      <div style="display:flex;height:calc(100% - 62px)"><div style="width:300px;border-right:2px solid #0000000a;padding:28px 20px">{menu}</div>
      <div style="flex:1;padding:34px 36px">{panel}</div></div></div>"""

def d_stat(s):
    chips = "".join(f'<div class="pill u" style="animation-delay:{1.6+k*.2}s;background:{ACCENT if k==0 else "#EFEFEA"}">{esc(c)}</div>' for k, c in enumerate(s.get("chips", [])[:3]))
    return f"""<div class="win p" style="animation-delay:.3s;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
      <div style="font-weight:700;font-size:28px;color:#8a8a85">{esc(s.get('label',''))}</div>
      <div style="display:flex;align-items:baseline;gap:10px;margin-top:6px"><span class="p" style="animation-delay:.8s;font-weight:900;font-size:220px;letter-spacing:-.06em;line-height:1">{esc(s['stat'])}</span><span style="font-weight:800;font-size:56px">{esc(s.get('unit',''))}</span></div>
      <div style="display:flex;gap:14px;margin-top:30px">{chips}</div></div>"""

DEMOS = {"prompt": d_prompt, "steps": d_steps, "chat": d_chat, "window": d_window, "stat": d_stat}

# ---------- 슬라이드 ----------
def cover(s, c, i, n):
    icon = s.get("icon", "✨")
    tool = esc(c.get("tool", "AI"))
    label = esc(c.get("category") or f"AI GUIDE | {c.get('tool', 'AI')}")
    deco = "".join(
        f'<svg class="p" style="animation-delay:{.2+k*.15}s,0s;position:absolute;left:{x}px;top:{y}px;width:{w}px;opacity:{o}" viewBox="0 0 24 24"><path d="M12 0 L14.2 9.8 L24 12 L14.2 14.2 L12 24 L9.8 14.2 L0 12 L9.8 9.8 Z" fill="{ACCENT}"/></svg>'
        for k, (x, y, w, o) in enumerate([(150, 220, 70, .9), (860, 170, 46, .7), (880, 560, 90, .8), (120, 600, 40, .6)]))
    return f"""<div class="dark" style="position:absolute;inset:0;background:radial-gradient(800px 700px at 50% 34%,#2f4212,{INK} 70%);color:#fff">
      {deco}
      <div class="p" style="animation-delay:.1s;position:absolute;left:50%;top:190px;translate:-50% 0;width:420px;height:420px;border-radius:110px;background:linear-gradient(145deg,#2a2a2a,#121212);box-shadow:0 40px 90px #000a,inset 0 2px 0 #ffffff22,0 0 0 2px #ffffff14;display:flex;align-items:center;justify-content:center">
        <div style="font-size:230px;line-height:1;animation:float 3.4s ease-in-out 1s infinite">{icon}</div></div>
      <div style="position:absolute;left:0;right:0;top:56px;text-align:center" class="brand">{SPARK}<b>AI</b> SULAB</div>
      <div class="u" style="animation-delay:.6s;position:absolute;left:72px;right:72px;bottom:150px">
        <div class="pill" style="border:2px solid #ffffffaa;color:#fff;font-weight:700">{label}</div>
        <div style="font-weight:900;font-size:92px;line-height:1.16;letter-spacing:-.04em;margin-top:28px">{hl(s['title'])}</div></div>
      <div class="foot" style="color:#9a9a9a;bottom:56px"><span style="margin-right:24px">{esc(c['source'])}</span>
        <span style="display:inline-flex;flex-shrink:0;white-space:nowrap;gap:10px;background:{ACCENT};color:{INK};font-size:28px;font-weight:800;padding:14px 26px;border-radius:40px">옆으로 넘기기 <i style="font-style:normal;animation:nudge 1s infinite">→</i></span></div></div>"""

def body(s, c, i, n):
    lines = [l for l in s["body"].split("\n") if l.strip()]
    txt = "<br>".join(hl(l) for l in lines[:-1]) + (f'<span class="last">{hl(lines[-1])}</span>' if lines else "")
    subt = hl(s["sub"]).replace('<span class="hl">', "<b>").replace("</span>", "</b>") if s.get("sub") else ""
    sub = f'<div class="sub u" style="animation-delay:.25s">{subt}</div>' if subt else ""
    swipe = f'<div class="swipe">{i:02d} / {n:02d} · 넘기기 <i>→</i></div>' if i < n else ""
    return f"""<div class="pat"></div>{swipe}
    <div style="position:absolute;left:72px;right:72px;top:96px">
      <div style="display:flex;align-items:center;gap:26px"><div class="numc p">{s['num']}</div>
        <div class="ttl u" style="animation-delay:.1s">{hl(s['title'])}</div></div>{sub}</div>
    <div class="stage"><div class="demo">설명용 연출</div>{DEMOS[s['visual']](s)}</div>
    <div class="txt u" style="animation-delay:.9s">{txt}</div>
    <div class="foot"><span>{esc(s.get('source', c['source']))}</span><span class="brand" style="font-size:20px">{SPARK}AI SULAB</span></div>"""

def cta(s, c, i, n):
    kw = c.get("dm_keyword")
    box = f"""<div class="u" style="animation-delay:.8s;margin-top:60px;background:#1B1B1B;border:2px solid #ffffff1f;border-radius:30px;padding:34px 40px;display:flex;align-items:center;gap:24px">
      <div style="width:70px;height:70px;border-radius:50%;background:#333;display:flex;align-items:center;justify-content:center;font-size:34px">💬</div>
      <div style="flex:1;font-size:34px;font-weight:600;color:#888">댓글에 <span style="color:{ACCENT};border:2px solid {ACCENT};border-radius:12px;padding:2px 16px;font-weight:800">{esc(kw)}</span> 남기면</div>
      <div class="pill" style="background:{ACCENT};color:{INK}">DM 발송</div></div>
      <div class="u" style="animation-delay:1s;font-size:30px;color:#bdbdbd;margin-top:22px;font-weight:600">{esc(c.get('dm_gift','전체 자료를 DM으로 보내드려요'))}</div>""" if kw else ""
    return f"""<div class="dark" style="position:absolute;inset:0;background:radial-gradient(900px 800px at 50% 85%,#24310f,{INK} 70%);color:#fff">
      <div style="position:absolute;left:0;right:0;top:56px;text-align:center" class="brand">{SPARK}<b>AI</b> SULAB</div>
      <div style="position:absolute;left:72px;right:72px;top:220px">
        <div class="u" style="font-weight:900;font-size:100px;line-height:1.15;letter-spacing:-.04em">{hl(s['title'])}</div>
        <div class="u" style="animation-delay:.3s;font-weight:600;font-size:36px;line-height:1.6;color:#BDBDBD;margin-top:40px">{esc(s['body']).replace(chr(10),'<br>')}</div>
        {box}
        <div class="u" style="animation-delay:1.2s;display:flex;gap:16px;margin-top:50px">
          <div class="pill" style="background:#ffffff14;color:#fff">📌 저장</div><div class="pill" style="background:#ffffff14;color:#fff">↗ 공유</div><div class="pill" style="background:#ffffff14;color:#fff">+ 팔로우 @ai.sulab</div></div></div>
      <div class="foot" style="color:#777"><span>Content curated by @ai.sulab</span><span class="brand" style="font-size:20px;color:#666">{SPARK}AI SULAB</span></div></div>"""

TYPES = {"cover": cover, "body": body, "cta": cta}
