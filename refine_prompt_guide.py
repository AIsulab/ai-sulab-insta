"""Build a reviewed, channel-specific revision. No publishing or network calls."""
import argparse
import html
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
import render as R
import reel2 as V

ROOT = Path(__file__).resolve().parent
POST = ROOT / 'posts/2026-12-04-prompt-guide-revised'
E = lambda t: html.escape(str(t)).replace('\n', '<br>')
PROMPT = '''대상: 독서모임에 처음 참여하는 사람이 읽는 공지예요.
상황: 토요일 오후 2시, 온라인으로 30분 진행해요.
조건: 친근한 존댓말로 써줘. 없는 장소·비용·링크는 만들지 마.
형식: 제목 1개, 본문 5문장, 마지막에 준비물 목록을 써줘.
검토: 빠진 정보는 ‘확인 필요’로 표시하고, 내게 질문해줘.'''
KO = '''AI한테 “잘 써줘”라고만 말하고 있나요?

이번에는 독서모임 공지라는 하나의 상황으로, 요청을 구체화하는 5줄을 보여드려요.

① 대상 — 누가 읽는 글인가요?
② 상황 — 어떤 사실을 전달하나요?
③ 조건 — 어떤 말투와 제한이 필요한가요?
④ 형식 — 어떤 순서와 길이로 받을까요?
⑤ 검토 — 빠진 정보는 어떻게 처리할까요?

7번째 카드의 예시를 복사하고 내 상황에 맞게 바꿔보세요. 한 번에 다 쓰기 어렵다면 대상과 형식부터 추가해도 좋아요.

화면은 가상 상황을 설명하기 위한 연출이며 특정 AI의 실제 응답이 아닙니다. 결과는 모델·입력에 따라 달라져요. 개인정보와 비밀 값은 빼고, 사실은 직접 확인하세요.

저장해두고 다음 요청에 꺼내 쓰세요.
제작 · AI SULAB / 자체 제작 프롬프트 가이드'''
EN = '''Still asking AI to “write it well”?

Use five lines to make your request clearer:
1. Audience: Who will read it?
2. Context: What facts should it include?
3. Constraints: What tone and limits matter?
4. Format: What structure and length do you need?
5. Review: How should missing details be handled?

Swipe to card 7 for a complete example. Adapt it to your task, or start with just the audience and format.

The visuals illustrate a fictional scenario, not an actual response from an AI service. Results vary. Remove private information and verify facts yourself.

Save this for your next prompt.
Created by AI SULAB · Original prompt guide'''
CAPTION = KO + '\n\n— English —\n\n' + EN + '\n\n#AI #프롬프트 #AI활용 #인공지능 #수랩'
DATA = [
 ('cover', '“잘 써줘” 대신\n이 5줄을 붙여보세요', '답변을 다시 고치기 전에,\n내 요청에 빠진 정보부터 채워보세요.', '대상 · 상황 · 조건 · 형식 · 검토'),
 ('compare', '같은 공지, 요청은 다르게', '“독서모임 공지 써줘”에는 독자와 일정이 없어요.\n누가 읽고, 언제 무엇을 하는지 먼저 알려주세요.\nAI가 추측할 빈칸을 줄이는 게 시작이에요.', '왜 답이 막연할까요?'),
 ('audience', '01. 읽을 사람을 정하세요', '독서모임 공지라면 “처음 참여하는 사람”처럼요.\n독자의 배경을 알려주면 설명할 기준이 생겨요.\n직함보다 누가 읽는지를 구체적으로 적어보세요.', '대상 / AUDIENCE'),
 ('context', '02. 사실과 맥락을 주세요', '일정·진행 방식·목적처럼 이미 아는 정보를 적어요.\n아직 정하지 않은 정보는 빈칸으로 남겨두세요.\n장소와 링크를 AI가 지어내게 두지 마세요.', '상황 / CONTEXT'),
 ('constraints', '03. 원하는 조건을 적으세요', '“친근한 존댓말”처럼 말투를 먼저 정하세요.\n“없는 비용·링크는 만들지 마”처럼 제한도 적어요.\n막연한 “좋게”를 확인할 수 있는 조건으로 바꿔요.', '조건 / CONSTRAINTS'),
 ('format', '04. 받을 모양을 정하세요', '제목·본문·준비물처럼 결과의 순서를 지정해요.\n“본문 5문장”처럼 분량도 함께 알려주세요.\n단, 원하는 형식이 나왔는지는 직접 읽어보세요.', '형식 / FORMAT'),
 ('prompt', '05. 검토까지 요청하세요', '빠진 정보는 “확인 필요”로 남기게 요청해요.\n위 5줄의 대상과 상황만 내 내용으로 바꿔보세요.\n프롬프트가 사실 확인을 대신하지는 않아요.', '검토 / REVIEW · 복사해서 쓰는 예시'),
 ('end', '다음 요청에는\n이 5줄부터 꺼내 쓰세요', '한 번에 다 쓰기 어렵다면\n대상과 형식, 두 가지부터 시작해보세요.', '저장해두고 다시 보기'),
]

def card(body, style='', delay=0):
 return f'<div class="item" style="{style};--delay:{delay}s">{body}</div>'

def top(kind):
 tag = '<div class="demo">가상 상황 · 설명용 연출</div>'
 if kind == 'cover':
  return '<div class="grid"></div>' + card('<span class="label">BEFORE</span><h3>공지글 잘 써줘.</h3>', 'left:72px;top:70px;width:590px;transform:rotate(-4deg)', .1) + card('<span class="label lime">REQUEST / 5 LINES</span><h3>누구에게 · 어떤 상황을<br>어떤 조건과 형식으로?</h3><p>마지막엔 빠진 정보까지 확인해요.</p>', 'left:205px;top:282px;width:800px;transform:rotate(3deg)', .7) + tag
 if kind == 'compare':
  return '<div class="grid"></div>' + card('<span class="label">막연한 요청</span><h3>독서모임 공지 써줘.</h3><p>누가 읽나요? 일정은요?<br>장소와 참여 방식은요?</p>', 'left:60px;top:105px;width:445px;height:475px', .1) + card('<span class="label lime">구체적인 요청</span><h3>처음 오는 사람에게<br>온라인 모임 안내</h3><p>토요일 오후 2시 · 30분<br>친근한 말투 · 본문 5문장</p>', 'left:535px;top:145px;width:485px;height:475px', .8) + tag
 if kind == 'audience':
  return '<div class="grid"></div>' + card('<div class="window">SULAB / PROMPT LAB <span>01</span></div><div class="bubble user">처음 참여하는 사람이 읽는<br>독서모임 공지예요.</div><div class="bubble bot">처음 온 독자가 궁금한 것<br><b>언제? 어떻게? 무엇을 준비하나요?</b></div>', 'left:155px;top:72px;width:770px;height:580px', .1) + tag
 if kind == 'context':
  rows = [('일정','토요일 오후 2시'),('방식','온라인 · 30분'),('참여 링크','확인 필요')]
  return '<div class="grid"></div>' + card('<span class="label">BRIEF / 제공된 정보</span><h3>내가 아는 사실부터</h3>'+''.join(f'<div class="row"><span>{a}</span><b>{b}</b></div>' for a,b in rows), 'left:130px;top:78px;width:820px;height:565px;transform:rotate(-2deg)', .1) + tag
 if kind == 'constraints':
  return '<div class="grid"></div>' + card('<span class="label lime">DO / 원하는 조건</span><h3>친근한 존댓말<br>처음 온 사람도 이해하게</h3>', 'left:82px;top:95px;width:790px', .1) + card('<span class="label">DON’T / 제외할 것</span><h3>없는 비용 · 장소 · 링크<br>추측해서 채우지 않기</h3>', 'left:210px;top:365px;width:790px', .8) + tag
 if kind == 'format':
  return '<div class="grid"></div>' + card('<div class="window">OUTPUT / 글의 구조 <span>04</span></div><div class="outline"><em>01</em><div><b>제목 1개</b><p>모임의 내용이 한눈에 보이게</p></div></div><div class="outline"><em>02</em><div><b>본문 5문장</b><p>목적 → 일정 → 참여 방식</p></div></div><div class="outline"><em>03</em><div><b>준비물 목록</b><p>정하지 않은 항목은 확인 필요</p></div></div>', 'left:145px;top:65px;width:790px;height:600px', .1) + tag
 if kind == 'prompt':
  lines=PROMPT.splitlines()
  return '<div class="grid"></div>' + card('<span class="label lime">COPY / 모임 공지 프롬프트</span><div class="copylines">'+''.join(f'<p><b>{E(x.split(":",1)[0])}</b> {E(x.split(":",1)[1])}</p>' for x in lines)+'</div>', 'left:65px;top:60px;width:950px;height:605px;padding:36px', .1) + tag
 return '<div class="grid"></div>' + card('<span class="label lime">YOUR NEXT REQUEST</span><h3 style="font-size:54px">대상 → 상황 → 조건<br>형식 → 검토</h3><p style="font-size:32px">원하는 답을 떠올리고,<br>그 답에 필요한 정보를 먼저 알려주세요.</p>', 'left:95px;top:115px;width:890px;height:470px;transform:rotate(-2deg)', .2) + tag

CSS = R.build_fonts_css()+'''
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1350px;overflow:hidden}
body{background:#0e0e0e;color:white;font-family:P,'Malgun Gothic',sans-serif;word-break:keep-all}
.hero{position:absolute;left:0;top:0;width:1080px;height:740px;background:#f4f2ec;color:#111;overflow:hidden}
.grid{position:absolute;inset:0;background-image:linear-gradient(#00000009 1px,transparent 1px),linear-gradient(90deg,#00000009 1px,transparent 1px);background-size:52px 52px}
.item{position:absolute;background:white;border:1px solid #1111110d;border-radius:32px;padding:40px;box-shadow:0 22px 55px #00000013;animation:appear .6s var(--delay) both}
@keyframes appear{from{opacity:0;translate:0 28px}to{opacity:1;translate:0 0}}
@keyframes line{from{opacity:0;translate:0 18px}to{opacity:1;translate:0 0}}
h3{font-size:39px;line-height:1.32;letter-spacing:-.035em;margin:25px 0 18px;font-weight:800}
p{font-size:28px;line-height:1.55;margin:14px 0;color:#575757;font-weight:500}
.label{display:inline-block;font-size:21px;letter-spacing:.04em;font-weight:800;color:#666;border-radius:30px;background:#efefeb;padding:9px 18px}
.lime{background:#c6ff3d;color:#182000}.demo{position:absolute;bottom:22px;right:40px;color:#777;font-size:19px;font-weight:500}
.window{font-size:23px;border-bottom:1px solid #e1e1db;padding-bottom:22px;font-weight:700;color:#777}.window span{float:right;color:#111}
.bubble{font-size:34px;line-height:1.45;padding:26px 30px;border-radius:22px;animation:line .6s both}
.user{background:#ededf0;margin:30px 0 22px 60px;animation-delay:.65s}.bot{background:#c6ff3d;margin-right:30px;animation-delay:1.7s;font-size:29px}.bot b{font-size:32px}
.row{padding:22px 0;border-bottom:1px solid #e5e5df;display:flex;align-items:center;gap:38px;font-size:31px;animation:line .5s both}.row span{color:#777;width:150px}.row:nth-of-type(2){animation-delay:.7s}.row:nth-of-type(3){animation-delay:1.2s}.row:nth-of-type(4){animation-delay:1.7s}
.outline{display:flex;gap:25px;padding:22px 0;animation:line .5s both}.outline:nth-of-type(2){animation-delay:.7s}.outline:nth-of-type(3){animation-delay:1.2s}.outline:nth-of-type(4){animation-delay:1.7s}.outline em{font-size:25px;font-style:normal;background:#c6ff3d;padding:12px;border-radius:16px;align-self:start}.outline b{font-size:34px}.outline p{margin:8px 0 0;font-size:27px}
.copylines{margin-top:20px}.copylines p{font-size:27px;line-height:1.48;padding:12px 0;border-bottom:1px solid #eee;color:#333;margin:0;animation:line .5s both}.copylines b{display:inline-block;min-width:64px;color:#111}.copylines p:nth-child(1){animation-delay:.4s}.copylines p:nth-child(2){animation-delay:.8s}.copylines p:nth-child(3){animation-delay:1.2s}.copylines p:nth-child(4){animation-delay:1.6s}.copylines p:nth-child(5){animation-delay:2s}
.panel{position:absolute;left:72px;right:72px;top:790px}.kicker{font-size:22px;color:#aaa;font-weight:600;letter-spacing:.025em}.number{display:inline-flex;border:2px solid #c6ff3d;border-radius:50%;width:52px;height:52px;align-items:center;justify-content:center;font-size:25px;color:#c6ff3d;margin-right:18px}
h1{font-size:57px;line-height:1.22;letter-spacing:-.03em;margin:27px 0 25px;font-weight:850}.description{font-size:30px;line-height:1.8;color:#ccc;letter-spacing:-.015em}.description strong{color:#fff;font-weight:650}
.footer{position:absolute;bottom:44px;left:72px;right:72px;display:flex;justify-content:space-between;font-size:20px;color:#8f8f8f}.brand{font-weight:800;letter-spacing:.16em;color:white}.brand b{color:#c6ff3d}.page{position:absolute;top:24px;right:35px;background:#0e0e0e;color:white;font-size:20px;z-index:5;padding:9px 18px;border-radius:30px}
'''

def scene(index, portrait=False):
 kind,title,body,kicker=DATA[index]
 lines=body.splitlines()
 body_html='<br>'.join(E(x) for x in lines[:-1])+('<br>' if len(lines)>1 else '')+'<strong>'+E(lines[-1])+'</strong>'
 css=CSS
 if portrait:
  css+='''html,body{height:1920px}.hero{top:280px;height:740px}.panel{top:1070px;right:150px}h1{font-size:63px;line-height:1.2}.description{font-size:32px;line-height:1.7}.footer{bottom:255px}.topbrand{position:absolute;top:195px;left:72px;font-size:26px}.page{top:305px}'''
 header='<div class="topbrand brand"><b>AI</b> SULAB / PROMPT LAB</div>' if portrait else ''
 return f'<!doctype html><html lang="ko"><meta charset="utf-8"><style>{css}</style><body>{header}<div class="page">{index+1:02d} / 08</div><div class="hero">{top(kind)}</div><div class="panel"><div class="kicker"><span class="number">{index+1}</span>{E(kicker)}</div><h1>{E(title)}</h1><div class="description">{body_html}</div></div><div class="footer"><span>AI SULAB 자체 제작 · 프롬프트 가이드</span><span class="brand"><b>AI</b> SULAB</span></div></body></html>'

def write_copy():
 POST.mkdir(parents=True,exist_ok=True)
 (POST/'slides').mkdir(exist_ok=True)
 (POST/'preview').mkdir(exist_ok=True)
 slides=[{'type':'cover' if i==0 else 'cta' if i==7 else 'body','title':t,'body':b,'visual':k,'num':i,'pill':p} for i,(k,t,b,p) in enumerate(DATA)]
 content={'id':POST.name,'brand':'AI SULAB','category':'PROMPT LAB | AI 요청 설계','source':'AI SULAB 자체 제작 · 가상 상황 예시','sources':[{'url':'https://github.com/AIsulab/ai-sulab-insta','checked_at':'2026-12-04T18:00:00+09:00'}],'dm_keyword':None,'dm_page':None,'slides':slides,'caption_ko':KO,'caption_en':EN,'caption_footer':'Created by AI SULAB · Original editorial guide','hashtags':'#AI #프롬프트 #AI활용 #인공지능 #수랩','publication_status':'review_only'}
 (POST/'content.json').write_text(json.dumps(content,ensure_ascii=False,indent=2),encoding='utf-8')
 (POST/'caption.txt').write_text(CAPTION,encoding='utf-8')
 (POST/'prompts.txt').write_text(PROMPT,encoding='utf-8')
 assert len(CAPTION)<=2200
 threads='AI한테 “잘 써줘”라고만 하고 있다면, 이 5줄을 채워보세요.\n\n대상: 누가 읽나요?\n상황: 어떤 사실을 전달하나요?\n조건: 말투와 제한은?\n형식: 순서와 길이는?\n검토: 모르는 정보는 어떻게 처리하나요?\n\n카드 속 예시는 하나의 모임 공지를 구체화하는 흐름이에요. 마지막엔 “빠진 정보는 확인 필요로 표시하고 질문해줘”를 붙여보세요.\n\n설명용 가상 예시이며 실제 AI 응답은 아닙니다. 사실은 직접 확인하세요.'
 xposts=['“독서모임 공지 써줘”에 빠진 5가지.\n누가 읽는지, 어떤 상황인지, 말투·제한, 순서·길이, 검토 기준.\n이 빈칸을 채우는 프롬프트 예시를 정리했어요.\n가상 상황을 설명하는 가이드이며 실제 AI 응답은 아닙니다.','복사해 쓰는 5줄:\n대상: 처음 참여하는 사람\n상황: 토요일 2시, 온라인 30분\n조건: 친근한 존댓말. 없는 비용·링크 금지\n형식: 제목+본문 5문장+준비물\n검토: 빠진 정보는 확인 필요로 표시하고 질문\n\n내 상황으로 바꾸고 사실은 직접 확인하세요.']
 assert len(threads)<=500 and all(len(x)<270 for x in xposts)
 channels={'status':'REVIEW ONLY — no publish authorization assumed for replacement','instagram':{'media':'slides/01.mp4–08.mp4, 4:5, 10 sec each','caption_file':'caption.txt','language':'Korean + English'},'threads':{'media':'slides/01.png–08.png','text':threads,'note':'하나의 완결된 한국어 글. 영어 반복으로 500자 초과시키지 않음'},'x':{'media':'first post: slides/01.png–04.png; reply: slides/05.png–08.png','thread':xposts,'note':'각 글 280자 이하, 첫 글이 독립적으로 읽히게. X에서 @ai.sulab 사용 금지'},'youtube':{'media':'reel.mp4','title':'AI에게 “잘 써줘” 대신 넣을 5줄 | 프롬프트 예시 #shorts','description':KO+'\n\n'+EN+'\n\n복사해서 수정할 프롬프트:\n'+PROMPT,'note':'세로 영상 전용. 상세 설명에 복사 가능한 원문과 영문 설명'},'tiktok':{'media':'reel.mp4','caption':'AI 답변을 다시 고치기 전에, 질문의 빈칸부터 채워보세요. 대상·상황·조건·형식·검토, 5줄로 정리했어요.\n가상 상황을 설명하는 예시이며 실제 AI 응답은 아닙니다. 저장하고 내 요청에 맞게 바꿔보세요.\n#AI #프롬프트 #AI활용','note':'화면 하단·오른쪽 버튼 영역 비움, 불필요한 영어 반복 제외'},'naver':{'title':'AI 프롬프트 작성법: “잘 써줘” 대신 대상·상황·조건·형식·검토 5줄 쓰기','body_file':'blog.html','note':'한국어 상세 설명, 실제 입력 예시, 이미지 8장, 복사 가능한 원문. 영어 요약은 하단 별도'}}
 (POST/'channel-copy.json').write_text(json.dumps(channels,ensure_ascii=False,indent=2),encoding='utf-8')
 blog='<html lang="ko"><meta charset="utf-8"><style>body{max-width:780px;margin:50px auto;font-family:sans-serif;line-height:1.9;padding:20px}img{width:100%;height:auto}pre{white-space:pre-wrap;background:#f4f2ec;padding:24px}p{font-size:18px}</style><h1>'+E(channels['naver']['title'])+'</h1><p>'+E(KO.split('\n\n')[1])+'</p>'
 for i,(k,t,b,p) in enumerate(DATA):
  blog+=f'<h2>{E(t.replace(chr(10)," "))}</h2><img src="slides/{i+1:02d}.png" alt="{E(t)}"><p>{E(b)}</p>'
  if i==6: blog+='<h3>복사해서 바꿔 쓰는 원문</h3><pre>'+E(PROMPT)+'</pre><p>이 예시의 일정과 모임 정보는 가상입니다. 본인이 제공한 사실로 바꿔 사용하세요. 결과에 없는 사실이 추가되지 않았는지 직접 검토하세요.</p>'
 blog+='<h2>English summary</h2><p>'+E(EN)+'</p><p>제작 · AI SULAB / 특정 서비스의 공식 프롬프트가 아닙니다.</p></html>'
 (POST/'blog.html').write_text(blog,encoding='utf-8')
 print('Bilingual caption:',len(CAPTION),'characters; all channel copy saved',flush=True)

def render_all(video):
 audits=[]
 with sync_playwright() as p:
  browser=R.launch_browser(p)
  pg=browser.new_page(viewport={'width':1080,'height':1350})
  for i in range(8):
   hp=POST/'slides'/f'{i+1:02d}.html';hp.write_text(scene(i),encoding='utf-8')
   pg.goto(hp.as_uri());pg.evaluate('document.fonts.ready');pg.evaluate('document.getAnimations().forEach(a=>{a.pause();a.currentTime=6000})')
   pg.screenshot(path=str(POST/'slides'/f'{i+1:02d}.png'))
   audit=pg.evaluate('''() => ({overflow: [...document.querySelectorAll('.panel,.footer,.item,.copylines')].filter(e=>e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2).map(e=>e.className), panelBottom:document.querySelector('.panel').getBoundingClientRect().bottom, footerTop:document.querySelector('.footer').getBoundingClientRect().top})''')
   audits.append({'slide':i+1,**audit})
   if audit['overflow'] or audit['panelBottom']>audit['footerTop']-20: raise RuntimeError(str(audits[-1]))
   if video:R.render_video(pg,hp,POST/'slides'/f'{i+1:02d}.mp4',seconds=10,fps=30)
   print('Reviewed slide',i+1,flush=True)
  pg.set_viewport_size({'width':1080,'height':1920})
  for i in [0,2,6,7]:
   hp=POST/'preview'/f'portrait-{i+1:02d}.html';hp.write_text(scene(i,True),encoding='utf-8')
   pg.goto(hp.as_uri());pg.evaluate('document.fonts.ready');pg.evaluate('document.getAnimations().forEach(a=>{a.pause();a.currentTime=6000})');pg.screenshot(path=str(hp.with_suffix('.png')))
  browser.close()
 (POST/'layout-check.json').write_text(json.dumps(audits,indent=2),encoding='utf-8')

def reel():
 durations=[4,6,6,6,6,6,10,4]
 def scenes_override(c):
  # The existing encoder consumes body fragments and supplies the enclosing document.
  return [(d,scene(i,True).split('<body>',1)[1].split('</body>',1)[0]) for i,d in enumerate(durations)]
 V.CSS=CSS+'''html,body{height:1920px}.hero{top:280px;height:740px}.panel{top:1070px;right:150px}h1{font-size:63px;line-height:1.2}.description{font-size:32px;line-height:1.7}.footer{bottom:255px}.topbrand{position:absolute;top:195px;left:72px;font-size:26px}.page{top:305px}'''
 V.scenes=scenes_override
 V.main(POST)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--video',action='store_true');parser.add_argument('--reel-only',action='store_true');args=parser.parse_args()
 write_copy()
 if args.reel_only:reel()
 else:render_all(args.video)
