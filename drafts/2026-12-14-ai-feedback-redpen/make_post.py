"""이 게시물 전용 제작기. 기존 렌더러·운영 설정·게시 상태를 변경하지 않는다.

python drafts/2026-12-14-ai-feedback-redpen/make_post.py [--stills-only]
"""
import argparse
import html
import json
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

POST = pathlib.Path(__file__).resolve().parent
ROOT = POST.parents[1]
W, H, FPS = 1080, 1350, 30
DATA = json.loads((POST / "content.json").read_text(encoding="utf-8"))
FONT = ROOT / "node_modules/pretendard/dist/web/static/woff2"
FONTS = "".join(
    f"@font-face{{font-family:P;src:url('{(FONT / ('Pretendard-' + name + '.woff2')).as_uri()}');font-weight:{weight}}}"
    for name, weight in (("Regular", 400), ("SemiBold", 600), ("Bold", 700), ("ExtraBold", 800), ("Black", 900))
)
CSS = FONTS + """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;overflow:hidden;background:#F5F0E6;font-family:P,'Malgun Gothic',sans-serif;color:#252723;-webkit-font-smoothing:antialiased}
.sheet{position:absolute;width:1080px;height:1350px;overflow:hidden;background:#F5F0E6}
.sheet::before{content:'';position:absolute;inset:0;pointer-events:none;opacity:.2;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' opacity='.12' filter='url(%23n)'/%3E%3C/svg%3E")}
.top{position:absolute;top:48px;left:64px;right:64px;display:flex;justify-content:space-between;align-items:center;font-size:20px;letter-spacing:.08em;font-weight:800;border-bottom:1px solid #25272344;padding-bottom:18px}
.top .red{color:#C63D31}.mono{font-family:Consolas,'Malgun Gothic',monospace;letter-spacing:.06em}
h1{position:absolute;left:64px;right:64px;top:142px;font-size:76px;line-height:1.2;font-weight:900;letter-spacing:-.055em;word-break:keep-all}
h1 em{font-style:normal;color:#C63D31}.deck{position:absolute;left:68px;right:64px;top:342px;font-size:28px;line-height:1.5;color:#6A6B63}
.footer{position:absolute;left:64px;right:64px;bottom:35px;border-top:1px solid #25272344;padding-top:15px;display:flex;justify-content:space-between;font-size:19px;font-weight:600;color:#686B62}
.paper{position:absolute;background:#FFFDFA;border:1px solid #DAD3C6;box-shadow:8px 12px 0 #2527230c;padding:38px}
.tag{display:inline-block;font-size:20px;font-weight:700;letter-spacing:.06em;background:#ECE7DC;border:1px solid #D6CFC0;padding:9px 15px}
.label{font-size:21px;font-weight:700;color:#7D7D70;letter-spacing:.05em}
.big{font-size:48px;line-height:1.4;font-weight:800;letter-spacing:-.025em;word-break:keep-all}
.small{font-size:27px;line-height:1.55;color:#676A60;word-break:keep-all}
.ink{color:#252723}.red{color:#C63D31}.blue{color:#38625B}
.redline{border-bottom:3px solid #C63D31;padding-bottom:4px}
.sticky{background:#F1DDA5;box-shadow:6px 8px 0 #00000008;padding:28px;font-size:32px;line-height:1.4}
.quote{font-size:36px;line-height:1.6;font-weight:700;word-break:keep-all}
.reveal{will-change:opacity,transform}.type{white-space:pre-wrap;overflow-wrap:anywhere;min-height:1.5em}
.type::after{content:'▏';color:#C63D31}.type.finished::after{content:''}
.stamp{border:6px solid currentColor;padding:10px 25px;font-weight:900;font-size:48px;letter-spacing:.04em;transform:rotate(-12deg);color:#C63D31}
.check{border-top:1px solid #DAD3C6;padding:25px 0;font-size:34px;font-weight:700;display:flex;gap:22px;align-items:center}
.check b{color:#38625B;font-size:39px}.check small{font-size:23px;font-weight:600;color:#74776E}
.rule{width:100%;height:1px;background:#DAD3C6;margin:24px 0}
.circle-num{font-size:100px;font-family:Georgia,serif;font-style:italic;color:#C63D31;line-height:1}
.step-box{padding:26px 0;border-top:1px solid #CCC4B6;display:grid;grid-template-columns:80px 1fr;gap:20px;align-items:start}
.pen{position:absolute;right:55px;bottom:170px;transform:rotate(-28deg);width:40px;height:360px;background:linear-gradient(90deg,#9C2C25,#DF5C4B 35%,#BB332A 70%,#882A23);border-radius:12px 12px 0 0;box-shadow:8px 12px 15px #0002;pointer-events:none}
.pen::after{content:'';position:absolute;bottom:-70px;left:0;border-left:20px solid transparent;border-right:20px solid transparent;border-top:70px solid #D3B799}
.pen::before{content:'';position:absolute;top:8px;left:10px;right:10px;height:18px;background:#ECC9BB;border-radius:8px}
.cursor{position:absolute;width:40px;height:50px;color:#C63D31;pointer-events:none;filter:drop-shadow(2px 3px 0 #fff)}
.progress{position:absolute;left:64px;right:64px;bottom:100px;height:3px;background:#DCD4C6;overflow:hidden}
.progress i{display:block;height:100%;background:#C63D31;transform-origin:0 0}
.notice{position:absolute;left:70px;bottom:125px;font-size:23px;color:#686B62}
.arrow{font-family:Georgia,serif;font-size:100px;color:#C63D31}
.reel{height:1920px;background:#E8E2D7}
.reel .sheet{left:75.6px;top:250px;transform:scale(.86);transform-origin:top left;box-shadow:0 20px 80px #25272315}
.reel-head{position:absolute;left:76px;right:76px;top:185px;display:flex;justify-content:space-between;font-size:24px;font-weight:800;color:#626456}
.subtitle{position:absolute;left:70px;right:70px;top:1460px;text-align:center;font-size:42px;font-weight:800;letter-spacing:-.025em;line-height:1.3;color:#252723}
.subtitle em{font-style:normal;color:#C63D31}
.reel .global-progress{position:absolute;top:1560px;left:100px;right:100px;height:4px;background:#D3CABC}
.global-progress i{display:block;height:100%;background:#C63D31;transform-origin:0 0}
"""


def esc(text):
    return html.escape(str(text)).replace("\n", "<br>")


def reveal(body, at=.5, style=""):
    return f'<div class="reveal" data-at="{at}" style="{style}">{body}</div>'


def typed(text, start=.7, end=3, cls="quote"):
    text = text.replace("↵", "\n")
    return f'<div class="type {cls}" data-start="{start}" data-end="{end}" data-text="{html.escape(text, quote=True)}">{esc(text)}</div>'


def arrow(style=""):
    return f'<svg class="cursor" style="{style}" viewBox="0 0 40 50"><path d="M3 3L33 29L21 30L16 43L10 40L15 28L3 31Z" fill="currentColor" stroke="#fff" stroke-width="2"/></svg>'


def art(i):
    if i == 1:
        return f"""
        <div class="paper" style="left:95px;top:430px;width:780px;height:610px;transform:rotate(-5deg)">
          <span class="label">DRAFT / 피드백 요청서</span>
          <div style="margin-top:48px;font-size:42px;font-weight:700">이 문구, 어때?</div>
          <div style="font-size:106px;font-weight:900;color:#B5B7AD;margin-top:45px">좋아요!</div>
          <svg style="position:absolute;left:20px;top:230px;width:680px;height:150px" viewBox="0 0 680 150"><path class="draw" data-start="1" data-end="2.1" d="M22 110Q300 35 650 25M80 130Q380 80 620 55" fill="none" stroke="#C63D31" stroke-width="13" stroke-linecap="round"/></svg>
          {reveal('<div class="stamp">수정할 곳은?</div>',2.4,'position:absolute;left:140px;top:380px;transform:rotate(-8deg)')}
        </div>
        <div class="pen" style="right:125px;bottom:200px"></div>
        {reveal('<div class="sticky" style="font-size:35px;font-weight:800">칭찬 말고<br>고칠 이유를 받자.</div>',3.4,'position:absolute;left:85px;top:1000px;transform:rotate(4deg);width:500px')}
        <div class="notice" style="bottom:108px">초안 검수용 프롬프트 · 전문은 캡션에</div>"""
    if i == 2:
        return f"""
        <div class="paper" style="left:65px;top:430px;width:950px;height:255px;background:#EDE8DD;box-shadow:none">
          <div class="label">막연한 요청</div><div class="big" style="margin-top:24px">“이 홍보 문구 어때?”</div>
          <div class="small" style="margin-top:14px;color:#999B91">좋은 문구예요! 매력적이에요!</div>
        </div>
        {reveal('<div class="arrow">↓</div>',1,'position:absolute;left:490px;top:680px')}
        <div class="paper" style="left:65px;top:815px;width:950px;height:340px;border-top:5px solid #C63D31">
          <div class="label red">검수 요청</div>
          {typed('칭찬은 생략하고,↵모호한 표현과 이유를 찾아 줘.',1.5,4.6,'big')}
          {reveal('<div class="small red" style="margin-top:20px">무엇을 · 몇 개 · 어떤 형식으로</div>',4.7)}
        </div>"""
    if i == 3:
        return f"""
        <div class="paper" style="left:65px;top:440px;width:950px;height:355px;transform:rotate(-2deg)">
          <div class="label">검수할 초안 · 가상의 카페 문구</div>
          <div class="big" style="margin-top:40px"><span class="redline">세상에서 가장</span> 맛있는 커피.<br>매일 <span class="redline">특별한 행복</span>을 드려요.</div>
          {reveal('<div class="small red">무엇이, 누구에게 특별한가요?</div>',1.4,'position:absolute;left:50px;bottom:30px')}
        </div>
        <div style="position:absolute;left:80px;top:855px;width:900px">
          <div class="tag">질문 01 / 문제 찾기</div>
          {typed('모호한 표현을 최대 3개 찾아 줘.↵각각 왜 모호한지 한 줄씩.↵없으면 없다고 해.',1.8,5.1,'quote')}
        </div>"""
    if i == 4:
        cards = [('누구에게?','출근길 손님'),('어떤 사실을?','귀리음료 선택 가능'),('무슨 행동을?','라떼 주문하기')]
        notes=''
        for j,(label,answer) in enumerate(cards):
            notes += reveal(f'<div class="label">{label}</div><div class="big" style="font-size:36px;margin-top:22px">{answer}</div>',.5+j*1.1,f'position:absolute;left:{70+j*312}px;top:{475+(j%2)*35}px;width:285px;height:250px;padding:26px;background:{["#F1DDA5","#E2E9DE","#EDD7CF"][j]};transform:rotate({[-4,3,-2][j]}deg)')
        return notes + f"""<div class="paper" style="left:65px;top:845px;width:950px;height:300px">
          <div class="tag">질문 02 / 빈칸 채우기</div>
          {typed('고쳐 쓰기 전에,↵대상·사실·행동 중 빠진 정보를↵최대 3개 물어봐. 지어내지 마.',2,5.3,'quote')}
        </div><div class="notice">카페 설정은 가상의 예시입니다.</div>"""
    if i == 5:
        return f"""
        <div style="position:absolute;left:70px;top:435px;width:940px">
          <div class="tag">질문 03 / 조건을 지켜 다시 쓰기</div>
          {typed('내가 준 사실만 써서 2안으로.↵고친 이유와 확인할 주장도 표시해.',.5,2.5,'quote')}
        </div>
        {reveal('<div class="label">A / 대상 먼저</div><div class="big" style="margin-top:25px">출근길 한 잔,<br>귀리음료 라떼.</div><div class="small blue" style="margin-top:25px">누구를 위한 메뉴인지 드러냄</div>',2.6,'position:absolute;left:65px;top:730px;width:455px;height:390px;background:#FFFDFA;border:1px solid #DAD3C6;padding:34px;transform:rotate(-2deg)')}
        {reveal('<div class="label">B / 선택지 먼저</div><div class="big" style="margin-top:25px">우유 대신 귀리음료,<br>오늘의 라떼.</div><div class="small blue" style="margin-top:25px">선택할 수 있는 옵션을 드러냄</div>',3.8,'position:absolute;left:555px;top:730px;width:455px;height:390px;background:#E2E9DE;border:1px solid #CBD4C6;padding:34px;transform:rotate(2deg)')}
        <div class="notice">작성 예시입니다. 실제 메뉴·판매 효과를 뜻하지 않습니다.</div>"""
    if i == 6:
        checks=[('대상','출근길 손님이 떠오르나요?'),('사실','제공한 메뉴·옵션만 썼나요?'),('과장','근거 없는 최고·효과를 뺐나요?')]
        content=''
        for j,(label,text) in enumerate(checks):
            content += reveal(f'<div class="check"><b>✓</b><div>{label}<br><small>{text}</small></div></div>',.8+j*1.2)
        return f"""<div class="paper" style="left:90px;top:440px;width:900px;height:610px;transform:rotate(-1deg)">
          <div class="label" style="margin-bottom:36px">최종 확인표 / AI의 지적도 다시 검토</div>{content}
        </div>{reveal('<div class="sticky" style="font-weight:800">AI가 틀렸다면?<br>수정안을 채택하지 않아도 됩니다.</div>',4.4,'position:absolute;left:120px;top:1020px;width:850px;transform:rotate(2deg)')}"""
    if i == 7:
        rows=[('01','문제와 이유 찾기','모호한 표현을 최대 3개.\n각각 이유 한 줄. 없으면 없다고.'),('02','쓰지 말고 먼저 묻기','대상·사실·행동 중 빈칸부터.\n질문은 최대 3개, 답은 지어내지 마.'),('03','준 사실만으로 다시 쓰기','내 답만 써서 2안. 고친 이유와\n확인이 필요한 주장은 따로 표시.')]
        parts=''
        for j,(num,title,body) in enumerate(rows):
            parts+=reveal(f'<div class="step-box"><div class="circle-num" style="font-size:60px">{num}</div><div><div style="font-size:35px;font-weight:800">{title}</div><div class="small" style="margin-top:13px">{esc(body)}</div></div></div>',.4+j*1.3)
        return f'<div class="paper" style="left:65px;top:430px;width:950px;height:750px;padding:36px 42px">{parts}</div><div class="notice">정확한 질문 전문은 캡션에서 복사하세요.</div>'
    return f"""
        <div style="position:absolute;left:80px;top:430px;width:910px">
          <div style="font-family:Georgia,serif;font-style:italic;font-size:132px;color:#C63D31;line-height:1;white-space:nowrap">01 / 02 / 03</div>
          <div class="rule"></div>
          <div class="big" style="margin-top:35px">찾고 → 묻고 → 다시 쓰기</div>
          {reveal('<div class="small" style="font-size:33px;margin-top:30px">AI 답변을 그대로 쓰는 동료에게<br>이 질문 3개를 보내 주세요.</div>',1.4)}
        </div>
        {reveal('<div style="display:flex;align-items:center;gap:28px;font-weight:900;font-size:43px"><svg width="70" height="70" viewBox="0 0 70 70"><path d="M8 34L60 9L42 61L30 42Z M30 42L60 9" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round"/></svg>함께 쓰는 동료에게 공유</div>',2.8,'position:absolute;left:65px;top:940px;width:950px;padding:38px;background:#C63D31;color:#FFFDFA;transform:rotate(-2deg)')}
        <div class="notice" style="bottom:128px;font-size:29px">저장해 두고 다음 초안에 써 보세요.</div>"""


SCRIPT = """
window.seek = (time, captionTime = time) => {
 const clamp = v => Math.max(0,Math.min(1,v));
 document.querySelectorAll('.reveal').forEach(e=>{let p=clamp((time-Number(e.dataset.at))/.38); e.style.opacity=p; e.style.translate=`0 ${(1-p)*24}px`;});
 document.querySelectorAll('.type').forEach(e=>{let p=clamp((time-Number(e.dataset.start))/(Number(e.dataset.end)-Number(e.dataset.start))); let chars=Array.from(e.dataset.text); e.textContent=chars.slice(0,Math.ceil(chars.length*p)).join(''); e.classList.toggle('finished',p>=1);});
 document.querySelectorAll('.draw').forEach(e=>{let p=clamp((time-Number(e.dataset.start))/(Number(e.dataset.end)-Number(e.dataset.start)));let length=e.getTotalLength();e.style.strokeDasharray=length;e.style.strokeDashoffset=length*(1-p);});
 document.querySelectorAll('.progress i').forEach(e=>e.style.transform=`scaleX(${clamp(time/6)})`);
 document.querySelectorAll('.global-progress i').forEach(e=>e.style.transform=`scaleX(${(window.slideIndex-1+clamp(time/6))/8})`);
 document.querySelectorAll('.pen').forEach(e=>e.style.translate=`${Math.sin(time*1.7)*8}px ${Math.cos(time*1.7)*6}px`);
 const sub=document.querySelector('.subtitle'); if(sub){const cs=window.captions;const index=Math.min(cs.length-1,Math.floor(captionTime/1.25));sub.textContent=cs[index];}
};
window.seek(6);
"""


DECKS = {
    1: '칭찬 대신 수정할 근거를 받는 검수법 · 설명용 연출',
    2: '막연한 질문 대신 무엇을·몇 개·어떤 형식으로 고칠지 지정해요',
    3: '1단계 · 막연한 형용사부터 골라내는 질문',
    4: '2단계 · AI가 임의로 지어내지 못하게 빈칸부터 채워요',
    5: '3단계 · 내가 준 사실만으로 비교 가능한 2안을 뽑아요',
    6: '마지막 점검 · AI의 수정안도 같은 3기준으로 걸러요',
    7: '한눈에 보는 3단계 · 전문은 캡션에서 바로 복사',
    8: '칭찬보다 기준이 먼저 · 다음 초안에 바로 써 보세요',
}


def document(i, reel=False):
    slide = DATA['slides'][i-1]
    title = esc(slide['title'])
    # Hook stays visible at t=0. Color only a meaning-bearing phrase.
    title = title.replace('질문 3개', '<em>질문 3개</em>')
    subtitles = json.dumps(slide['subtitles'], ensure_ascii=False).replace('<', '\\u003c')
    sheet = f'''<main class="sheet">
      <div class="top"><span>AI SULAB <span class="red">/ RED PEN CLUB</span></span><span class="mono">{i:02d} — 08</span></div>
      <h1>{title}</h1><div class="deck">{DECKS.get(i, '설명용 연출')}</div>
      {art(i)}
      <div class="progress"><i></i></div>
      <footer class="footer"><span>설명용 연출 · 출처 Anthropic 공식 지침 응용 / 수랩 예시</span><span>@ai.sulab</span></footer>
    </main>'''
    if reel:
        sheet = '<div class="reel-head"><span>AI SULAB · 초안 검수실</span><span>질문 3개</span></div>' + sheet + '<div class="subtitle"></div><div class="global-progress"><i></i></div>'
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>{html.escape(slide['title'])}</title><style>{CSS}</style></head><body class="{'reel' if reel else ''}">{sheet}<script>window.slideIndex={i};window.captions={subtitles};{SCRIPT}</script></body></html>'''


def ffmpeg_frames(page, source, output, duration, fps=FPS):
    page.goto(source.as_uri())
    page.evaluate('document.fonts.ready')
    with tempfile.TemporaryDirectory(prefix='sulab-redpen-') as td:
        for frame in range(round(duration*fps)):
            page.evaluate('(ts)=>window.seek(ts[0],ts[1])', [frame/fps * 6/duration, frame/fps])
            page.screenshot(path=str(pathlib.Path(td)/f'{frame:04d}.jpg'), type='jpeg', quality=90)
        subprocess.run([
            'ffmpeg','-y','-loglevel','error','-framerate',str(fps),'-i',str(pathlib.Path(td)/'%04d.jpg'),
            '-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest',
            '-vf','scale=in_range=full:out_range=limited,format=yuv420p','-c:v','libx264','-preset','fast',
            '-crf','20','-profile:v','high','-level','4.1','-color_range','tv','-r',str(fps),
            '-g','60','-x264-params','open-gop=0','-c:a','aac','-b:a','96k','-movflags','+faststart',str(output)
        ],check=True)


def contact_sheet():
    board=Image.new('RGB',(1080,1480),'#E8E2D7')
    draw=ImageDraw.Draw(board)
    font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',19)
    for i in range(1,9):
        thumb=Image.open(POST/f'slides/{i:02d}.png').convert('RGB').resize((504,630),Image.Resampling.LANCZOS)
        # Larger 2x4 sheet so mobile text is inspectable when zooming.
        x=24+((i-1)%2)*528;y=24+((i-1)//2)*700
        # Full board is resized below only for display; PNGs retain full resolution.
        if i==1:
            board=Image.new('RGB',(1080,2824),'#E8E2D7');draw=ImageDraw.Draw(board)
        board.paste(thumb,(x,y));draw.text((x,y+642),f'{i:02d} / '+DATA['slides'][i-1]['title'].replace('\n',' '),font=font,fill='#252723')
    board.save(POST/'contact-sheet.jpg',quality=94)


def preview():
    cards=''.join(f'<figure><figcaption>{i:02d} / {html.escape(s["title"].replace(chr(10)," "))}</figcaption><video controls loop muted playsinline poster="slides/{i:02d}.png" src="slides/{i:02d}.mp4"></video></figure>' for i,s in enumerate(DATA['slides'],1))
    doc=f'''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>AI SULAB · 빨간 펜 검수실</title><style>body{{margin:0;background:#F5F0E6;color:#252723;font-family:system-ui,sans-serif}}main{{max-width:1100px;margin:auto;padding:32px}}h1{{font-size:36px}}p{{line-height:1.6}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:20px}}figure{{margin:0}}figcaption{{font-size:15px;min-height:48px}}video{{width:100%;border:1px solid #d0c8bc}}a{{color:#a33129}}pre{{white-space:pre-wrap;background:#fff;padding:24px;line-height:1.6}}</style><main><p>AI SULAB / RED PEN CLUB · 미게시 검토본</p><h1>AI가 맨날 좋대요?<br>질문 3개만 바꾸세요</h1><p>8장 × 6초 캐러셀. 각 영상을 눌러 모션을 확인하세요. <a href="reel.mp4">40초 세로 릴스</a> · <a href="caption.txt">캡션</a> · <a href="review.md">검수 기록</a></p><div class="grid">{cards}</div><h2>복사용 캡션</h2><pre>{html.escape((POST/'caption.txt').read_text(encoding='utf-8'))}</pre></main></html>'''
    (POST/'preview.html').write_text(doc,encoding='utf-8')


def main(stills_only=False):
    (POST/'slides').mkdir(exist_ok=True)
    (POST/'reel-scenes').mkdir(exist_ok=True)
    qa=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':W,'height':H},device_scale_factor=1)
        for i in range(1,9):
            src=POST/f'slides/{i:02d}.html';src.write_text(document(i),encoding='utf-8')
            page.goto(src.as_uri());page.evaluate('document.fonts.ready');page.evaluate('window.seek(6)')
            overflow=page.locator('h1,.deck,.footer,.notice,.paper,.sticky').evaluate_all('(es)=>es.filter(e=>e.getBoundingClientRect().right>1080||e.getBoundingClientRect().bottom>1350||e.scrollWidth>e.clientWidth+2).map(e=>({cls:e.className,text:e.innerText}))')
            qa.append({'slide':i,'overflow':overflow})
            page.screenshot(path=str(POST/f'slides/{i:02d}.png'))
            Image.open(POST/f'slides/{i:02d}.png').convert('RGB').save(POST/f'slides/{i:02d}.jpg',quality=93)
            if not stills_only:
                ffmpeg_frames(page,src,POST/f'slides/{i:02d}.mp4',6)
            print(f'캐러셀 {i}/8 완료',flush=True)
        if not stills_only:
            page.set_viewport_size({'width':1080,'height':1920})
            for i in range(1,9):
                src=POST/f'reel-scenes/{i:02d}.html';src.write_text(document(i,reel=True),encoding='utf-8')
                ffmpeg_frames(page,src,POST/f'reel-scenes/{i:02d}.mp4',5)
                print(f'릴스 장면 {i}/8 완료',flush=True)
            listing=POST/'reel-scenes/concat.txt'
            listing.write_text(''.join(f"file '{i:02d}.mp4'\n" for i in range(1,9)),encoding='utf-8')
            subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart',str(POST/'reel.mp4')],check=True)
            page.goto((POST/'reel-scenes/01.html').as_uri());page.evaluate('document.fonts.ready');page.evaluate('window.seek(3)')
            page.screenshot(path=str(POST/'reel_cover.jpg'),type='jpeg',quality=94)
        browser.close()
    (POST/'layout-check.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
    contact_sheet();preview()
    if any(r['overflow'] for r in qa):
        print('일부 요소 경계 확인 필요: layout-check.json',file=sys.stderr)
        return 2
    return 0


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stills-only',action='store_true')
    args=parser.parse_args()
    raise SystemExit(main(args.stills_only))
