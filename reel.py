"""캐러셀 슬라이드 영상(4:5)을 이어 붙여 릴스·쇼츠용 세로 영상(9:16, 1080x1920)을 만든다.

사용법: python3 reel.py posts/<게시물 폴더> [장당 초, 기본 5]
결과: posts/<게시물 폴더>/reel.mp4
"""
import subprocess, sys, pathlib, tempfile

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
INK = "0x0E0E0E"
LIME = "0xC6FF3D"

def main(post_dir, sec=5.0):
    post = pathlib.Path(post_dir)
    slides = sorted((post / "slides").glob("[0-9][0-9].mp4"))
    with tempfile.TemporaryDirectory() as td:
        parts = []
        for i, s in enumerate(slides):
            out = pathlib.Path(td) / f"p{i:02d}.mp4"
            vf = (f"scale=1080:1350,pad=1080:1920:0:285:color={INK},"
                  f"drawtext=fontfile={FONT}:text='AI':fontcolor={LIME}:fontsize=44:x=(w-tw)/2-92:y=150,"
                  f"drawtext=fontfile={FONT}:text='SULAB':fontcolor=white:fontsize=44:x=(w-tw)/2+40:y=150,"
                  f"drawtext=fontfile={FONT}:text='매일 쉬운 AI 소식  @ai.sulab':fontcolor=0xBDBDBD:fontsize=40:x=(w-tw)/2:y=1700")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(s),
                            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                            "-map", "0:v", "-map", "1:a", "-t", str(sec), "-vf", vf,
                            "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-pix_fmt", "yuv420p", "-r", "30",
                            "-b:v", "4M", "-maxrate", "4.5M", "-bufsize", "9M", "-g", "60", "-x264-params", "open-gop=0:scenecut=0",
                            "-c:a", "aac", "-b:a", "128k", "-ar", "48000", str(out)], check=True)
            parts.append(out)
        lst = pathlib.Path(td) / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-c", "copy", "-movflags", "+faststart", str(post / "reel.mp4")], check=True)
    print("reel:", post / "reel.mp4")

if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 5.0)
