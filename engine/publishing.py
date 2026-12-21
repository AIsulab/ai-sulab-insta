"""전체 브랜드에 적용되는 자동 발행 중지. 설정이 없거나 잘못되어도 차단한다."""
import json

from .brand import ROOT

CONFIG_PATH = ROOT / "config" / "publishing.json"


class PublishingStopped(RuntimeError):
    pass


def block_reason():
    """매번 파일을 다시 읽는다. 환경변수나 채널 설정으로 중지를 우회할 수 없다."""
    try:
        policy = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "자동 발행 중지: 전역 발행 설정을 확인할 수 없어요"
    if not isinstance(policy, dict) or policy.get("enabled") is not True:
        reason = policy.get("reason") if isinstance(policy, dict) else None
        return "자동 발행 중지: " + (reason if isinstance(reason, str) and reason else "대표의 재개 승인이 필요해요")
    return None


def require_enabled():
    reason = block_reason()
    if reason:
        raise PublishingStopped(reason)
