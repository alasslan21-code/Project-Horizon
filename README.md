# Project Horizon

Python ve **Ursina Engine** ile geliştirilmiş, **Arduino Uno + MPU6050** jiroskop eldiveni ve katmanlı modlama (`@hook` / `override`) desteği sunan 3D retro-futuristik uzay kaçış oyunu.

## Kurulum ve Çalıştırma

    git clone https://github.com/alasslan21-code/Project-Horizon.git
    cd Project-Horizon
    pip install ursina pyserial
    python3 main.py

## Kontroller

* **Klavye:** `WASD` veya Yön Tuşları (Hareket), `Shift` (Boost), `M` (Barrel Roll modu)
* **Arduino Glove:** Bilek Roll ve Pitch açıları (`/dev/ttyUSB0`)

## Mod Geliştirme

Kendi modunuzu yazmak veya örnek `mods/barrel_roll_mod` paketini incelemek için **MODDING_README.md** dosyasına bakın.
