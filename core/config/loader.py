"""Basit JSON config yukleyici. Proje kokune gore cozer, cache'ler."""
import json
from pathlib import Path

_CACHE: dict[str, dict] = {}
_PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _resolve(rel_path: str) -> Path:
    p = Path(rel_path)
    if not p.is_absolute():
        p = _PROJECT_ROOT / rel_path
    return p


def load_config(rel_path: str) -> dict:
    """config/<dosya>.json yukle. Yoksa bos dict dondur."""
    p = _resolve(rel_path)
    key = str(p)
    if key in _CACHE:
        return _CACHE[key]
    if not p.exists():
        print(f"[config] {p} bulunamadi, bos dict kullanilacak.")
        _CACHE[key] = {}
        return {}
    try:
        with open(p, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"[config] {p} JSON hatasi: {e}. Bos dict kullanilacak.")
        data = {}
    _CACHE[key] = data
    return data


def reload(rel_path: str) -> dict:
    """Cache'i atlayarak yeniden yukle (mod sistemi icin)."""
    p = _resolve(rel_path)
    _CACHE.pop(str(p), None)
    return load_config(rel_path)
