"""Uyumluluk kumesi, radikal izolasyon, override oncelik ve __init__ imza kontrolu."""
import inspect
from .manifest import Manifest


class CompatibilityError(ValueError):
    """Modlar arasi uyumluluk veya oncelik cakismasi."""


def dogrula_kume(kume_adi: str, manifestler: list[Manifest]) -> None:
    """Kumedeki modlarin birlikte calisabilirligini dogrula."""
    if not manifestler:
        return

    radikaller = [m for m in manifestler if m.uyumluluk == "radikal"]
    if radikaller and len(manifestler) > 1:
        adlar = ", ".join(m.id for m in manifestler)
        raise CompatibilityError(
            f"Radikal mod tek basina calismalidir! Kume '{kume_adi}' icinde birden fazla mod var: {adlar}"
        )

    for m in manifestler:
        if m.uyumluluk_kumesi != kume_adi:
            raise CompatibilityError(
                f"Mod '{m.id}' ('{m.uyumluluk_kumesi}') aktif kume '{kume_adi}' ile uyumsuz."
            )


def override_haritasi_kur(manifestler: list[Manifest]) -> dict[str, str]:
    """Sinif bazli override haritasi olustur. Ayni sinif icin ayni oncelik varsa hata ver.

    Donus: {"player": "kazanan_mod_id", ...}
    """
    adaylar: dict[str, list[tuple[int, str]]] = {}
    for m in manifestler:
        for sinif in m.override:
            adaylar.setdefault(sinif, []).append((m.oncelik, m.id))

    kazananlar: dict[str, str] = {}
    for sinif, liste in adaylar.items():
        oncelikler = [p for p, _ in liste]
        if len(oncelikler) != len(set(oncelikler)):
            raise CompatibilityError(
                f"'{sinif}' override icin ayni oncelik cakismasi: {liste}"
            )
        # En yuksek oncelik sayisi kazanir
        _, kazanan_id = max(liste, key=lambda x: x[0])
        kazananlar[sinif] = kazanan_id

    return kazananlar


def imza_kontrol(ana_sinif, mod_sinif, uyumluluk: str) -> None:
    """Uyumlu modlarda __init__ imzasinin ana sinifla ayni oldugunu denetle."""
    ana_imza = inspect.signature(ana_sinif.__init__)
    mod_imza = inspect.signature(mod_sinif.__init__)
    if ana_imza != mod_imza:
        mesaj = (
            f"{mod_sinif.__name__}.__init__ imzasi ana siniftan farkli! "
            f"Beklenen: {ana_imza}, Mod: {mod_imza}"
        )
        if uyumluluk != "radikal":
            raise CompatibilityError(mesaj)
        print(f"[UYARI] {mesaj}")
