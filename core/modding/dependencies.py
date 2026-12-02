"""Mod bagimliliklari icin topolojik siralama ve dongu tespiti."""
from .manifest import Manifest


class DependencyError(ValueError):
    """Eksik veya dongusel mod bagimliligi."""


def topolojik_sirala(manifest_map: dict[str, Manifest]) -> list[str]:
    """Bagimlilik sirasina gore mod ID listesi dondurur (once bagimliliklar yuklenir)."""
    ziyaret: dict[str, str] = {}  # "ziyaret_ediliyor" | "tamam"
    sira: list[str] = []

    def dfs(mod_id: str, yol: list[str]) -> None:
        if mod_id not in manifest_map:
            kaynak = yol[-1] if yol else "kume"
            raise DependencyError(f"'{kaynak}' tarafindan istenen bagimlilik bulunamadi: '{mod_id}'")
        durum = ziyaret.get(mod_id)
        if durum == "ziyaret_ediliyor":
            raise DependencyError(f"Bagimlilik dongusu tespit edildi: {' -> '.join(yol + [mod_id])}")
        if durum == "tamam":
            return

        ziyaret[mod_id] = "ziyaret_ediliyor"
        for bagimli in manifest_map[mod_id].bagimliliklar:
            dfs(bagimli, yol + [mod_id])
        ziyaret[mod_id] = "tamam"
        sira.append(mod_id)

    for mod_id in manifest_map:
        dfs(mod_id, [])

    return sira
