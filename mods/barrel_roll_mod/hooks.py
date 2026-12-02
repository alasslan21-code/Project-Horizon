"""
Project Horizon - Ornek Katilimci Modu: Barrel Roll (M Tusu)
-----------------------------------------------------------
ModLoader tarafindan otomatik yuklenen hooks.py dosyasi.
Player.update_from_input metodunun 'after' kancasina baglanarak
'M' tusuna basildiginda ucaga 360 derece barrel roll attirir.
"""

import math
from ursina import held_keys, time
from core.modding.hooks import hook

_aktif = False
_gecen_sure = 0.0
_manevra_suresi = 0.65
_onceki_m = False
_yon = 1


@hook("Player.update_from_input", tip="after", oncelik=10)
def barrel_roll_hook(player, state, cfg):
    global _aktif, _gecen_sure, _onceki_m, _yon

    # Tek basim algilama (tusa basili tutulsa bile tek tur atar)
    m_basili = bool(held_keys.get("m", 0))
    if m_basili and not _onceki_m and not _aktif:
        _aktif = True
        _gecen_sure = 0.0
        _yon *= -1
        print("[BARREL ROLL] Manevra basladi!")
    _onceki_m = m_basili

    if not _aktif:
        return

    _gecen_sure += time.dt
    ilerleme = min(_gecen_sure / _manevra_suresi, 1.0)

    # Smoothstep interpolasyonu (kalkis ve iniste dogal ivme)
    oran = ilerleme * ilerleme * (3.0 - 2.0 * ilerleme)

    # Player.update_from_input kendi lerp hesabini bitirdikten SONRA 360 derece ekle
    player.rotation_z += 360.0 * oran * _yon
    player.x += math.sin(ilerleme * math.pi * 2.0) * 0.04 * _yon

    if ilerleme >= 1.0:
        _aktif = False
        _gecen_sure = 0.0
