"""Prepare one original AI SULAB editorial package; does not publish."""
import json
from pathlib import Path

POST = Path(__file__).parent / 'posts/2026-12-04-better-ai-prompts'
PROMPTS = [
 ('먼저 질문하게 하기', '바로 답하지 말고, 내 목표와 조건을 파악하는 질문 3개부터 해줘.', '정보가 부족하면 질문부터.\n질문에 답한 뒤 본문을 요청하세요.\n막연한 요청을 구체화해요.'),
 ('읽을 사람 정하기', 'AI를 처음 쓰는 사람이 읽을 글이야. 전문 용어는 풀고, 예시 1개를 붙여 설명해줘.', '누가 읽는지 먼저 알려주세요.\n독자의 배경과 이해 수준을 적어요.\n설명의 기준을 맞춰요.'),
 ('결과 형태 정하기', '결론 1문장 → 핵심 3개 → 다음 행동 1개 순서로 써줘. 각 항목은 2문장 이내로.', '내용뿐 아니라 형식도 지정해요.\n순서와 길이를 함께 알려주세요.\n원하는 모양으로 요청해요.'),
 ('뻔한 표현 걷어내기', '아래 글에서 추상적인 표현을 찾아줘. 구체적인 행동이나 예시로 바꾸되, 없는 사실은 만들지 마.', '마음에 안 드는 문장을 붙여넣어요.\n추상적인 말을 구체적으로 고쳐요.\n사실을 지어내지 않게 해요.'),
 ('반대 관점도 받기', '이 제안의 약점 3개와 반대 의견을 적어줘. 내가 확인할 정보와 개선안도 구분해줘.', '첫 답을 완성본으로 보지 마세요.\n약점과 반대 관점도 요청해요.\n최종 판단은 직접 해요.'),
]

def main():
 POST.mkdir(parents=True, exist_ok=True)
 slides=[{'type':'cover','hero_badge':'복붙 5문장','cover_cards':[{'tag':'ASK','title':'질문부터'},{'tag':'FORMAT','title':'형식 지정'},{'tag':'CHECK','title':'다시 검토'}], 'title':'AI 답변이 뻔할 때\n이 5문장 바꿔보세요','highlight':'5문장','subtitle':'질문 · 독자 · 형식 · 표현 · 반대 관점'}]
 for i,(title,prompt,body) in enumerate(PROMPTS,1):
  slides.append({'type':'body','num':i,'pill':'복사해서 내 상황에 맞게 수정','title':title,'highlight':'','visual':'prompt_box','visual_data':{'prompt_label':f'PROMPT {i:02d}','prompt':prompt,'result_label':'사용 방법','result':'내 글이나 상황을 붙여넣고 요청하세요.','tags':['원본 예시','결과는 직접 확인']},'body':body})
 slides.append({'type':'body','num':6,'pill':'보내기 전 체크','title':'민감한 정보는 빼세요','visual':'cards','visual_data':{'badge':'CHECK','headline':'입력 전, 출력 후 확인','items':[{'tag':'INPUT','title':'개인정보 삭제','sub':'이름·연락처·비밀 값 제외'},{'tag':'OUTPUT','title':'사실 직접 확인','sub':'숫자·출처·날짜 다시 보기'},{'tag':'EDIT','title':'내 상황에 수정','sub':'그대로 믿거나 제출하지 않기'}]},'body':'개인정보·비밀번호는 넣지 마세요.\n모델과 상황에 따라 답은 달라져요.\n결과의 사실 여부는 직접 확인해요.'})
 slides.append({'type':'cta','title':'저장하고\n다음 질문에 써보세요','body':'오늘은 한 문장만 바꿔보세요.\n바로 쓰는 AI 활용법은 @ai.sulab'})
 caption='AI 답변이 뻔하다면, 질문에 이 5문장을 더해보세요.\n\n① 답하기 전에 질문 3개\n② 읽을 사람과 배경\n③ 결과의 순서와 길이\n④ 추상적인 표현 대신 구체적인 예시\n⑤ 약점과 반대 관점\n\n카드를 넘기면 복사해서 바꿔 쓸 예시가 있어요. 저장해두고 다음 질문에 하나씩 적용해보세요.\n\nAI SULAB 자체 제작 프롬프트 예시입니다. 특정 모델의 공식 기능이나 성능 보장을 뜻하지 않습니다. 개인정보와 비밀 값은 입력하지 말고, 결과의 사실 여부는 직접 확인하세요.\n\n#AI #프롬프트 #AI활용 #인공지능 #aisulab'
 content={'id':POST.name,'brand':'AI SULAB','category':'PROMPT | 바로 쓰는 가이드','source':'AI SULAB 자체 제작 · 프롬프트 예시','sources':[{'url':'https://github.com/AIsulab/ai-sulab-insta','checked_at':'2026-12-04T17:35:00+09:00'}],'dm_keyword':None,'dm_page':None,'slides':slides,'caption_ko':caption,'caption_en':'','hashtags':['#AI','#프롬프트','#AI활용','#인공지능','#aisulab']}
 (POST/'content.json').write_text(json.dumps(content,ensure_ascii=False,indent=2),encoding='utf-8')
 (POST/'caption.txt').write_text(caption,encoding='utf-8')
 short='AI 답변이 뻔할 때, 질문을 바꿔보세요.\n① 먼저 질문 3개 해줘\n② 읽을 사람에 맞춰 설명해줘\n③ 결론→핵심 3개→다음 행동 순서로\n④ 추상적인 표현을 구체적으로\n⑤ 약점과 반대 의견도 알려줘\n\nAI SULAB 자체 제작 예시. 개인정보는 빼고, 결과는 직접 확인하세요.\n#AI #프롬프트'
 (POST/'short-caption.txt').write_text(short,encoding='utf-8')
 (POST/'prompts.txt').write_text('\n\n'.join(f'{i}. {t}\n{p}' for i,(t,p,b) in enumerate(PROMPTS,1)),encoding='utf-8')
 print(POST)

if __name__=='__main__': main()
