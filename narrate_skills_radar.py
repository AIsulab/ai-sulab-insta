"""Generic Korean narration, timed per scene. No voice cloning or publishing."""
import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

POST=Path(__file__).resolve().parent/'posts/2026-12-04-ai-skills-radar'
LINES=[
 '요즘 어떤 에이아이 스킬을 쓸까요? 오늘은 세 가지를 골랐습니다.',
 '스킬스 닷 에스에이치의 최근 이십사 시간 설치 지표에서 확인했습니다.',
 '파인드 스킬스. 영상 같은 작업으로 검색하면 관련 스킬을 찾아볼 수 있습니다.',
 '에이전트 브라우저. 페이지를 읽고, 요소를 클릭하고, 결과를 다시 확인합니다.',
 '하이퍼프레임즈. 에이치티엠엘로 영상 프로젝트를 만들고, 엠피포로 렌더링합니다.',
 '검색, 웹 작업, 영상 제작. 맡길 작업에 맞는 도구부터 고르세요.',
 '영상 스킬 지침을 추가하는 공식 명령입니다. 실행 환경은 별도로 확인하세요.',
 '전체 탑 쓰리 순위가 아닌 편집 선정입니다. 원문 링크는 캡션에서 확인하세요.',
]

async def main():
    folder=POST/'assets/narration';folder.mkdir(parents=True,exist_ok=True)
    entries=[]
    for i,text in enumerate(LINES,1):
        audio=folder/f'{i:02d}.mp3'
        if not audio.exists() or audio.stat().st_size==0:
            await asyncio.wait_for(edge_tts.Communicate(text,voice='ko-KR-SunHiNeural',rate='+15%').save(str(audio)),timeout=40)
        duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(audio)],text=True).strip())
        speed=max(1,duration/6.1)
        target=folder/f'{i:02d}.wav'
        subprocess.run(['ffmpeg','-y','-v','error','-i',str(audio),'-af',f'atempo={speed:.5f},apad=whole_dur=6.4','-t','6.4','-ar','48000','-ac','2',str(target)],check=True)
        entries.append({'scene':i,'text':text,'input_seconds':duration,'tempo':speed,'clip_seconds':6.4})
        print('Narration',i,'ready',round(duration,2),'sec',flush=True)
    listing=folder/'concat.txt';listing.write_text('\n'.join("file '"+(folder/f'{i:02d}.wav').as_posix()+"'" for i in range(1,9)),encoding='utf-8')
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(listing),'-c','copy',str(POST/'assets/narration.wav')],check=True)
    (folder/'script.json').write_text(json.dumps({'voice':'Microsoft ko-KR-SunHiNeural synthetic voice','scenes':entries},ensure_ascii=False,indent=2),encoding='utf-8')
    if (POST/'preview/silent.mp4').exists():
        subprocess.run(['ffmpeg','-y','-v','error','-i',str(POST/'preview/silent.mp4'),'-i',str(POST/'assets/narration.wav'),'-i',str(POST/'assets/music.wav'),'-filter_complex','[1:a]volume=1.0[v];[2:a]volume=0.16[m];[v][m]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',str(POST/'reel.mp4')],check=True)
        print('Narration and quiet music mixed into reel.mp4',flush=True)

if __name__=='__main__':asyncio.run(main())
