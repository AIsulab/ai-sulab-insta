"""Local review page for the revised creative package. No publishing."""
import html
import json
from refine_prompt_guide import POST, KO, EN

def esc(value): return html.escape(str(value))

def main():
    channels=json.loads((POST/'channel-copy.json').read_text(encoding='utf-8'))
    sections=''
    for key in ['instagram','threads','x','youtube','tiktok','naver']:
        body=channels[key]
        pieces=[]
        for label,field in [('제목','title'),('본문','text'),('소개','caption'),('상세 설명','description'),('편집 기준','note')]:
            if field in body: pieces.append(f'<h4>{label}</h4><pre>{esc(body[field])}</pre>')
        if key=='instagram': pieces.append(f'<h4>한국어 설명</h4><pre>{esc(KO)}</pre><h4>English translation</h4><pre>{esc(EN)}</pre>')
        for i,text in enumerate(body.get('thread',[]),1): pieces.append(f'<h4>타래 {i} · {len(text)}자</h4><pre>{esc(text)}</pre>')
        if key=='naver': pieces.append('<a href="blog.html">블로그 상세 원고 열기 →</a>')
        sections+=f'<section class="channel" id="{key}"><h3>{key.upper()}</h3><p class="muted">{esc(body.get("media",body.get("body_file","")))}</p>{"".join(pieces)}</section>'
    gallery=''.join(f'<article><a href="slides/{i:02d}.png"><img src="slides/{i:02d}.png" alt="수정본 {i}장"></a><details><summary>{i:02d} / 움직이는 장면 보기</summary><video controls preload="none" poster="slides/{i:02d}.png" src="slides/{i:02d}.mp4"></video></details></article>' for i in range(1,9))
    document='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI SULAB · 수정본 검토</title><style>
*{box-sizing:border-box}body{margin:0;background:#f4f2ec;color:#191919;font-family:'Malgun Gothic',sans-serif;line-height:1.7}main{max-width:1280px;margin:auto;padding:44px 28px}header{border-bottom:1px solid #ccc;padding-bottom:32px;margin-bottom:36px}.eyebrow{font-size:13px;letter-spacing:.13em;font-weight:700}.status{background:#c6ff3d;padding:5px 12px;border-radius:20px;font-size:12px;margin-left:16px}h1{font-size:32px;line-height:1.35;letter-spacing:-.05em}h2{font-size:22px;margin-top:45px}h3{font-size:17px}h4{font-size:13px;color:#666;margin-bottom:8px}.muted{color:#666;font-size:14px}.gallery{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}article{min-width:0}img{width:100%;display:block;border-radius:8px}video{width:100%;background:#111;max-height:650px}details{font-size:13px;margin-top:12px}summary{cursor:pointer}.channels{display:grid;grid-template-columns:1fr 1fr;gap:24px}.channel{padding:22px;background:#fff;border:1px solid #e2e0d9;border-radius:10px;min-width:0}pre{font:inherit;font-size:14px;white-space:pre-wrap;overflow-wrap:anywhere;margin:0}a{color:inherit;text-underline-offset:4px}.links{display:flex;flex-wrap:wrap;gap:18px;margin:22px 0}.reel{max-width:340px}.lede{max-width:760px}@media(max-width:900px){.gallery{grid-template-columns:repeat(2,minmax(0,1fr))}.channels{grid-template-columns:1fr}h1{font-size:27px}}
</style><main><header><div class="eyebrow">AI SULAB / EDITORIAL REVIEW <span class="status">수정본 · 미게시</span></div><h1>“잘 써줘” 대신<br>이 5줄을 붙여보세요</h1><p class="lede">하나의 모임 공지 사례를 끝까지 따라가는 8장 가이드. 비교 → 독자 → 맥락 → 조건 → 출력 구조 → 완성 프롬프트로 전개합니다. 화면은 설명용 가상 예시입니다.</p><p class="muted">기존 게시물은 변경하지 않았습니다. 이 페이지에는 게시 버튼이 없으며, 파일을 열거나 영상을 재생해도 배포되지 않습니다.</p><nav class="links"><a href="#slides">캐러셀 8장</a><a href="#reel">세로 영상</a><a href="#copy">6개 채널 원고</a><a href="caption.txt">한영 캡션 원문</a><a href="prompts.txt">복사 가능한 프롬프트</a></nav></header><h2 id="slides">인스타그램 캐러셀</h2><p class="muted">4:5 · 장당 10초 · 이미지를 누르면 원본 크기, ‘움직이는 장면 보기’를 누르면 영상을 확인할 수 있습니다.</p><div class="gallery">'''+gallery+'''</div><h2 id="reel">세로 영상</h2><p class="muted">9:16 · 독립된 세로 레이아웃 · 읽을 시간이 필요한 프롬프트 장면은 10초 유지합니다.</p><div class="reel"><video controls preload="metadata" poster="preview/portrait-01.png" src="reel.mp4"></video></div><h2 id="copy">채널별 원고</h2><p class="muted">같은 파일·설명을 그대로 복제하지 않고 각 채널의 길이·첨부 방식·읽는 흐름에 맞춥니다.</p><div class="channels">'''+sections+'</div></main></html>'
    (POST/'review.html').write_text(document,encoding='utf-8')
    print(POST/'review.html')

if __name__=='__main__':main()
