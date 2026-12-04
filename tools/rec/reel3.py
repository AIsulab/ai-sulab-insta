"""녹화 클립으로 9:16 릴스: 위 브랜드, 가운데 녹화 카드, 아래 큰 한 줄 자막(1.8초마다), 배경음+효과음."""
import sys, re, json, wave, pathlib, subprocess
import numpy as np
sys.path.insert(0, "ai-sulab-insta"); sys.path.insert(0, "rec")
from render import FONTS, ACCENT, INK, SPARK, esc
import reel2
from car import ff, png, hl
R = pathlib.Path("rec"); O = R / "reel"; O.mkdir(exist_ok=True)
W, H = 1080, 1920
spec = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
HEAD = f"<!doctype html><html><head><meta charset='utf-8'><style>{FONTS}*{{margin:0;padding:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;font-family:P,sans-serif;background:transparent;color:#fff;position:relative;overflow:hidden}}</style></head><body>"
def frame_layer(step, n, cat):
    bars = "".join(f'<span style="flex:1;height:7px;border-radius:4px;background:{ACCENT if k<=step else "#ffffff33"}"></span>' for k in range(n))
    return HEAD + f"""<div style="position:absolute;left:40px;top:300px;width:1000px;height:726px;border-radius:36px;box-shadow:0 0 0 2000px #0E0E0E"></div>
    <div style="position:absolute;left:56px;right:56px;top:176px;display:flex;gap:8px">{bars}</div>
    <div style="position:absolute;left:60px;right:60px;top:210px;display:flex;justify-content:space-between;align-items:center">
      <div style="font-weight:800;font-size:28px;letter-spacing:.18em">{SPARK}<b>AI</b> SULAB</div>
      <div style="font-weight:700;font-size:26px;color:#cfcfcf;border:2px solid #ffffff40;border-radius:40px;padding:8px 22px">{esc(cat)}</div></div></body></html>"""
def cap_layer(text, big=False):
    fs = 96 if big else 76
    return HEAD + f"""<div style="position:absolute;left:64px;right:150px;top:1080px;font-weight:900;font-size:{fs}px;line-height:1.22;letter-spacing:-.04em">{hl(text, '#7FA61C').replace(chr(10),'<br>')}</div></body></html>"""
scenes = spec["scenes"]; n = len(scenes)
vids, cuts, t = [], [], 0.0
for i, sc in enumerate(scenes):
    caps = [(sc["title"], True)] + [(l, False) for l in sc.get("lines", [])]
    dur = 2.4 + 1.9 * (len(caps) - 1)
    png(frame_layer(i, n, spec["category"]), O / f"f{i}.png")
    cps = []
    for k, (c, big) in enumerate(caps):
        png(cap_layer(c, big), O / f"t{i}_{k}.png"); cps.append(O / f"t{i}_{k}.png")
    # 클립을 장면 길이에 맞게 속도 조절
    src = sc.get("clip")
    if src:
        cd = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src]).decode())
        sp = max(cd / dur, 1.0)
        vin = ["-i", src]; cr = sc.get("crop"); crs = f"crop={cr[2]}:{cr[3]}:{cr[0]}:{cr[1]}," if cr else ""
        vf = f"[0:v]setpts=PTS/{sp:.4f},{crs}scale=1000:726:flags=lanczos,tpad=stop_mode=clone:stop_duration={dur}[v]"
    else:
        vin = ["-f","lavfi","-i",f"color=c=#0E0E0E:s=1000x726:d={dur}"]; vf = "[0:v]null[v]"
    ins = vin + ["-loop","1","-i",str(O/f"f{i}.png")] + sum([["-loop","1","-i",str(c)] for c in cps], [])
    fc = [vf, f"color=c=#0E0E0E:s={W}x{H}:r=30:d={dur}[bg]", "[bg][v]overlay=40:300:shortest=1[a0]", "[a0][1:v]overlay=0:0[a1]"]
    last = "a1"; t0 = 0.0
    for k in range(len(cps)):
        t1 = 2.4 + 1.9 * k if k < len(cps) - 1 else dur + 1
        if k > 0: t0 = 2.4 + 1.9 * (k - 1)
        en = f"between(t,{t0:.2f},{(2.4 + 1.9*k) if k < len(cps)-1 else dur+1:.2f})"
        fc.append(f"[{last}][{k+2}:v]overlay=0:0:enable='{en}'[b{k}]"); last = f"b{k}"
    out = O / f"r{i}.mp4"
    ff(*ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-t", f"{dur:.2f}", "-r", "30", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", str(out))
    vids.append((out, dur)); t += dur; cuts.append(t); print("scene", i, round(dur, 1))
cuts = cuts[:-1]
# 이어 붙이기 + 소리
lst = O / "list.txt"; lst.write_text("".join(f"file '{v.resolve().as_posix()}'\n" for v, _ in vids))
ff("-f","concat","-safe","0","-i",str(lst),"-c","copy",str(O/"v.mp4"))
a = (reel2.music(t, cuts) * 32767).astype(np.int16)
with wave.open(str(O/"a.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(reel2.SR); w.writeframes(a.tobytes())
out = pathlib.Path(spec["out"])
ff("-i",str(O/"v.mp4"),"-i",str(O/"a.wav"),"-c:v","libx264","-profile:v","high","-level","4.1","-pix_fmt","yuv420p","-b:v","6M","-maxrate","7M","-bufsize","14M","-g","60",
   "-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",str(out))
ff("-ss","1.0","-i",str(out),"-frames:v","1","-q:v","2",str(out.with_name("reel_cover.jpg")))
print("reel", out, round(t, 1), "s")
