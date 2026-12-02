"""Ornek mod hook dosyasi.

Katilimcilar ana oyun dosyalarini degistirmeden bu dosya uzerinden
oyuna yeni mekanikler (silah, kalkan, hiz artisi, skor carpani vb.) ekleyebilir.
"""
from ursina import held_keys
from core.modding.hooks import hook


@hook("Player.update_from_input", tip="after", oncelik=10)
def ornek_player_hook(player, state, cfg):
    # Ornek: Space tusuna basildiginda konsola bilgi yaz veya oyuncuya ozellik ekle
    if held_keys.get("space", 0):
        pass
