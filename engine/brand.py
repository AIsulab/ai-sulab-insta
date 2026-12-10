"""브랜드 설정 불러오기. 브랜드 하나 = config/brands/<id>.json 하나 (멀티 브랜드 확장 단위)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BRANDS_DIR = ROOT / "config" / "brands"
DEFAULT_BRAND = "ai-sulab"

REQUIRED = ("id", "name", "content_root", "repo", "cdn_base", "channels", "quality")


class BrandError(ValueError):
    pass


def list_brands(brands_dir=BRANDS_DIR):
    return sorted(p.stem for p in pathlib.Path(brands_dir).glob("*.json"))


def load_brand(brand_id=DEFAULT_BRAND, brands_dir=BRANDS_DIR):
    path = pathlib.Path(brands_dir) / f"{brand_id}.json"
    if not path.exists():
        raise BrandError(f"브랜드 설정이 없어요: {path}")
    b = json.loads(path.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if k not in b]
    if missing:
        raise BrandError(f"{path.name}: 필수 항목 누락 {missing}")
    if b["id"] != brand_id:
        raise BrandError(f"{path.name}: id({b['id']})가 파일 이름과 달라요")
    return b


def cdn_url(brand, commit, path):
    """커밋 고정 공개 주소. commit 은 반드시 실제 커밋 해시여야 한다(main 같은 브랜치명은 캐시 문제)."""
    if not commit or len(commit) < 7:
        raise BrandError("CDN 주소에는 7자 이상 커밋 해시가 필요해요")
    return brand["cdn_base"].format(repo=brand["repo"], commit=commit, path=str(path).lstrip("/"))
