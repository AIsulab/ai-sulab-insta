"""게시 전 영상 규격 점검 (ffprobe).

배경(TASKS B-1): 12-05 인스타 영상 캐러셀이 'Media upload has failed with error code 0' 으로 2회 실패.
같은 날 영상은 규격상 성공한 12-03 영상과 차이가 없어(아래 기준 모두 통과) 원인을 확정하지 못했다.
이 점검은 '규격 때문은 아니다'를 게시 전에 빨리 가르는 용도다. 통과해도 업로드 성공을 보장하지 않는다.

기준 근거
- Meta 콘텐츠 게시 문서: 캐러셀 2~10개, 영상은 MP4(H.264 + AAC)
- 업계 문서(Metricool 등): 비트레이트 25Mbps 이하, HDR 불가 → 'verify' 값은 GEMINI.md R-2 로 재확인
"""
import json
import shutil
import subprocess

RULES = {
    "instagram_carousel": {"ratio": (4 / 5, 1.91), "duration": (3, 60), "max_mbps": 25, "max_mb": 100},
    "instagram_reel": {"ratio": (9 / 16, 9 / 16), "duration": (3, 900), "max_mbps": 25, "max_mb": 300},
}
HDR_TRANSFERS = {"smpte2084", "arib-std-b67"}


def probe(path):
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe 가 없어요 (ffmpeg 설치 필요)")
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def evaluate(info, channel="instagram_carousel"):
    """ffprobe JSON → (errors, warnings). errors 가 있으면 업로드 전에 다시 인코딩한다."""
    r = RULES[channel]
    errors, warnings = [], []
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = info.get("format", {})
    if not v:
        return ["영상 트랙 없음"], warnings
    if v.get("codec_name") != "h264":
        errors.append(f"영상 코덱 {v.get('codec_name')} (H.264 필요)")
    pix = v.get("pix_fmt")
    if pix == "yuvj420p":
        warnings.append("pix_fmt yuvj420p(풀 레인지) — yuv420p 로 다시 인코딩 권장")
    elif pix != "yuv420p":
        errors.append(f"pix_fmt {pix} (yuv420p 필요)")
    if v.get("color_transfer") in HDR_TRANSFERS:
        errors.append("HDR 영상 — SDR 로 다시 인코딩 필요")
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    lo, hi = r["ratio"]
    if h and not (lo - 0.01 <= w / h <= hi + 0.01):
        errors.append(f"화면비 {w}x{h} (허용 {lo:.3f}~{hi:.3f})")
    if a is None:
        warnings.append("소리 트랙 없음 — 무음 AAC 트랙 추가 권장")
    elif a.get("codec_name") != "aac":
        errors.append(f"소리 코덱 {a.get('codec_name')} (AAC 필요)")
    dur = float(fmt.get("duration") or v.get("duration") or 0)
    dlo, dhi = r["duration"]
    if not dlo <= dur <= dhi:
        errors.append(f"길이 {dur:.1f}초 (허용 {dlo}~{dhi}초)")
    mbps = int(fmt.get("bit_rate") or 0) / 1e6
    if mbps > r["max_mbps"]:
        errors.append(f"비트레이트 {mbps:.1f}Mbps (최대 {r['max_mbps']})")
    mb = int(fmt.get("size") or 0) / 1e6
    if mb > r["max_mb"]:
        errors.append(f"파일 {mb:.0f}MB (최대 {r['max_mb']}MB)")
    return errors, warnings


def check_post(post_dir, channel="instagram_carousel"):
    import pathlib
    post_dir = pathlib.Path(post_dir)
    pattern = "slides/[0-9][0-9].mp4" if channel == "instagram_carousel" else "reel.mp4"
    files = sorted(post_dir.glob(pattern))
    results = []
    for f in files:
        errs, warns = evaluate(probe(f), channel)
        results.append({"file": f.relative_to(post_dir).as_posix(), "errors": errs, "warnings": warns})
    if channel == "instagram_carousel" and not 2 <= len(files) <= 10:
        results.append({"file": "(전체)", "errors": [f"캐러셀 영상 {len(files)}개 (2~10개)"], "warnings": []})
    return results
