"""Original Google Vids demo + consumer guide. Local drafts only, never publishes."""
from pathlib import Path
import json, shutil, subprocess, html, asyncio
from playwright.sync_api import sync_playwright
import render as R

ROOT=Path(__file__).resolve().parent
P=ROOT/'posts/2026-12-04-google-vids-free'
SRC='https://blog.google/products-and-platforms/products/workspace/omni-1-2-flash-google-vids/'
ROUNDUP='https://blog.google/innovation-and-ai/technology/ai/google-ai-updates-november-2026/'
SCENES=[
 ('이런 AI 영상,','구글에서 무료로','직접 만든 결과입니다','Google Vids · 720p · 10초 테스트'),
 ('무료 범위는','월 3개 · 최대 15초','Google 계정으로 이용','공식 한도와 실제 생성 길이는 구분하세요'),
 ('만드는 곳은','vids.new','Google 계정으로 로그인','Gemini 앱이 아닌 Google Vids입니다'),
 ('이 순서로','클릭하면 됩니다','세로 동영상 만들기','그다음 「AI 동영상 만들기」 선택'),
 ('무엇을 쓸까?','장면 + 동작 + 카메라','종이 겨울 도시 + 기차 이동','카메라가 앞으로 갔다가 위로 올라가게'),
 ('설정 확인 후','생성 → 결과 확인','이 샘플은 720p · 10초','최대 15초 안내 ≠ 모든 결과가 15초'),
]
LINES=[
 '이 영상, 구글 비즈에서 직접 만들었습니다. 구글 계정으로 무료 생성도 가능해요.',
 '공식 무료 범위는 한 달 세 개, 클립당 최대 십오 초입니다.',
 '브라우저에서 비즈 닷 뉴에 접속하세요. 제미나이 앱이 아닌 구글 비즈입니다.',
 '세로 동영상 만들기를 누르고, 에이아이 동영상 만들기를 선택하세요.',
 '장면, 움직임, 카메라를 적으세요. 저는 종이 도시를 달리는 기차를 요청했어요.',
 '설정을 확인하고 생성하세요. 이번 샘플은 칠백이십 피, 십 초로 나왔습니다.',
]
KO='''구글 계정이 있다면 AI 영상, 여기서 만들어보세요.

Google 공식 안내: Google Vids에서 월 3개, 클립당 최대 15초까지 무료 생성할 수 있어요.

만드는 순서
① 브라우저에서 vids.new 접속 → Google 로그인
② 「세로 동영상 만들기」 → 「AI 동영상 만들기」
③ 장면 + 움직임 + 카메라 동작 입력
④ 생성 설정의 길이·화질 확인 → 생성

이번 영상은 직접 생성한 실제 결과입니다. 설정은 720p·10초였고, 결과도 약 10초였습니다. 공식 안내의 ‘최대 15초’와 구분해주세요. 무료 잔여량은 계정에서 따로 확인하세요.

입력 예시: 눈 내리는 종이 도시에서 빨간 종이 기차가 달린다. 카메라가 천천히 전진하다 위로 올라가 도시 전체를 보여준다. 따뜻한 창문 불빛, 부드러운 움직임, 자막·로고 없음.

이 글은 Gemini 앱/API의 무료 한도 안내가 아닙니다. 11월 5일 발표된 기능을 12월 3일 Google 공식 월간 정리에서 확인하고, 12월 4일 직접 사용했습니다. 제공 조건은 변경될 수 있습니다.

저장해두고 나만의 장면으로 바꿔보세요.
제작 · AI SULAB'''
EN='''Make AI videos in Google Vids: Google says a Google account can generate up to three videos per month at no cost, up to 15 seconds each.

Open vids.new → sign in → create a portrait video → generate an AI video. Describe the scene, action and camera movement, then check generation settings.

This is our actual generated sample: 720p, about 10 seconds. The official maximum is 15 seconds; our sample is not 15 seconds. Check your account's remaining allowance. This is not the Gemini app/API quota.

Announced Nov 5, featured in Google's Dec 3 roundup, tested Dec 4, 2026. Availability and terms may change.'''

def run(args):subprocess.run(args,check=True)

def prepare():
 for d in ['assets','slides','preview','channels']:(P/d).mkdir(parents=True,exist_ok=True)
 font=ROOT/'node_modules/pretendard/dist/web/static/woff2/Pretendard-Bold.woff2'
 shutil.copyfile(font,P/'assets/font.woff2')
 evidence=Path(r'C:\Users\DESKSUB\.aside\u\0\sessions\2026-12-04_Q3vUnMqIvEJo5Zzq\artifacts\vids')
 for name in ['prompt.txt','official-announcement.txt']:
  if (evidence/name).exists():shutil.copyfile(evidence/name,P/'assets'/name)
 caption=KO+'\n\n— English —\n\n'+EN+'\n\nSource\n'+SRC+'\n\n#AI #GoogleVids #AI영상 #무료AI #에이아이'
 assert len(caption)<=2200,len(caption)
 (P/'caption.txt').write_text(caption,encoding='utf-8')
 (P/'content.json').write_text(json.dumps({'topic':'Google Vids 무료 생성 범위와 실제 사용법','publication_status':'draft_requires_user_review','redistribution_allowed':False,'caption_ko':KO,'caption_en':EN,'slides':[{'title':a+' '+b} for a,b,c,d in SCENES],'sources':[{'url':u,'checked_at':'2026-12-04T18:50:00+09:00'} for u in [SRC,ROUNDUP]],'sample':{'generated_with':'Google Vids','width':720,'height':1280,'duration_seconds':10.026667,'setting':'Omni 720p portrait 10s'},'editorial_note':'Nov 5 announcement, Dec 3 roundup; not a launch today. Account remaining quota not verified.'},ensure_ascii=False,indent=2),encoding='utf-8')
 (P/'channels/instagram.txt').write_text(caption,encoding='utf-8')
 (P/'channels/threads.txt').write_text('구글 계정으로 AI 영상 무료 생성하는 곳은 Google Vids예요.\n\n공식 안내는 월 3개·클립 최대 15초. vids.new → 세로 동영상 만들기 → AI 동영상 만들기 순서입니다.\n\n종이 도시를 달리는 기차를 직접 만들어봤고, 제 설정과 결과는 720p·10초였습니다. Gemini 앱의 한도와는 달라요.\n\n11/5 발표, 12/3 공식 정리에서 재확인.\n'+SRC,encoding='utf-8')
 (P/'channels/x.txt').write_text('Google Vids 무료 AI 영상: 공식 안내는 월 3개·최대 15초.\nvids.new → 세로 동영상 → AI 동영상 만들기\n직접 만든 샘플은 720p·10초입니다. Gemini 앱 한도와 구분하세요.\n11/5 발표, 12/3 공식 정리 재확인.\n'+SRC,encoding='utf-8')
 (P/'channels/tiktok.txt').write_text('구글 계정으로 AI 영상 만드는 방법 🎬\nvids.new → 세로 동영상 → AI 동영상 만들기\n공식 무료 범위: 월 3개·최대 15초 / 직접 생성 샘플: 720p·10초\n11/5 발표 기능, 12/4 테스트. 계정별 잔여량 확인!\n#AI영상 #GoogleVids #무료AI\n\n'+EN,encoding='utf-8')
 (P/'channels/youtube.txt').write_text('제목: 구글 AI 영상 무료로 만드는 법｜Google Vids 직접 사용\n\n'+KO+'\n\n'+EN+'\n\n공식 원문: '+SRC+'\n#Shorts #GoogleVids #AI영상',encoding='utf-8')
 (P/'channels/naver.txt').write_text('Google Vids 무료 AI 영상 만들기: 월 3개·최대 15초 안내와 직접 사용 후기\n\n'+KO+'\n\n실제 영어 입력문\n'+(P/'assets/prompt.txt').read_text(encoding='utf-8')+'\n\n순서별 설명\n새 Vids 문서를 만들 때 세로 동영상 만들기를 선택했습니다. AI 동영상 만들기에서 입력문을 넣었고, 설정은 Omni·720p·세로·10초였습니다. 한 번 생성해 실제 영상을 확인했습니다. 최대 15초 기능 안내와 별개로 이번 테스트는 10초 설정입니다. 무료 계정의 잔여량이나 모든 지역의 이용 조건을 실증한 것은 아닙니다.\n\n공식 원문\n'+SRC+'\n'+ROUNDUP+'\n\nEnglish summary\n'+EN,encoding='utf-8')

def layout(i,phase,card=False):
 a,b,c,d=SCENES[i]
 h=1350 if card else 1920
 body=(f'<div class="label">{html.escape(c)}</div><div class="detail">{html.escape(d)}</div>' if phase else '<div class="label">'+(['직접 생성한 실제 AI 영상','무료로 만들 수 있는 개수와 길이','브라우저에서 주소를 입력하세요','새 문서에서 시작하세요','입력문을 이렇게 나눠 쓰세요','입력 후 생성 설정을 확인하세요'][i])+'</div>')
 special=''
 if i==1:special='<div class="metric"><b>3<span>개 / 월</span></b><b>15<span>초 / 최대</span></b></div>'
 if i==2:special='<div class="url">vids.new <span>↗</span></div>'
 if i==3:special='<div class="steps"><p>01　세로 동영상 만들기</p><p>02　AI 동영상 만들기</p></div>'
 if i==4:special='<div class="steps"><p>장면　눈 내리는 종이 도시</p><p>동작　빨간 기차가 달린다</p><p>카메라　전진한 뒤 위로 상승</p></div>'
 return f'''<!doctype html><meta charset="utf-8"><style>
 @font-face{{font-family:p;src:url('assets/font.woff2')}}*{{box-sizing:border-box}}body{{margin:0;width:1080px;height:{h}px;background:transparent;color:#fff;font-family:p;overflow:hidden}}.shade{{position:absolute;inset:0;background:{'linear-gradient(180deg,rgba(6,12,15,.92),rgba(6,12,15,.28) 45%,rgba(6,12,15,.96) 85%)' if i in [0,5] else 'rgba(7,16,20,.9)'}}}.wrap{{position:relative;padding: {'78' if card else '195'}px 85px 0}}.brand{{font-size:28px;letter-spacing:4px;display:flex;justify-content:space-between;color:#d3ff67}}.kicker{{font-size:39px;margin-top:56px;color:#eef4e7}}h1{{font-size:{'86' if card else '88'}px;line-height:1.16;letter-spacing:-5px;margin:17px 0 0;word-break:keep-all;color:#d3ff67}}.body{{position:absolute;left:85px;right:100px;bottom:{'100' if card else '290'}px}}.label{{font-size:43px;line-height:1.38;word-break:keep-all}}.detail{{font-size:29px;color:#d9e0e3;line-height:1.5;margin-top:20px;word-break:keep-all}}.metric{{margin-top:130px;display:flex;gap:55px}}.metric b{{font-size:145px;color:#d3ff67}}.metric span{{display:block;font-size:36px;color:white}}.url{{margin-top:170px;font-size:116px;letter-spacing:-4px;border-bottom:4px solid #d3ff67;padding-bottom:30px}}.url span{{color:#d3ff67}}.steps{{margin-top:{'110' if card else '180'}px;font-size:38px;line-height:1.5}}.steps p{{border-bottom:1px solid #61705b;padding:20px 0;margin:0}}.foot{{position:absolute;left:85px;bottom:{'42' if card else '210'}px;font-size:22px;color:#bcc8ca;letter-spacing:1px}}
 </style><div class="shade"></div><div class="wrap"><div class="brand"><span>AI SULAB</span><span>GOOGLE VIDS / 0{i+1}</span></div><div class="kicker">{a}</div><h1>{b}</h1>{special}</div><div class="body">{body}</div><div class="foot">2026.12.04 확인 · 11.05 발표 기능　/　직접 생성 + 공식 안내</div>'''

def render():
 with sync_playwright() as p:
  browser=R.launch_browser(p)
  page=browser.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1)
  for i in range(6):
   for phase in range(2):
    f=P/'layout.html';f.write_text(layout(i,phase),encoding='utf-8');page.goto(f.as_uri());page.evaluate('document.fonts.ready');page.screenshot(path=str(P/f'assets/overlay-{i}-{phase}.png'),omit_background=True)
   page.set_viewport_size({'width':1080,'height':1350})
   f.write_text(layout(i,1,True)+'<style>body{background:linear-gradient(#08101588,#08101599),url(assets/result.jpg) center/cover}</style>',encoding='utf-8');page.goto(f.as_uri());page.evaluate('document.fonts.ready');page.screenshot(path=str(P/f'slides/{i+1:02d}.png'))
   page.set_viewport_size({'width':1080,'height':1920})
   print('Rendered scene',i+1,flush=True)
  browser.close()
 for i in range(6):
  # Actual moving generated footage throughout; additional instructional text appears halfway.
  filt=f'[0:v]scale=1080:1920,setsar=1[base];[base][1:v]overlay=enable=lt(t\\,3)[a];[a][2:v]overlay=enable=gte(t\\,3),format=yuv420p[v]'
  run(['ffmpeg','-y','-v','error','-stream_loop','-1','-ss',str((i*3)%4),'-i',str(P/'assets/generated.mp4'),'-i',str(P/f'assets/overlay-{i}-0.png'),'-i',str(P/f'assets/overlay-{i}-1.png'),'-filter_complex',filt,'-map','[v]','-t','6','-r','30','-an','-c:v','libx264','-preset','fast','-crf','19',str(P/f'preview/{i+1:02d}.mp4')])
  # Feed carousel video variant retains motion instead of a frozen still.
  run(['ffmpeg','-y','-v','error','-i',str(P/f'preview/{i+1:02d}.mp4'),'-vf','scale=760:1350,pad=1080:1350:(ow-iw)/2:0:color=0x081014','-c:v','libx264','-preset','fast','-crf','20','-an',str(P/f'slides/{i+1:02d}.mp4')])
  print('Encoded scene',i+1,flush=True)
 listing=P/'preview/concat.txt';listing.write_text('\n'.join("file '"+(P/f'preview/{i+1:02d}.mp4').as_posix()+"'" for i in range(6)),encoding='utf-8')
 run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart',str(P/'preview/silent.mp4')])

async def narrate():
 import edge_tts
 folder=P/'assets/narration';folder.mkdir(exist_ok=True)
 for i,line in enumerate(LINES,1):
  mp3=folder/f'{i}.mp3'
  if not mp3.exists():await edge_tts.Communicate(line,voice='ko-KR-SunHiNeural',rate='+10%').save(str(mp3))
  dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(mp3)],text=True))
  run(['ffmpeg','-y','-v','error','-i',str(mp3),'-af',f'atempo={max(1,dur/5.7)},apad=whole_dur=6','-t','6','-ar','48000','-ac','2',str(folder/f'{i}.wav')])
  print('Narration',i,flush=True)
 listing=folder/'concat.txt';listing.write_text('\n'.join("file '"+(folder/f'{i}.wav').as_posix()+"'" for i in range(1,7)),encoding='utf-8')
 run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(listing),'-i',str(P/'preview/silent.mp4'),'-map','1:v','-map','0:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(P/'reel.mp4')])

def review():
 cards=''.join(f'<img src="slides/{i:02d}.png" loading="lazy">' for i in range(1,7))
 channels=''.join('<details><summary>'+f.stem+'</summary><pre>'+html.escape(f.read_text(encoding='utf-8'))+'</pre></details>' for f in (P/'channels').glob('*.txt'))
 (P/'review.html').write_text('''<!doctype html><meta charset="utf-8"><title>AI SULAB · Google Vids</title><style>body{background:#101719;color:#edf4ec;font:18px/1.6 system-ui;max-width:1150px;margin:40px auto;padding:24px}h1{color:#d3ff67}video{max-height:720px;max-width:100%;border-radius:16px}section{display:flex;gap:30px;flex-wrap:wrap}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}.cards img{width:100%}pre{white-space:pre-wrap;background:#192327;padding:24px}summary{cursor:pointer;padding:15px;color:#d3ff67}a{color:#d3ff67}@media(max-width:750px){.cards{grid-template-columns:repeat(2,1fr)}}</style><h1>구글 AI 영상, 월 3개 무료</h1><p>36초 사용 가이드 · 직접 생성 결과 · 한국어 내레이션 · 검토용 미게시 초안</p><section><div><h2>릴스 / 쇼츠 / TikTok</h2><video controls src="reel.mp4" poster="slides/01.png"></video></div><div><h2>실제 생성 원본 · 약 10초</h2><video controls loop src="assets/generated.mp4" poster="assets/result.jpg"></video></div></section><h2>Instagram 캐러셀 · 6장</h2><div class="cards">'''+cards+'</div><h2>채널별 게시 문구</h2>'+channels+f'<h2>출처와 확인 범위</h2><p>2026.11.05 발표 → 12.03 공식 정리 → 12.04 직접 생성. 공식 최대 15초 / 실제 설정과 결과 720p·10초. 계정 잔여량은 미확인.</p><a href="{SRC}">Google 공식 안내</a> · <a href="{ROUNDUP}">12월 3일 공식 정리</a><h2>실제 입력문</h2><pre>'+html.escape((P/'assets/prompt.txt').read_text(encoding='utf-8'))+'</pre>',encoding='utf-8')

if __name__=='__main__':
 import sys
 mode=sys.argv[1] if len(sys.argv)>1 else 'all'
 if mode in ['all','render']:prepare();render()
 if mode in ['all','narrate']:asyncio.run(narrate());review()
