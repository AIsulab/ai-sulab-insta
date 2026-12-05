"""모델 공급자 추상화 + 사용량·비용 기록.

목적: 특정 AI 모델에 묶이지 않게 한다. 콘텐츠 기획·평가·리서치 코드는 Provider 인터페이스만 부르고,
어떤 공급자(Claude·GPT·Gemini 등)를 쓸지는 설정으로 바꾼다. 같은 작업을 여러 공급자로 돌려 비교하는
'모델별 실험'(로드맵 10번)도 이 계층 위에서 한다.

Phase 1 범위
- Provider 인터페이스, 등록소(registry), 결정적(deterministic) MockProvider — 테스트·드라이런용
- 사용량 기록(data/usage/YYYY-MM.jsonl)과 월 예산 확인(ok / warn / block)
- 실제 공급자 어댑터(Anthropic·OpenAI·Google)는 아직 없다. API 키를 Secrets 로 등록하고
  실제 호출 테스트를 통과한 뒤에 추가한다(TASKS.md P2-1). 단가는 config/pricing.json 에 확인된 값만 적는다.
"""
import dataclasses
import datetime as dt
import hashlib
import json
import pathlib
import time

from .brand import ROOT

USAGE_DIR = ROOT / "data" / "usage"
PRICING_FILE = ROOT / "config" / "pricing.json"


@dataclasses.dataclass
class GenRequest:
    prompt: str
    system: str = ""
    task: str = "generic"        # 예: topic_pick, draft, judge, research — 비용 집계 단위
    max_tokens: int = 1024
    temperature: float | None = None


@dataclasses.dataclass
class GenResult:
    text: str
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: int
    cost_usd: float | None = None   # 단가가 확인되지 않았으면 None (추정하지 않는다)


class Provider:
    name = "base"

    def __init__(self, model):
        self.model = model

    def _call(self, req):  # -> (text, input_tokens, output_tokens)
        raise NotImplementedError

    def generate(self, req, usage_dir=None):
        t0 = time.monotonic()
        text, tin, tout = self._call(req)
        res = GenResult(text, self.name, self.model, tin, tout, int((time.monotonic() - t0) * 1000))
        res.cost_usd = price(self.name, self.model, tin, tout)
        log_usage(res, req.task, usage_dir)
        return res


class MockProvider(Provider):
    """네트워크 없이 같은 입력에 같은 출력을 돌려준다. 토큰 수는 글자 수/4 근사."""
    name = "mock"

    def __init__(self, model="mock-1", responses=None):
        super().__init__(model)
        self.responses = responses or {}

    def _call(self, req):
        if req.task in self.responses:
            text = self.responses[req.task]
        else:
            h = hashlib.sha256((req.system + "\n" + req.prompt).encode()).hexdigest()[:12]
            text = f"[mock:{req.task}:{h}]"
        return text, max(1, len(req.system + req.prompt) // 4), max(1, len(text) // 4)


_REGISTRY = {"mock": MockProvider}


def register(name, cls):
    _REGISTRY[name] = cls


def available():
    return sorted(_REGISTRY)


def get(name, model=None, **kw):
    if name not in _REGISTRY:
        raise KeyError(f"등록되지 않은 공급자: {name} (등록됨: {available()})")
    cls = _REGISTRY[name]
    return cls(model, **kw) if model else cls(**kw)


def _pricing(path=PRICING_FILE):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8")) if pathlib.Path(path).exists() else {}


def price(provider, model, tin, tout, path=PRICING_FILE):
    """USD. config/pricing.json 에 확인된 단가(100만 토큰당)가 있을 때만 계산한다."""
    if provider == "mock":
        return 0.0
    p = _pricing(path).get("models", {}).get(f"{provider}/{model}")
    if not p or p.get("input_per_mtok") is None or p.get("output_per_mtok") is None:
        return None
    return round(tin / 1e6 * p["input_per_mtok"] + tout / 1e6 * p["output_per_mtok"], 6)


def log_usage(res, task, usage_dir=None):
    d = pathlib.Path(usage_dir or USAGE_DIR)
    d.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc)
    row = {"at": now.isoformat(timespec="seconds"), "task": task, "provider": res.provider, "model": res.model,
           "input_tokens": res.input_tokens, "output_tokens": res.output_tokens,
           "cost_usd": res.cost_usd, "latency_ms": res.latency_ms}
    with open(d / f"{now:%Y-%m}.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def month_usage(month=None, usage_dir=None):
    d = pathlib.Path(usage_dir or USAGE_DIR)
    month = month or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m")
    f = d / f"{month}.jsonl"
    rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()] if f.exists() else []
    by_task = {}
    for r in rows:
        t = by_task.setdefault(r["task"], {"calls": 0, "cost_usd": 0.0, "unpriced_calls": 0})
        t["calls"] += 1
        if r["cost_usd"] is None:
            t["unpriced_calls"] += 1
        else:
            t["cost_usd"] = round(t["cost_usd"] + r["cost_usd"], 6)
    total = round(sum(t["cost_usd"] for t in by_task.values()), 6)
    unpriced = sum(t["unpriced_calls"] for t in by_task.values())
    return {"month": month, "calls": len(rows), "cost_usd": total, "unpriced_calls": unpriced, "by_task": by_task}


def budget_status(budget_usd, month=None, usage_dir=None, warn_ratio=0.8):
    """ok | warn | block. 단가 없는 호출이 있으면 비용을 확신할 수 없으므로 최소 warn."""
    u = month_usage(month, usage_dir)
    if budget_usd is None:
        return "ok", u
    if u["cost_usd"] >= budget_usd:
        return "block", u
    if u["cost_usd"] >= budget_usd * warn_ratio or u["unpriced_calls"]:
        return "warn", u
    return "ok", u
