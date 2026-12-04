"""Dated AI-skills news package with a deterministic motion timeline. Never publishes."""
import argparse
import html
import json
from pathlib import Path
import shutil
import subprocess
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright
import numpy as np
import wave
import render as R
import reel2 as AUDIO

ROOT=Path(__file__).resolve().parent
POST=ROOT/'posts/2026-12-04-ai-skills-radar'
KST=timezone(timedelta(hours=9))
SOURCES=[
 {'name':'skills.sh Trending (24h)','url':'https://www.skills.sh/trending','metric':'24-hour installs, rounded values shown by source','observed':'2026-12-04T18:12:00+09:00'},
 {'name':'Vercel Skills','url':'https://github.com/vercel-labs/skills'},
 {'name':'Vercel Agent Browser','url':'https://github.com/vercel-labs/agent-browser'},
 {'name':'HeyGen HyperFrames','url':'https://github.com/heygen-com/hyperframes'},
]
SKILLS=[
 {'name':'find-skills','repo':'vercel-labs/skills','rank':7,'installs':'15.8K','stars':42281,'job':'필요한 스킬 검색'},
 {'name':'agent-browser','repo':'vercel-labs/agent-browser','rank':5,'installs':'21.4K','stars':55416,'job':'웹페이지 읽기·조작'},
 {'name':'HyperFrames','repo':'heygen-com/hyperframes','rank':15,'installs':'13.1K','stars':95588,'job':'HTML → MP4 영상'},
]
SLIDES=[
 ['오늘의 AI 스킬','이 3개 확인하세요','검색 · 브라우저 · 영상','12월 4일, 공식 원문과 설치 지표로 선정'],
 ['최근 24시간','설치 지표를 봤습니다','설치량과 공식 원문을 확인하고,','역할이 다른 도구 3개를 골랐어요.'],
 ['스킬을 찾는 스킬','find-skills','무슨 작업을 할지 정하고 검색하세요.','검색 결과에서 원문과 설치 명령을 확인해요.'],
 ['AI가 웹페이지를','읽고·클릭합니다','agent-browser는 페이지를 읽어','요소를 선택하고 결과를 다시 확인해요.'],
 ['HTML로 만들고','MP4로 뽑습니다','영상 프로젝트를 HTML로 만들고','MP4 파일로 렌더링하는 도구예요.'],
 ['검색 · 웹작업 · 영상','맡길 일로 고르세요','스킬은 코딩 에이전트의 작업 지침입니다.','각 도구의 실행 환경은 따로 필요할 수 있어요.'],
 ['영상 스킬이 필요하면','이 명령을 확인하세요','HyperFrames 공식 저장소의 설치 예시예요.','프로젝트 폴더에서 사용할 지침을 추가해요.'],
 ['원문과 사용 경로','캡션에 정리했습니다','오늘 필요한 도구 하나부터 확인하세요.','저장하고 다음 작업에서 꺼내 쓰세요.'],
]
KO='''요즘 AI 스킬, 어디서부터 봐야 할까요?

12월 4일 skills.sh 24시간 설치 지표와 공식 GitHub에서 확인한 3개를 골랐어요.

① find-skills / Vercel
필요한 작업으로 스킬을 검색해요.
예: npx skills find video

② agent-browser / Vercel
AI가 웹페이지를 읽고 요소를 조작하는 CLI예요. 페이지를 읽고 → 실행하고 → 결과를 다시 확인하는 방식이에요.

③ HyperFrames / HeyGen
HTML·CSS·JavaScript로 영상 프로젝트를 만들고 MP4로 렌더링해요.
스킬 추가: npx skills add heygen-com/hyperframes

확인 당시 24시간 설치 표시는 각각 15.8K·21.4K·13.1K였어요. GitHub 별 개수와는 다른 지표이며, 전체 순위 TOP3가 아닌 편집 선정입니다. 순위와 수치는 바뀔 수 있어요.

코딩 에이전트용 스킬과 실행 도구는 구분해주세요. 스킬 추가만으로 모든 환경 설정이 끝나는 것은 아닙니다.

화면은 공식 사용 흐름을 재구성한 설명 그래픽입니다. HyperFrames 장면의 모션은 SULAB이 만든 시각 예시이며 해당 도구의 실행 결과를 녹화한 것이 아닙니다.

제작 · AI SULAB'''
EN='''Three AI tools and skills to explore, selected from the skills.sh 24-hour leaderboard and official GitHub repositories on Dec 4.

find-skills searches for skills by task. agent-browser lets coding agents read and interact with web pages. HyperFrames creates video projects with HTML, CSS and JavaScript and renders MP4.

The displayed 24-hour installs were 15.8K, 21.4K and 13.1K. These are not GitHub stars or an overall top-three ranking. Counts change. Skills and the tools they describe may require separate setup.

Visuals reconstruct documented workflows. The motion example is original SULAB artwork, not a recording of HyperFrames output.'''
CAPTION=KO+'\n\n— English —\n\n'+EN+'\n\nSources\nhttps://skills.sh/trending\nhttps://github.com/vercel-labs/skills\nhttps://github.com/vercel-labs/agent-browser\nhttps://github.com/heygen-com/hyperframes\n\n#AI #클로드 #AI스킬 #GitHub #AI툴'

JS=r'''
const c=document.querySelector('canvas'),g=c.getContext('2d');
const W=1080,H=HEIGHT,portrait=H>1500,A='#C6FF3D',B='#0D0E10',P='#F3F2ED',meta=METADATA;
const sy=portrait?190:70,by=portrait?560:390,bh=portrait?700:570;
const clamp=(v)=>Math.max(0,Math.min(1,v));
const ease=(v)=>1-Math.pow(1-clamp(v),3);
function rr(x,y,w,h,r=24,fill='#fff',stroke=null){g.beginPath();g.roundRect(x,y,w,h,r);if(fill){g.fillStyle=fill;g.fill()}if(stroke){g.strokeStyle=stroke;g.lineWidth=2;g.stroke()}}
function tx(s,x,y,size=44,col='#fff',weight=700,align='left'){g.font=weight+' '+size+'px P';g.fillStyle=col;g.textAlign=align;g.textBaseline='top';g.fillText(s,x,y);g.textAlign='left'}
function fit(s,x,y,max=890,size=42,col='#fff',weight=700){while(size>30){g.font=weight+' '+size+'px P';if(g.measureText(s).width<=max)break;size--}tx(s,x,y,size,col,weight)}
function line(x1,y1,x2,y2,col=A,width=4){g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.strokeStyle=col;g.lineWidth=width;g.stroke()}
function arrow(x,y){g.save();g.translate(x,y);g.beginPath();g.moveTo(0,0);g.lineTo(0,44);g.lineTo(12,31);g.lineTo(23,54);g.lineTo(34,49);g.lineTo(22,26);g.lineTo(40,26);g.closePath();g.fillStyle='#101115';g.fill();g.lineWidth=3;g.strokeStyle='#fff';g.stroke();g.restore()}
function pill(s,x,y,w,col=A,fg=B){rr(x,y,w,52,26,col);tx(s,x+w/2,y+12,25,fg,800,'center')}
function reveal(t,start,fn){const p=ease((t-start)/.65);g.save();g.globalAlpha=p;g.translate(0,30*(1-p));fn();g.restore()}
function common(i,t){g.fillStyle=B;g.fillRect(0,0,W,H);tx('AI SULAB',72,sy,29,A,800);tx('SKILL RADAR  /  12.04',72,sy+46,25,'#9FA3A7',600);tx(String(i+1).padStart(2,'0')+' / 08',1005,sy+8,27,'#AAA',600,'right');
const y=sy+118;tx(TITLES[i][0],72,y,83);tx(TITLES[i][1],72,y+100,83,A);
const fy=portrait?1440:1025;fit(TITLES[i][2],72,fy,portrait?870:936,42,'#F8F8F8',650);fit(TITLES[i][3],72,fy+68,portrait?870:936,40,'#AEB2B7',500);
tx('출처: skills.sh · 공식 GitHub / 2026.12.04 확인',72,H-(portrait?260:62),26,'#92979D',500);
rr(72,H-(portrait?205:22),936,5,2,'#2A2D31');rr(72,H-(portrait?205:22),936*clamp(t/6.4),5,2,A);
}
function board(){rr(72,by,936,bh,30,P)}
function draw(i,t){common(i,t);g.save();
if(i===0){
 const active=Math.min(2,Math.floor(t/2.1));
 const names=['find-skills','agent-browser','HyperFrames'],jobs=['스킬 검색','브라우저 조작','HTML → 영상'];
 for(let k=0;k<3;k++){const p=ease((t-k*.4)/.7),focus=k===active;const yy=by+25+k*176;g.save();g.globalAlpha=p;g.translate((1-p)*180,0);rr(72,yy,936,150,24,focus?A:'#202327');tx('0'+(k+1),106,yy+42,53,focus?B:'#858A90');fit(names[k],212,yy+30,730,60,focus?B:'#fff',800);tx(jobs[k],214,yy+100,30,focus?'#3C4A17':'#9DA3AA',600);tx('GitHub '+(meta[k].stars/1000).toFixed(1)+'K ★',964,yy+105,27,focus?'#3C4A17':'#9DA3AA',600,'right');g.restore()}
 rr(72,by+552,936,50,25,'#151A10');tx('찾기 → 실행 → 제작',540,by+563,29,A,700,'center');
}
if(i===1){board();tx('skills.sh  /  Trending (24h)',110,by+30,31,'#666',700);
 const rows=[['#7','find-skills','15.8K'],['#5','agent-browser','21.4K'],['#15','HyperFrames','13.1K']];
 rows.forEach((r,k)=>reveal(t,.2+k*1.3,()=>{const y=by+105+k*137;rr(100,y,880,115,18,k===Math.min(2,Math.floor(t/2.05))?A:'#fff');tx(r[0],125,y+28,44,B);fit(r[1],245,y+14,460,44,B);tx(r[2],950,y+30,49,B,850,'right');tx('설치 / 최근 24h',247,y+68,26,'#666',500)}));
}
if(i===2){board();rr(104,by+38,872,460,22,'#171A1E');tx('실제 검색 명령',136,by+66,28,A,650);const cmd='$ npx skills find video';const chars=Math.floor(clamp((t-.4)/1.4)*cmd.length);tx(cmd.slice(0,chars),136,by+135,45,'#fff',600);if(t<2.2)rr(136+Math.min(chars*22,765),by+135,5,45,0,A);
 const out=['heygen-com/hyperframes@hyperframes','remotion-dev/skills@remotion-render'];
 out.forEach((s,k)=>reveal(t,2.1+k*1.35,()=>{rr(130,by+228+k*108,812,85,12,'#272B30');fit(s,154,by+245+k*108,770,34,'#E8EBEF',600)}));
 reveal(t,5,()=>pill('실행 확인: 검색 결과에서 발견',198,by+510,684));
}
if(i===3){board();rr(110,by+40,860,364,20,'#fff');rr(110,by+40,860,66,20,'#E5E6E1');tx('example.com',147,by+59,29,'#666',600);tx('Example Domain',150,by+145,55,B,800);tx('공식 README의 예시 페이지',150,by+221,32,'#666',500);rr(150,by+282,255,67,12,t>3.65?A:'#DCE8FF');tx('Learn more',178,by+300,33,B,700);
 if(t>1.5){pill('@e1',415,by+290,120,'#30363D','#fff');line(405,by+315,415,by+315,'#666',2)}
 const p=ease((t-2.4)/1.4);arrow(800-520*p,by+430-115*p);
 const steps=['페이지 읽기','요소 실행','결과 확인'];steps.forEach((s,k)=>{const act=Math.min(2,Math.floor(t/2.05));pill(s,110+k*292,by+465,270,k===act?A:'#DFE1DB',B)});
 tx('작동 방식 재구성 · 실제 브라우저 녹화 아님',110,by+535,25,'#747874',500);
}
if(i===4){board();tx('HyperFrames / HeyGen',110,by+25,32,B,700);rr(110,by+95,398,365,20,'#191E26');rr(530,by+95,440,365,20,'#101114');
 const code=['<h1>HELLO</h1>','color: lime;','timeline.seek(t);'];code.forEach((s,k)=>reveal(t,k*.75,()=>fit(s,138,by+144+k*85,350,31,k===1?A:'#E8EAEE',500)));
 g.save();g.beginPath();g.roundRect(530,by+95,440,365,20);g.clip();g.translate(750,by+280);g.rotate(t*.34);g.strokeStyle=A;g.lineWidth=9;g.strokeRect(-123,-123,246,246);g.rotate(-t*.65);g.strokeStyle='#7C8571';g.lineWidth=3;g.strokeRect(-155,-155,310,310);g.restore();
 rr(572,by+230,356,100,14,A);tx('SULAB',750,by+248,61,B,900,'center');tx('HTML',305,by+402,29,'#A2AAB7',700,'center');tx('MP4',750,by+402,29,'#fff',700,'center');
 const pp=(t/2)%1;line(508,by+280,530,by+280,'#A8B396',4);rr(501+32*pp,by+275,10,10,5,B);
 tx('공식 제작 흐름 재구성 · 자체 제작 모션 예시',110,by+505,28,'#747874',500);
}
if(i===5){board();const jobs=['스킬을 찾고 싶다','웹 작업을 맡긴다','영상을 만든다'],tools=['find-skills','agent-browser','HyperFrames'];jobs.forEach((s,k)=>{let yy=by+60+k*149;reveal(t,.1+k*1.1,()=>{rr(110,yy,430,112,20,'#fff');fit(s,138,yy+35,390,36,B);line(545,yy+56,585,yy+56,'#8E9586',4);rr(592,yy,375,112,20,k===Math.min(2,Math.floor(t/2.05))?A:'#E5E8DD');fit(tools[k],615,yy+35,330,36,B,800)})})}
if(i===6){board();tx('공식 설치 예시 / 프로젝트 폴더',110,by+32,31,'#666',600);rr(110,by+120,860,282,22,'#171A1E');
 const lines=['npx skills add','heygen-com/hyperframes'];lines.forEach((s,k)=>{const n=Math.floor(clamp((t-.3-k*1.4)/1.2)*s.length);fit(s.slice(0,n),146,by+161+k*100,790,48,k?A:'#fff',650)});
 const steps=['스킬 지침 추가','실행 환경 확인','프로젝트 제작'];steps.forEach((s,k)=>reveal(t,3+k*.8,()=>pill(s,110+k*292,by+450,270,k===2?A:'#DFE2D8')));
}
if(i===7){board();tx('원문 링크 3곳',110,by+28,33,'#666',700);const rs=['vercel-labs / skills','vercel-labs / agent-browser','heygen-com / hyperframes'];rs.forEach((s,k)=>reveal(t,k*1.3,()=>{const y=by+100+k*126;rr(110,y,860,102,18,k===Math.min(2,Math.floor(t/2.05))?A:'#fff');fit(s,141,y+28,795,42,B,750)}));
 reveal(t,4.3,()=>pill('저장하고 원문부터 확인하세요',148,by+505,784));
}
g.restore();window.__frameTime=t;}
window.renderAt=draw;
document.fonts.ready.then(()=>{window.ready=true;draw(0,0);if(!location.search.includes('capture')){let begin=performance.now();function run(ts){const t=(ts-begin)/1000;draw(SCENE,t%6.4);requestAnimationFrame(run)}requestAnimationFrame(run)}});
'''

def collect():
    (POST/'evidence').mkdir(parents=True,exist_ok=True)
    evidence={'checked_at':datetime.now(KST).isoformat(),'skills_sh_snapshot':SKILLS,'sources':SOURCES,'repos':[]}
    for item in SKILLS:
        raw=subprocess.check_output(['gh','api','repos/'+item['repo']],text=True,encoding='utf-8')
        d=json.loads(raw)
        evidence['repos'].append({k:d[k] for k in ['full_name','html_url','description','stargazers_count','updated_at','pushed_at']})
        readme=subprocess.check_output(['gh','api','repos/'+item['repo']+'/contents/README.md','-H','Accept: application/vnd.github.raw+json'],text=True,encoding='utf-8')
        (POST/'evidence'/(item['repo'].replace('/','-')+'-README.md')).write_text(readme,encoding='utf-8')
    captured=Path('C:/Users/DESKSUB/.aside/u/0/sessions/2026-12-04_Q3vUnMqIvEJo5Zzq/skills-trending-evidence.txt')
    if captured.is_file():shutil.copy2(captured,POST/'evidence/skills-sh-trending.txt')
    (POST/'evidence/sources.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
    return evidence

def prepare():
    for folder in ['slides','preview','evidence','assets/fonts']: (POST/folder).mkdir(parents=True,exist_ok=True)
    for name in ['Regular','Medium','SemiBold','Bold','ExtraBold','Black']:
        shutil.copy2(ROOT/f'node_modules/pretendard/dist/web/static/woff2/Pretendard-{name}.woff2',POST/f'assets/fonts/{name}.woff2')
    fonts=''.join(f'@font-face{{font-family:P;src:url("../assets/fonts/{n}.woff2");font-weight:{w}}}' for n,w in [('Regular',400),('Medium',500),('SemiBold',600),('Bold',700),('ExtraBold',800),('Black',900)])
    evidence_path=POST/'evidence/sources.json'
    if evidence_path.exists():
        evidence=json.loads(evidence_path.read_text(encoding='utf-8'))
        for item in SKILLS:
            repo=next((r for r in evidence['repos'] if r['full_name']==item['repo']),None)
            if repo:item['stars']=repo['stargazers_count']
    for aspect,height in [('carousel',1350),('portrait',1920)]:
        for i in range(8):
            js=JS.replace('HEIGHT',str(height)).replace('SCENE',str(i)).replace('TITLES',json.dumps(SLIDES,ensure_ascii=False)).replace('METADATA',json.dumps(SKILLS,ensure_ascii=False))
            doc=f'<!doctype html><html lang="ko"><meta charset="utf-8"><style>{fonts}html,body{{margin:0;width:1080px;height:{height}px;overflow:hidden;background:#0D0E10}}canvas{{width:1080px;height:{height}px}}</style><canvas width="1080" height="{height}"></canvas><script>{js}</script></html>'
            (POST/'slides'/f'{aspect}-{i+1:02d}.html').write_text(doc,encoding='utf-8')
    content={'id':POST.name,'category':'AI SKILLS | 12월 4일 레이더','source':'skills.sh 24h · 각 도구 공식 GitHub','sources':[{'url':x['url'],'checked_at':x.get('observed','2026-12-04T18:16:00+09:00')} for x in SOURCES],'caption_ko':KO,'caption_en':EN,'dm_keyword':None,'slides':[{'type':'cover' if i==0 else 'cta' if i==7 else 'body','title':s[0]+'\n'+s[1],'body':s[2]+'\n'+s[3]} for i,s in enumerate(SLIDES)],'publication_status':'review_only','selection_note':'Editorial selection; not overall top 3. Stars and installs are different metrics.'}
    assert len(CAPTION)<=2200,len(CAPTION)
    (POST/'content.json').write_text(json.dumps(content,ensure_ascii=False,indent=2),encoding='utf-8')
    (POST/'caption.txt').write_text(CAPTION,encoding='utf-8')
    th='오늘의 AI 스킬 3개.\n\n• find-skills: 필요한 스킬 검색\n• agent-browser: AI의 웹페이지 읽기·조작\n• HyperFrames: HTML로 만들고 MP4로 렌더링\n\n12/4 skills.sh 24시간 설치 표시는 15.8K·21.4K·13.1K였어요. GitHub 별 수나 전체 TOP3가 아니라 편집 선정입니다.\n\n스킬 지침과 실행 도구는 별도일 수 있어요. 공식 원문과 내 환경을 확인하고 써보세요.\nhttps://skills.sh/trending'
    xs=['오늘의 AI 스킬 레이더.\nfind-skills: 작업에 맞는 스킬 검색\nagent-browser: 웹페이지 읽기·조작\nHyperFrames: HTML → MP4\n\n12/4 skills.sh 24h 설치 지표에서 골랐습니다. 전체 TOP3·GitHub 별 순위가 아닙니다.','검색부터 해보려면:\nnpx skills find video\n\n영상 스킬 지침을 추가하려면:\nnpx skills add heygen-com/hyperframes\n\n코딩 에이전트용이며 실행 환경은 별도 확인하세요.\nhttps://github.com/heygen-com/hyperframes']
    channels={'instagram':{'media':'4:5 animated carousel, 8 × 6.4 sec','copy_file':'caption.txt'},'threads':{'text':th,'media':'PNG carousel; self-contained Korean post'},'x':{'posts':xs,'media':'first post: 01–04 PNG; reply: 05–08 PNG'},'youtube':{'title':'AI 스킬 3개: 찾기·브라우저·영상 | 12월 4일 레이더 #shorts','description':CAPTION,'media':'9:16 dedicated composition; 51.2 sec'},'tiktok':{'caption':'AI 스킬, 필요한 작업으로 골라보세요. 검색은 find-skills, 웹 작업은 agent-browser, 영상은 HyperFrames.\n12/4 skills.sh 설치 지표에서 편집 선정. GitHub 별 순위·전체 TOP3 아님. 화면은 설명용 재구성.\n#AI #클로드 #AI스킬 #AI툴','media':'9:16; concise Korean copy'},'naver':{'title':'12월 4일 AI 스킬 레이더: find-skills·agent-browser·HyperFrames 역할과 공식 사용 경로','file':'guide.html'}}
    assert len(th)<=500 and all(len(x)<=280 for x in xs)
    (POST/'channel-copy.json').write_text(json.dumps(channels,ensure_ascii=False,indent=2),encoding='utf-8')
    guide='<html lang="ko"><meta charset="utf-8"><style>body{max-width:800px;padding:30px;margin:auto;font:18px/1.8 sans-serif}img,video{width:100%}pre{white-space:pre-wrap;background:#eee;padding:20px}</style><h1>'+html.escape(channels['naver']['title'])+'</h1><p>'+html.escape(KO).replace('\n','<br>')+'</p><h2>공식 원문</h2>'+''.join('<p><a href="'+s['url']+'">'+html.escape(s['name'])+'</a></p>' for s in SOURCES)+'<h2>English</h2><p>'+html.escape(EN).replace('\n','<br>')+'</p></html>'
    (POST/'guide.html').write_text(guide,encoding='utf-8')
    print('Prepared',POST,'bilingual caption',len(CAPTION),flush=True)

def render(aspect,video=True):
    height=1350 if aspect=='carousel' else 1920
    with sync_playwright() as p:
        b=R.launch_browser(p);pg=b.new_page(viewport={'width':1080,'height':height})
        clips=[]
        for i in range(8):
            hp=POST/'slides'/f'{aspect}-{i+1:02d}.html';pg.goto(hp.as_uri()+'?capture');pg.wait_for_function('window.ready===true');pg.evaluate(f'renderAt({i},5.8)')
            png=POST/'slides'/f'{i+1:02d}.png' if aspect=='carousel' else POST/'preview'/f'portrait-{i+1:02d}.png'
            pg.screenshot(path=str(png))
            if not video:continue
            target=POST/'slides'/f'{i+1:02d}.mp4' if aspect=='carousel' else POST/'preview'/f'portrait-{i+1:02d}.mp4'
            cmd=['ffmpeg','-y','-v','error','-f','image2pipe','-vcodec','mjpeg','-r','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
            encoder=subprocess.Popen(cmd,stdin=subprocess.PIPE)
            for frame in range(192):
                pg.evaluate(f'renderAt({i},{frame/30})')
                encoder.stdin.write(pg.screenshot(type='jpeg',quality=93))
            encoder.stdin.close()
            if encoder.wait()!=0:raise RuntimeError('encoding failed')
            clips.append(target)
            print(aspect,'scene',i+1,'rendered',flush=True)
        b.close()
    if aspect=='portrait' and video:
        listing=POST/'preview/concat.txt';listing.write_text('\n'.join("file '"+x.as_posix()+"'" for x in clips),encoding='utf-8')
        raw=POST/'preview/silent.mp4';subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(listing),'-c','copy',str(raw)],check=True)
        wav=POST/'assets/music.wav';samples=(AUDIO.music(51.2,[6.4*x for x in range(1,8)])*32767*.35).astype(np.int16)
        with wave.open(str(wav),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(AUDIO.SR);w.writeframes(samples.tobytes())
        subprocess.run(['ffmpeg','-y','-v','error','-i',str(raw),'-i',str(wav),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',str(POST/'reel.mp4')],check=True)
        print('Final video ready',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--collect',action='store_true');ap.add_argument('--aspect',choices=['carousel','portrait'],default='carousel');ap.add_argument('--stills',action='store_true');a=ap.parse_args()
    prepare()
    if a.collect:collect()
    render(a.aspect,video=not a.stills)
