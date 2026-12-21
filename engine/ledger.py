"""게시 기록(채널별 상태)과 중복 게시 방지·실패 복구 판단.

파일
- posts/<폴더>/published.json : 기존 형식 그대로 유지한다. Aside 는 "이 파일이 있는 폴더만" 올리므로
  (prompts/aside-operator.md) 게시가 실제로 성공한 뒤에만 만들거나 고친다.
- posts/<폴더>/publish_state.json : 2.0 채널별 상태. 시도 횟수·오류·실행 ID 를 남긴다.

상태: planned → pending(실행 요청함, 결과 미확인) → success | failed
- success 인 채널은 다시 올리지 않는다.
- pending 인 채널은 '실행 기록부터 확인'(AUTOMATION.md 6장) 전까지 다시 올리지 않는다.
- failed 는 max_attempts 미만이면 재시도 가능.
"""
import datetime as dt
import json
import pathlib

from . import publishing

STATE_FILE = "publish_state.json"
LEGACY_FILE = "published.json"
STATUSES = ("planned", "pending", "success", "failed", "skipped")
LEGACY_KEYS = {  # 기존 published.json 키 → 2.0 채널 이름
    "instagram": "instagram_carousel",
    "reel": "instagram_reel",
    "facebook": "facebook_reel",
    "youtube": "youtube_short",
    "x": "x", "threads": "threads", "tiktok": "tiktok", "naver_blog": "naver_blog", "blog": "naver_blog",
}
MAX_ATTEMPTS = 3
PRIMARY_CHANNELS = ("instagram_carousel", "instagram_reel")


def _now():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat(timespec="seconds")


def _read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _legacy_is_success(val):
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s:
        return False
    if s.startswith("http"):
        return True
    if "게시됨" in s or s.startswith("Make 실행"):
        # Explicit failure-only notes without a success marker are not treated as success
        if "실패" in s and "성공" not in s and "사진 캐러셀" not in s and "재시도" not in s and "1차" not in s:
            return False
        return True
    return False


def load(post_dir):
    """기존 published.json + publish_state.json 을 합친 채널별 상태."""
    post_dir = pathlib.Path(post_dir)
    state = _read(post_dir / STATE_FILE).get("channels", {})
    legacy = _read(post_dir / LEGACY_FILE)
    merged = {}
    for k, ch in LEGACY_KEYS.items():
        url = legacy.get(k)
        if _legacy_is_success(url):
            merged[ch] = {"status": "success", "url": url, "at": legacy.get("published_at"), "attempts": 1, "source": "published.json"}
    for ch, v in state.items():
        if ch in merged and v.get("status") != "success":
            continue  # 성공 기록이 있는 채널을 실패 기록으로 덮지 않는다
        merged[ch] = v
    return merged


def can_publish(post_dir, channel, max_attempts=MAX_ATTEMPTS):
    """(가능 여부, 이유)."""
    stopped = publishing.block_reason()
    if stopped:
        return False, stopped
    st = load(post_dir).get(channel)
    if not st:
        return True, "기록 없음"
    s = st.get("status")
    if s == "success":
        return False, f"이미 게시됨: {st.get('url', '')}"
    if s == "pending":
        return False, "결과 미확인 실행이 있음 — 실행 기록(Make executions 등)부터 확인"
    if s == "failed" and st.get("attempts", 0) >= max_attempts:
        return False, f"실패 {st['attempts']}회 — 사람 확인 필요 (마지막 오류: {st.get('error', '')})"
    return True, f"재시도 가능 (상태 {s}, 시도 {st.get('attempts', 0)}회)"


def record(post_dir, channel, status, url=None, error=None, run_id=None, update_legacy=True):
    if status not in STATUSES:
        raise ValueError(f"알 수 없는 상태: {status}")
    if status == "pending":
        publishing.require_enabled()
    post_dir = pathlib.Path(post_dir)
    path = post_dir / STATE_FILE
    data = _read(path) or {"version": 2, "channels": {}}
    cur = data["channels"].get(channel, {})
    attempts = cur.get("attempts", 0)
    if status == "pending" or (status in ("success", "failed") and cur.get("status") != "pending"):
        attempts += 1  # pending → success/failed 는 같은 시도의 결과
    entry = {"status": status, "attempts": attempts, "at": _now()}
    if url:
        entry["url"] = url
    if error:
        entry["error"] = str(error)[:500]
    if run_id:
        entry["run_id"] = str(run_id)
    history = cur.get("history", []) + [{k: v for k, v in entry.items() if k != "history"}]
    entry["history"] = history[-10:]
    data["channels"][channel] = entry
    _write(path, data)
    if status == "success" and url and update_legacy and not publishing.block_reason():
        _update_legacy(post_dir, channel, url)
    return entry


def _update_legacy(post_dir, channel, url):
    """성공한 경우에만 published.json 에 기존 키 형식으로 반영(Aside 호환).

    published.json 이 생기면 Aside 가 나머지 채널 게시를 시작하므로, 파일을 '새로 만드는' 것은
    인스타(캐러셀·릴스) 성공 때만 한다. 다른 채널은 파일이 이미 있을 때만 키를 더한다.
    """
    rev = {"instagram_carousel": "instagram", "instagram_reel": "reel", "facebook_reel": "facebook", "youtube_short": "youtube"}
    key = rev.get(channel, channel)
    path = post_dir / LEGACY_FILE
    if not path.exists() and channel not in PRIMARY_CHANNELS:
        return
    legacy = _read(path)
    legacy[key] = url
    legacy.setdefault("published_at", _now())
    _write(path, legacy)


def summary(post_dirs, channels):
    """대시보드용 표: 폴더 × 채널 → 상태."""
    rows = []
    for d in post_dirs:
        st = load(d)
        rows.append({"post": pathlib.Path(d).name, **{c: st.get(c, {}).get("status", "-") for c in channels}})
    return rows
