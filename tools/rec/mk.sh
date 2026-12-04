#!/bin/bash
# frames dir -> mp4 with real timing
n=$1
PYTHONUTF8=1 python - "$n" <<'PY'
import json,sys
n=sys.argv[1]; fr=json.load(open(f"{n}/times.json"))
with open(f"{n}/list.txt","w") as f:
    for i,(p,t) in enumerate(fr):
        nxt = fr[i+1][1] if i+1<len(fr) else t+100
        f.write(f"file '{p.split('/')[-1]}'\nduration {(nxt-t)/1000:.3f}\n")
    f.write(f"file '{fr[-1][0].split('/')[-1]}'\n")
print(n, len(fr), fr[-1][1]/1000, "s")
PY
(cd $n && ffmpeg -y -loglevel error -f concat -i list.txt -vf "fps=30,scale=1080:784,format=yuv420p" -c:v libx264 -crf 16 ../$n.mp4)
ffmpeg -y -loglevel error -i $n.mp4 -vf "fps=1/3,scale=360:-1,tile=5x2" -frames:v 1 ${n}_sheet.jpg
