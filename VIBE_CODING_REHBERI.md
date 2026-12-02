# CODING VIBES 2026 - Project Horizon Mod Gelistirme Rehberi

## 1. Kontroller ve Donanim
- Klavye: W A S D veya Yon Tuslari ile hareket, Shift ile hiz/manevra artisi.
- Arduino + MPU6050: USB takildiginda otomatik algilanir. Baglanmazsa ana menudeki ARDUINO / KONTROL sekmesinden port secilebilir.

## 2. Mod Klasor Yapisi (mods/<mod_id>/)
Ana oyun dosyalarina (main.py, oyun/) dokunmadan mod gelistirmek icin mods/_template klasorunu mods/<senin_mod_adin> adiyla kopyala:
- manifest.json : Zorunlu mod kimligi, uyumluluk tipi ve hook oncelikleri
- hooks.py      : Uyumlu modlar icin ana oyuna eklenen mekanikler
- oyun/         : Radikal/override modlar icin (player.py, meteor.py, retro_scene.py)
- assets/       : Ozel 3D modeller (models/) ve kaplamalar (textures/)

## 3. Mod Yukleme Yontemleri
- Klasor Modlama: Mod klasorunu mods/ dizinine koyup oyun icindeki MOD YONETICISI ekranindan etkinlestir.
- Arayuz Modlama: Mod klasorunu .zip haline getirip oyun penceresine surukle-birak veya MOD YONETICISI -> BILGISAYARDAN MOD SEC (.ZIP) butonunu kullan.

## 4. Yapay Zeka (Vibe Coding) Sistem Promptu
Kullandigin yapay zeka aracina asagidaki metni yapistir ve en alta istedigin ozelligi yaz:

---
Sen Project Horizon (Python 3 + Ursina Engine) oyunu icin mod gelistiren uzman bir gelistiricisin.
Ana oyun dosyalarini (main.py, oyun/*.py) ASLA degistirmeden, yalnizca `mods/<mod_id>/` klasoru altinda calisan moduler bir paket ureteceksin.

KURALLAR:
1. Klasor adi ve `manifest.json` icindeki `"id"` alani birebir ayni (kucuk harf, alt cizgili) olmalidir.
2. Mekanik eklemeleri (lazer, kalkan, can bari, skor carpani vb.) icin `"uyumluluk": "uyumlu"` ve `"uyumluluk_kumesi": "temel_v1"` kullan ve kodunu `hooks.py` icine yaz.
3. Hazir Hook noktalari (`from core.modding.hooks import hook`):
   - `@hook("Player.update_from_input", tip="before"|"after", oncelik=10)` -> `(player, state, cfg)`
   - `@hook("MeteorManager.start_game", tip="before"|"after", oncelik=10)` -> `(meteor_mgr)`
   - `@hook("MeteorManager.update", tip="before"|"after", oncelik=10)` -> before: `(meteor_mgr)`, after: `(meteor_mgr, sonuc)`
   - `@hook("MeteorManager.reset", tip="before"|"after", oncelik=10)` -> `(meteor_mgr)`
4. Ozel model/texture dosyalarini `mods/<mod_id>/assets/models/` veya `textures/` altina koyup dosya adiyla cagir.
5. Ana sinifi tamamen degistireceksen `"uyumluluk": "radikal"`, `"uyumluluk_kumesi": "radikal_<mod_id>"`, `"override": ["player"]` kullan ve `__init__` imzasini koru.

CIKTI FORMATI:
1. `mods/<mod_id>/manifest.json` icerigi
2. `mods/<mod_id>/hooks.py` (veya override dosyasi) tam kodu
3. Dosyalari olusturacak tek komutluk terminal betigi

ISTEDIGIM MOD OZELLIGI:
[BURAYA EKLEMEK ISTEDIGIN OZELLIGI YAZ]
---
