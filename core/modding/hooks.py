"""Hook sistemi: modlar ana oyun metodlarina before/after ekleyebilir.

Kullanim (mod tarafinda):
    from core.modding.hooks import hook

    @hook("Player.update_from_input", tip="after", oncelik=10)
    def lazer_hook(player, state, cfg):
        if held_keys['space']:
            player.ates_et()

Kullanim (ana oyun tarafinda):
    from core.modding.hooks import calistir
    calistir("Player.update_from_input", "before", self, state, cfg)
    # ... normal mantik ...
    calistir("Player.update_from_input", "after", self, state, cfg)
"""
from typing import Callable

# {hedef: {"before": [(oncelik, fn)], "after": [(oncelik, fn)]}}
_hooks: dict[str, dict[str, list[tuple[int, Callable]]]] = {}

# Ayni hatayi bir kez loglamak icin
_hata_cache: set[tuple] = set()
# Arayuzde gostermek icin biriken hatalar
hatalar: list[dict] = []


def hook(hedef: str, tip: str = "after", oncelik: int = 0):
    """Decorator: bir metoda before/after hook kaydet.

    hedef: "Player.update_from_input" gibi "Sinif.metod" formati
    tip: "before" veya "after"
    oncelik: kucuk sayi once calisir (deterministik sira)
    """
    if tip not in ("before", "after"):
        raise ValueError(f"Gecersiz hook tipi: {tip}. 'before' veya 'after' olmali.")

    def decorator(fn: Callable) -> Callable:
        _hooks.setdefault(hedef, {"before": [], "after": []})
        _hooks[hedef][tip].append((oncelik, fn))
        _hooks[hedef][tip].sort(key=lambda x: x[0])
        return fn
    return decorator


def calistir(hedef: str, tip: str, *args, **kwargs) -> None:
    """Hook'lari sirayla calistir. Hata olursa logla, devam et."""
    for oncelik, fn in _hooks.get(hedef, {}).get(tip, []):
        try:
            fn(*args, **kwargs)
        except Exception as e:
            anahtar = (hedef, tip, getattr(fn, "__name__", "?"), type(e).__name__, str(e))
            if anahtar not in _hata_cache:
                _hata_cache.add(anahtar)
                kayit = {
                    "hedef": hedef,
                    "tip": tip,
                    "fonksiyon": getattr(fn, "__name__", "?"),
                    "hata_tipi": type(e).__name__,
                    "hata": str(e),
                }
                hatalar.append(kayit)
                print(f"[HOOK HATASI] {kayit['fonksiyon']} @ {hedef}/{tip}: {e}")


def hooklari_temizle() -> None:
    """Tum hook'lari ve hata cache'ini temizle (test/yeniden baslatma icin)."""
    _hooks.clear()
    _hata_cache.clear()
    hatalar.clear()


def kayitli_hooklar() -> dict:
    """Debug icin: kayitli hook'lari dondur (mod adi -> hedef listesi)."""
    return {
        hedef: {
            "before": [(o, f.__name__) for o, f in _hooks[hedef]["before"]],
            "after": [(o, f.__name__) for o, f in _hooks[hedef]["after"]],
        }
        for hedef in _hooks
    }
