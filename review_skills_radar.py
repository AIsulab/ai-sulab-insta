"""Verify decoded motion and package a local review page; no publication."""
import html
import json
import subprocess
from pathlib import Path
import numpy as np
from build_skills_radar import POST, KO, EN, SOURCES

def esc(s): return html.escape(str(s))
def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height','-show_entries','format=duration','-of','json',str(p)],text=True))

def audit():
 results=[]
 for i in range(1,9):
  file=POST/'slides'/f'{i:02d}.mp4'
  info=probe(file)
  assert abs(float(info['format']['duration'])-6.4)<.08
  assert info['streams'][0]['width']==1080 and info['streams'][0]['height']==1350
  # Only the moving information board is measured: headings and progress bar excluded.
  raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-vf','fps=2,crop=936:570:72:390,scale=234:142,format=gray','-f','rawvideo','-pix_fmt','gray','-'])
  frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,142,234).astype(np.float32)
  deltas=np.abs(np.diff(frames,axis=0)).mean(axis=(1,2))
  changed_after_2s=bool((deltas[4:]>.2).any())
  assert changed_after_2s, f'slide {i}: no meaningful board change after 2 sec'
  results.append({'slide':i,'seconds':float(info['format']['duration']),'board_change_after_2_seconds':changed_after_2s,'half_second_board_differences':[round(float(x),3) for x in deltas]})
 info=probe(POST/'reel.mp4')
 assert abs(float(info['format']['duration'])-51.2)<.15
 assert info['streams'][0]['width']==1080 and info['streams'][0]['height']==1920
 assert any(s['codec_name']=='aac' for s in info['streams'])
 report={'review_status':'draft, not approved for publication','source_evidence':'evidence/sources.json','motion_measurement':'Decoded central information board at 2 fps. Excludes the timeline progress indicator. Differences do not by themselves prove editorial quality.','slides':results,'reel':info,'readability':{'heading_px':83,'main_description_px':[40,42],'source_px':26},'narration':'Generic Korean synthetic voice; timed separately per scene.'}
 (POST/'quality-review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print('PASS: 8 decoded motion clips, 51.2 sec 9:16 video and audio stream',flush=True)

def review_page():
 channels=json.loads((POST/'channel-copy.json').read_text(encoding='utf-8'))
 gallery=''.join(f'<article><a href="slides/{i:02d}.png"><img src="slides/{i:02d}.png" alt="AI 스킬 레이더 {i}장"></a><details><summary>{i:02d} · 6.4초 모션 보기</summary><video controls preload="none" poster="slides/{i:02d}.png" src="slides/{i:02d}.mp4"></video></details></article>' for i in range(1,9))
 copy=''
 for name in ['instagram','threads','x','youtube','tiktok','naver']:
  d=channels[name];parts=[]
  for key in ['title','text','caption','description']:
   if key in d:parts.append('<pre>'+esc(d[key])+'</pre>')
  for i,p in enumerate(d.get('posts',[]),1):parts.append('<h4>타래 '+str(i)+'</h4><pre>'+esc(p)+'</pre>')
  if name=='instagram':parts.append('<h4>한국어</h4><pre>'+esc(KO)+'</pre><h4>English</h4><pre>'+esc(EN)+'</pre>')
  if name=='naver':parts.append('<a href="guide.html">상세 원고와 출처 열기 →</a>')
  copy+='<section class="channel"><h3>'+name.upper()+'</h3><p class="muted">'+esc(d.get('media',''))+'</p>'+''.join(parts)+'</section>'
 source=''.join('<li><a href="'+s['url']+'">'+esc(s['name'])+'</a></li>' for s in SOURCES)
 doc='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI SULAB · 오늘의 AI 스킬</title><style>
*{box-sizing:border-box}body{margin:0;background:#f2f1ec;color:#15181b;font-family:'Malgun Gothic',sans-serif;line-height:1.75}main{max-width:1280px;padding:44px 28px;margin:auto}header{border-bottom:1px solid #ccc;padding-bottom:28px}.eyebrow{letter-spacing:.1em;font-size:13px;font-weight:800}.status{background:#c6ff3d;border-radius:20px;padding:5px 12px;margin-left:15px}h1{font-size:38px;line-height:1.3;letter-spacing:-.05em}h2{font-size:24px;margin-top:45px}.lede{font-size:17px;max-width:800px}.muted{font-size:13px;color:#666}nav{display:flex;gap:24px;flex-wrap:wrap;margin-top:20px}a{color:inherit;text-underline-offset:4px}video{background:#0d0e10;width:100%;border-radius:10px}.feature{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:28px;align-items:start;margin-top:30px}.feature>div{min-width:0}.gallery{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}img{display:block;width:100%;border-radius:8px}details{margin-top:10px;font-size:13px}summary{cursor:pointer}article{min-width:0}.copy{display:grid;grid-template-columns:1fr 1fr;gap:20px}.channel{padding:24px;border:1px solid #ddd;border-radius:10px;background:#fff;min-width:0}h3{font-size:16px}h4{font-size:13px;color:#777}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.9 'Malgun Gothic',sans-serif}.sources{border-top:1px solid #ccc;margin-top:40px;padding-top:20px}@media(max-width:900px){.feature,.copy{grid-template-columns:1fr}.feature video{max-height:640px}.gallery{grid-template-columns:repeat(2,minmax(0,1fr))}h1{font-size:29px}}
</style><main><header><div class="eyebrow">AI SULAB / SKILL RADAR <span class="status">검토용 · 미게시</span></div><h1>오늘의 AI 스킬<br>검색 · 브라우저 · 영상</h1><p class="lede">12월 4일 skills.sh의 24시간 설치 지표와 공식 GitHub에서 확인한 3개. find-skills, agent-browser, HyperFrames의 역할과 사용 경로를 설명합니다.</p><p class="muted">이 3개는 편집 선정이며 전체 순위 TOP3가 아닙니다. 최신 스킬 설치 지표와 GitHub 별 개수는 서로 다른 지표입니다. 기존 공개 게시물은 변경하지 않았습니다.</p><nav><a href="#motion">움직임 미리보기</a><a href="#slides">캐러셀 8장</a><a href="#copy">채널별 원고</a><a href="#sources">공식 출처</a></nav></header><div class="feature" id="motion"><div><h2>19초 모션 미리보기</h2><video controls preload="metadata" poster="slides/03.png" src="preview/motion-preview.mp4"></video><p class="muted">검색 명령 입력과 결과 표시 → 페이지 읽기·요소 실행·결과 확인 → 움직이는 영상 예시. 실제로 움직이는 부분을 바로 볼 수 있도록 본문 3개 장면을 발췌했습니다.</p></div><div><h2>전체 세로 영상</h2><video controls preload="metadata" poster="preview/portrait-01.png" src="reel.mp4"></video><p class="muted">51.2초 · 9:16 · 한국어 내레이션</p></div></div><h2 id="slides">캐러셀 8장</h2><p class="muted">1080×1350 · 각 6.4초 · 각 장의 영상은 아래에서 재생할 수 있습니다. 이미지는 원본 크기로 열립니다.</p><div class="gallery">'''+gallery+'''</div><h2 id="copy">채널별 원고</h2><p class="muted">인스타 한영 캡션 / 스레드 독립 요약 / X 짧은 타래 / 쇼츠 상세 설명 / 틱톡 짧은 소개 / 블로그 원문과 사용 경로.</p><div class="copy">'''+copy+'</div><section class="sources" id="sources"><h2>공식 출처와 확인 근거</h2><ul>'+source+'</ul><p><a href="evidence/sources.json">GitHub 메타데이터와 확인 시각</a> · <a href="evidence/skills-sh-trending.txt">skills.sh 화면 기록</a> · <a href="quality-review.json">영상·움직임 검사 기록</a></p><p class="muted">검색 명령은 실제 실행했습니다. 브라우저 작동 장면과 HyperFrames 예시는 공식 설명을 재구성한 그래픽이며 해당 도구 실행 화면을 녹화한 것은 아닙니다.</p></section></main></html>'
 (POST/'review.html').write_text(doc,encoding='utf-8')
 print(POST/'review.html',flush=True)

if __name__=='__main__':
 audit()
 subprocess.run(['ffmpeg','-y','-v','error','-ss','12.8','-i',str(POST/'reel.mp4'),'-t','19.2','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-movflags','+faststart',str(POST/'preview/motion-preview.mp4')],check=True)
 review_page()
