import sys; sys.path.insert(0, "rec")
from car import *
SRC_A = "출처 · Anthropic(2026.11.30) · 화면 claude.ai"
SRC_B = "화면 · Anthropic 발표 원문(2026.11.30)"
N = 7
TOP = (0, 0, 1080, 784)
slides = [
 ("c1", R/"a1.mp4", [(0, 13.3, 1)], None, (1, "할 일만 적으면\n프로젝트가 ==바로 시작돼요==", [
   "11월 30일, 클로드 프로젝트가 새로 바뀌었어요.",
   "새 프로젝트에 이름과 하고 싶은 일만 적으면 돼요.",
   "'프로젝트 코디네이터(베타)'를 켜 두면",
   "메인 대화가 일을 맡아 끝까지 관리해요."], SRC_A)),
 ("c2", R/"a2.mp4", [(0, 9, 1), (9, 79, 5)], None, (2, "한 번 말했더니\n==스레드 3개==가 동시에", [
   "코디네이터가 요청을 작업별 스레드로 나눠요.",
   "출시 페이지·FAQ 5개·안내 메일을 한 번에 맡기니",
   "오른쪽에 스레드 3개가 생겨 동시에 진행됐어요.",
   "클라우드 스레드는 노트북을 닫아도 계속 일해요."], SRC_A)),
 ("c3", R/"a3.mp4", [(0, 15, 1)], None, (3, "지침은 한 번만,\n==메모리==는 클로드가", [
   "설정 › 메모리에 '프로젝트 지침'을 적어 두면",
   "새 스레드가 모두 이 지침을 읽고 시작해요.",
   "'자동 메모리'는 클로드가 일하면서 스스로 써요.",
   "앞에서 정한 내용이 다음 작업으로 이어져요."], SRC_A)),
 ("c4", R/"b4.mp4", [(0, 11.2, 1)], None, (4, "쓰던 프로젝트는\n==그대로== 남아요", [
   "기존 프로젝트는 '클래식 프로젝트'가 돼요.",
   "지금처럼 쓸 수 있고, 새로 만들 수도 있어요.",
   "업그레이드는 선택이고, 만든 사람만 할 수 있어요.",
   "원본은 보관되고, 새 작업은 되돌아가지 않아요."], SRC_B)),
 ("c5", R/"b5.mp4", [(0, 10.1, 1)], None, (5, "Team은 ==12월 9일==부터\n기본으로 켜져요", [
   "지금은 Team·Enterprise 플랜 베타예요.",
   "Team은 12월 9일부터 기본으로 켜지고,",
   "Enterprise는 관리자가 직접 켜야 해요.",
   "일반 대화보다 사용 한도가 빨리 줄어요."], SRC_B)),
]
for name, src, segs, blur, (num, title, lines, srcl) in slides:
    clip(src, R/f"{name}_clip.mp4", segs, blur)
    png(body_layer(num, N, title, lines, srcl), OUT/f"{name}.png")
    compose(OUT/f"{name}.png", R/f"{name}_clip.mp4", TOP, OUT/f"{name}.mp4", bg="#ffffff")
    print(name)
# 표지: 스레드가 생기는 장면을 빠르게
clip(R/"a2.mp4", R/"c0_clip.mp4", [(9, 49, 6)])
png(cover_layer("AI NEWS | 클로드", "클로드 프로젝트가\n==완전히 바뀌었어요==", "말 한 번에 일을 나눠서 동시에 처리해요", "출처 · Anthropic(2026.11.30)"), OUT/"c0.png")
compose(OUT/"c0.png", R/"c0_clip.mp4", (90, 150, 900, 654), OUT/"c0.mp4")
# 마무리
png(cta_layer("여러 대화로 나누던 일,\n==프로젝트 하나==로", ["Team·Enterprise라면 12월 9일 전에", "관리자 설정부터 확인해 보세요", "매일 쉬운 AI 소식은 @ai.sulab"]), OUT/"c6.png", transparent=False)
ff("-loop", "1", "-i", str(OUT/"c6.png"), "-t", "5", "-r", "30", "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "17", str(OUT/"c6.mp4"))
for k in range(7):
    ff("-sseof", "-0.3", "-i", str(OUT/f"c{k}.mp4"), "-frames:v", "1", "-update", "1", str(OUT/f"c{k}_last.jpg"))
print("done")
