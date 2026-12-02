import json
import math
import os
import sys
from ursina import *
from panda3d.core import TransparencyAttrib

from core.modding.hooks import hatalar as hook_hatalari
from core.modding.loader import (
    MODS_CFG_YOL,
    kesfet_modlar,
    mod_ice_aktar,
)

BASE_PITCH = -16
SWAY_ROLL = 14
SWAY_YAW = 20
BARREL_EVERY = 10
SHIP_X = -0.35
SHIP_Y = -0.04


def _mat_yap(ent):
    ent.alpha = 1.0
    ent.clearTransparency()
    ent.setTransparency(TransparencyAttrib.M_none, 1)
    ent.setDepthTest(True, 1)
    ent.setDepthWrite(True, 1)
    ent.setBin('opaque', 0)


def _kart_olustur(parent, w: float, h: float, kenar_renk) -> list[Entity]:
    """Koyu yari saydam arka plan + neon cerceve olusturur."""
    karartma = Entity(
        parent=parent,
        model='quad',
        color=color.black,
        alpha=0.72,
        scale=(2.2, 1.4),
        z=2,
    )
    govde = Entity(
        parent=parent,
        model='quad',
        color=color.hex('#0b091e'),
        alpha=0.96,
        scale=(w, h),
        z=1,
    )
    cerceve = Entity(
        parent=parent,
        model=Quad(mode='line', thickness=2),
        color=kenar_renk,
        scale=(w, h),
        z=0.5,
    )
    return [karartma, govde, cerceve]


class MainMenu:
    def __init__(self, start_callback, input_mgr=None, mod_loader=None):
        self.start_callback = start_callback
        self.input_mgr = input_mgr
        self.mod_loader = mod_loader
        self.game_over = False

        self.panel = Entity(parent=camera.ui)
        self.bg = Entity(
            parent=self.panel,
            model='quad',
            color=color.black,
            alpha=0.45,
            scale=(2.2, 1.4),
            z=2,
        )

        self.title = Text(
            text="PROJECT HORIZON",
            origin=(0, 0),
            y=0.37,
            scale=2.7,
            parent=self.panel,
            color=color.cyan,
            z=-0.1,
        )

        self.status_text = Text(
            text="",
            origin=(0, 0),
            y=0.28,
            scale=0.95,
            parent=self.panel,
            color=color.light_gray,
            z=-0.1,
        )

        self.ships = ['ucak']
        self.selected_ship = self.ships[0]

        # Sag sutun: Butonlar (ucakla cakismaz)
        btn_x = 0.30
        self.btn_start = Button(
            text="START MISSION",
            color=color.azure,
            scale=(0.44, 0.085),
            position=(btn_x, 0.11),
            parent=self.panel,
            z=-0.1,
        )
        self.btn_start.on_click = self._start_clicked

        self.btn_mods = Button(
            text="MOD YONETICISI",
            color=color.orange,
            scale=(0.44, 0.075),
            position=(btn_x, 0.00),
            parent=self.panel,
            z=-0.1,
        )
        self.btn_mods.on_click = self._open_mod_panel

        self.btn_arduino = Button(
            text="ARDUINO / KONTROL",
            color=color.hex('#008080'),
            scale=(0.44, 0.075),
            position=(btn_x, -0.10),
            parent=self.panel,
            z=-0.1,
        )
        self.btn_arduino.on_click = self._open_arduino_panel

        self.btn_home = Button(
            text="MAIN MENU",
            color=color.violet,
            scale=(0.44, 0.085),
            position=(0, -0.12),
            parent=self.panel,
            enabled=False,
            z=-0.1,
        )
        self.btn_home.on_click = self._home_clicked

        # Sol vitrin: 3D Gemi onizleme
        self.preview = Entity(parent=self.panel, position=(SHIP_X, SHIP_Y, -1))
        self.ship = Entity(
            parent=self.preview,
            model=self.selected_ship,
            texture=self.selected_ship,
            unlit=True,
        )
        _mat_yap(self.ship)
        try:
            lo, hi = self.ship.model.getTightBounds()
            size = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
            k = 0.36 / size
            cx = (lo.x + hi.x) / 2
            cy = (lo.y + hi.y) / 2
            cz = (lo.z + hi.z) / 2
            self.ship.scale = k
            self.ship.position = Vec3(-cx * k, -cy * k, -cz * k)
        except Exception:
            self.ship.scale = 0.12

        # Alt paneller
        self.mod_panel = Entity(parent=camera.ui, enabled=False, z=-1)
        self.arduino_panel = Entity(parent=camera.ui, enabled=False, z=-1)
        self._dinamik_ui_ogeleri: list[Entity] = []
        self._arduino_live_text: Text | None = None

        self._kur_surukle_birak()

        self.t = 0
        self.preview.update = self._idle
        self._durum_guncelle()

    def _kur_surukle_birak(self):
        try:
            from direct.showbase.DirectObject import DirectObject
            self._drop_listener = DirectObject()
            self._drop_listener.accept('drop-file', self._dosya_birakildi)
        except Exception:
            pass

    def _dosya_birakildi(self, dosya_yolu):
        if not self.panel.enabled and not self.mod_panel.enabled:
            return
        self._mod_yukle_yoldan(dosya_yolu)

    def _durum_guncelle(self):
        arduino_str = self.input_mgr.arduino_durum_metni() if self.input_mgr else "KONTROL: KLAVYE"
        mod_str = self.mod_loader.ozet() if self.mod_loader else "Kume: bos"
        hata_str = f" | HATA: {len(hook_hatalari)}" if hook_hatalari else ""
        self.status_text.text = f"{arduino_str}   |   {mod_str}{hata_str}"

    def _temizle_dinamik_ui(self):
        for e in self._dinamik_ui_ogeleri:
            destroy(e)
        self._dinamik_ui_ogeleri.clear()
        self._arduino_live_text = None

    def _close_sub_panels(self):
        self._temizle_dinamik_ui()
        self.mod_panel.enabled = False
        self.arduino_panel.enabled = False
        self.panel.enabled = True
        self._durum_guncelle()

    # ==================== MOD YONETICISI ARAYUZU ====================
    def _open_mod_panel(self):
        self.panel.enabled = False
        self.arduino_panel.enabled = False
        self.mod_panel.enabled = True
        self._render_mod_panel()

    def _render_mod_panel(self, mesaj: str = ""):
        self._temizle_dinamik_ui()
        self._dinamik_ui_ogeleri.extend(_kart_olustur(self.mod_panel, 1.48, 0.86, color.orange))

        baslik = Text(
            "MOD YONETICISI",
            origin=(0, 0), y=0.36, scale=1.55,
            color=color.orange, parent=self.mod_panel, z=-0.1,
        )
        bilgi = Text(
            "Mod klasorunu veya .zip dosyasini pencereye surukleyip birakin ya da asagidan secin.",
            origin=(0, 0), y=0.295, scale=0.88,
            color=color.light_gray, parent=self.mod_panel, z=-0.1,
        )
        self._dinamik_ui_ogeleri.extend([baslik, bilgi])

        btn_sec = Button(
            text="BILGISAYARDAN MOD SEC (.ZIP)",
            color=color.azure, scale=(0.54, 0.06),
            position=(-0.32, 0.215), parent=self.mod_panel, z=-0.1,
        )
        btn_sec.on_click = self._dosya_secici_ac

        btn_modsuz = Button(
            text="MODSUZ MODA GEC",
            color=color.dark_gray, scale=(0.44, 0.06),
            position=(0.34, 0.215), parent=self.mod_panel, z=-0.1,
        )
        btn_modsuz.on_click = lambda: self._kume_sec("bos")
        self._dinamik_ui_ogeleri.extend([btn_sec, btn_modsuz])

        gecerli, hatali = kesfet_modlar()
        aktif_modlar = set(self.mod_loader.sirali_modlar) if self.mod_loader else set()

        y = 0.12
        if not gecerli and not hatali:
            bos_txt = Text(
                "Henuz yuklu mod yok. 'mods/' klasorune mod ekleyin veya yukaridan .zip yukleyin.",
                origin=(0, 0), y=0.02, scale=0.92,
                color=color.gray, parent=self.mod_panel, z=-0.1,
            )
            self._dinamik_ui_ogeleri.append(bos_txt)
        else:
            for mod_id, m in list(gecerli.items())[:5]:
                aktif_mi = mod_id in aktif_modlar
                durum = "[AKTIF]" if aktif_mi else "[PASIF]"
                satir = Text(
                    f"{durum} {m.ad[:28]} (v{m.surum}) | {m.uyumluluk_kumesi}",
                    origin=(-0.5, 0), x=-0.66, y=y, scale=0.9,
                    color=color.lime if aktif_mi else color.white,
                    parent=self.mod_panel, z=-0.1,
                )
                btn_toggle = Button(
                    text="DEVRE DISI" if aktif_mi else "ETKINLESTIR",
                    color=color.red if aktif_mi else color.green,
                    scale=(0.26, 0.048),
                    position=(0.52, y),
                    parent=self.mod_panel, z=-0.1,
                )
                btn_toggle.on_click = (
                    lambda mid=mod_id, k=m.uyumluluk_kumesi, a=aktif_mi: self._mod_durum_degistir(mid, k, not a)
                )
                self._dinamik_ui_ogeleri.extend([satir, btn_toggle])
                y -= 0.062

            for bozuk_id, err in list(hatali.items())[:2]:
                htxt = Text(
                    f"[HATALI] {bozuk_id}: {err[:58]}",
                    origin=(-0.5, 0), x=-0.66, y=y, scale=0.85,
                    color=color.red, parent=self.mod_panel, z=-0.1,
                )
                self._dinamik_ui_ogeleri.append(htxt)
                y -= 0.055

        if hook_hatalari:
            son_hata = hook_hatalari[-1]
            h_uyari = Text(
                f"Son Hook Hatasi ({son_hata['fonksiyon']}): {son_hata['hata'][:56]}",
                origin=(0, 0), y=-0.21, scale=0.86,
                color=color.hex('#fa8072'), parent=self.mod_panel, z=-0.1,
            )
            self._dinamik_ui_ogeleri.append(h_uyari)

        if mesaj:
            msg_txt = Text(
                mesaj[:82],
                origin=(0, 0), y=-0.27, scale=0.9,
                color=color.yellow, parent=self.mod_panel, z=-0.1,
            )
            self._dinamik_ui_ogeleri.append(msg_txt)

        btn_restart = Button(
            text="DEGISIKLIKLERI UYGULA (YENIDEN BASLAT)",
            color=color.orange, scale=(0.66, 0.062),
            position=(-0.22, -0.355), parent=self.mod_panel, z=-0.1,
        )
        btn_restart.on_click = self._oyunu_yeniden_baslat

        btn_geri = Button(
            text="ANA MENU",
            color=color.violet, scale=(0.30, 0.062),
            position=(0.45, -0.355), parent=self.mod_panel, z=-0.1,
        )
        btn_geri.on_click = self._close_sub_panels
        self._dinamik_ui_ogeleri.extend([btn_restart, btn_geri])

    def _dosya_secici_ac(self):
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            secilen = filedialog.askopenfilename(
                title="Project Horizon Mod Paketi Sec (.zip)",
                filetypes=[("Mod Paketi", "*.zip"), ("Tum Dosyalar", "*.*")],
            )
            root.destroy()
            if secilen:
                self._mod_yukle_yoldan(secilen)
        except Exception as e:
            self._render_mod_panel(f"Dosya secici acilamadi ({e}). Modu 'mods/' klasorune atin.")

    def _mod_yukle_yoldan(self, yol):
        try:
            m = mod_ice_aktar(yol)
            if not self.mod_panel.enabled:
                self._open_mod_panel()
            self._render_mod_panel(f"Mod kuruldu: {m.ad} ({m.id}) -> Yeniden Baslat'a basin.")
        except Exception as e:
            if not self.mod_panel.enabled:
                self._open_mod_panel()
            self._render_mod_panel(f"Mod yukleme hatasi: {e}")

    def _kume_sec(self, kume_adi: str):
        cfg = {"aktif_kume": kume_adi, "kumeler": {"bos": {"modlar": [], "aciklama": "Modsuz"}}}
        if MODS_CFG_YOL.exists():
            cfg = json.loads(MODS_CFG_YOL.read_text(encoding="utf-8"))
        cfg["aktif_kume"] = kume_adi
        MODS_CFG_YOL.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
        self._render_mod_panel(f"Aktif kume '{kume_adi}' secildi. Yeniden Baslat'a basin.")

    def _mod_durum_degistir(self, mod_id: str, kume_adi: str, etkinlestir: bool):
        cfg = {"aktif_kume": "bos", "kumeler": {"bos": {"modlar": [], "aciklama": "Modsuz"}}}
        if MODS_CFG_YOL.exists():
            cfg = json.loads(MODS_CFG_YOL.read_text(encoding="utf-8"))
        kumeler = cfg.setdefault("kumeler", {})
        kume_obj = kumeler.setdefault(kume_adi, {"modlar": [], "aciklama": f"{kume_adi} kumesi"})
        mod_list = kume_obj.setdefault("modlar", [])
        if etkinlestir:
            if mod_id not in mod_list:
                mod_list.append(mod_id)
            cfg["aktif_kume"] = kume_adi
        else:
            if mod_id in mod_list:
                mod_list.remove(mod_id)
            if not mod_list:
                cfg["aktif_kume"] = "bos"
        MODS_CFG_YOL.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
        self._render_mod_panel(f"'{mod_id}' guncellendi. Degisiklik icin Yeniden Baslat'a basin.")

    def _oyunu_yeniden_baslat(self):
        if self.input_mgr:
            self.input_mgr.stop()
        os.execv(sys.executable, [sys.executable] + sys.argv)

    # ==================== ARDUINO PORT & SENSOR ARAYUZU ====================
    def _open_arduino_panel(self):
        self.panel.enabled = False
        self.mod_panel.enabled = False
        self.arduino_panel.enabled = True
        self._render_arduino_panel()

    def _render_arduino_panel(self, mesaj: str = ""):
        self._temizle_dinamik_ui()
        self._dinamik_ui_ogeleri.extend(_kart_olustur(self.arduino_panel, 1.48, 0.86, color.cyan))

        baslik = Text(
            "ARDUINO / MPU6050 BAGLANTI AYARLARI",
            origin=(0, 0), y=0.36, scale=1.55,
            color=color.cyan, parent=self.arduino_panel, z=-0.1,
        )
        aciklama = Text(
            "Arduino takildiginda otomatik algilanir. Baglanmazsa listeden port secin veya KLAVYE ile oynayin.",
            origin=(0, 0), y=0.295, scale=0.86,
            color=color.light_gray, parent=self.arduino_panel, z=-0.1,
        )
        self._dinamik_ui_ogeleri.extend([baslik, aciklama])

        btn_auto = Button(
            text="OTOMATIK TARA (AUTO)",
            color=color.azure, scale=(0.48, 0.06),
            position=(-0.28, 0.21), parent=self.arduino_panel, z=-0.1,
        )
        btn_auto.on_click = lambda: self._port_baglan("auto")

        btn_yenile = Button(
            text="PORTLARI YENILE",
            color=color.hex('#008080'), scale=(0.42, 0.06),
            position=(0.28, 0.21), parent=self.arduino_panel, z=-0.1,
        )
        btn_yenile.on_click = lambda: self._render_arduino_panel("Port listesi yenilendi.")
        self._dinamik_ui_ogeleri.extend([btn_auto, btn_yenile])

        portlar = self.input_mgr.portlari_listele() if self.input_mgr else []
        y = 0.11
        if not portlar:
            yok_txt = Text(
                "Sistemde aktif seri port bulunamadi. USB kablosunu takin veya klavye ile oynayin.",
                origin=(0, 0), y=0.03, scale=0.92,
                color=color.yellow, parent=self.arduino_panel, z=-0.1,
            )
            self._dinamik_ui_ogeleri.append(yok_txt)
        else:
            for p in portlar[:4]:
                p_adi = p["port"]
                p_aciklama = p["aciklama"][:40]
                satir = Text(
                    f"{p_adi}  -  {p_aciklama}",
                    origin=(-0.5, 0), x=-0.64, y=y, scale=0.92,
                    color=color.white, parent=self.arduino_panel, z=-0.1,
                )
                btn_baglan = Button(
                    text="BAGLAN",
                    color=color.green, scale=(0.24, 0.048),
                    position=(0.52, y), parent=self.arduino_panel, z=-0.1,
                )
                btn_baglan.on_click = (lambda port_sec=p_adi: self._port_baglan(port_sec))
                self._dinamik_ui_ogeleri.extend([satir, btn_baglan])
                y -= 0.064

        self._arduino_live_text = Text(
            "Sensor Verisi: Bekleniyor...",
            origin=(0, 0), y=-0.19, scale=0.96,
            color=color.lime, parent=self.arduino_panel, z=-0.1,
        )
        self._dinamik_ui_ogeleri.append(self._arduino_live_text)

        if mesaj:
            m_txt = Text(
                mesaj[:82],
                origin=(0, 0), y=-0.26, scale=0.9,
                color=color.yellow, parent=self.arduino_panel, z=-0.1,
            )
            self._dinamik_ui_ogeleri.append(m_txt)

        btn_geri = Button(
            text="ANA MENUYE DON",
            color=color.violet, scale=(0.38, 0.062),
            position=(0, -0.355), parent=self.arduino_panel, z=-0.1,
        )
        btn_geri.on_click = self._close_sub_panels
        self._dinamik_ui_ogeleri.append(btn_geri)

    def _port_baglan(self, port: str):
        if not self.input_mgr:
            return
        ok = self.input_mgr.arduino_port_sec(port)
        if ok:
            self._render_arduino_panel(f"Basarili! Arduino baglandi: {self.input_mgr.arduino_provider.aktif_port}")
        else:
            self._render_arduino_panel(f"Baglanamadi ({port}). Port mesgul olabilir veya Arduino takili degil.")

    # ==================== IDLE & OYUN DURUM GECISLERI ====================
    def _idle(self):
        self.t += time.dt
        t = self.t
        roll = SWAY_ROLL * math.sin(t * 0.7)
        if BARREL_EVERY:
            ph = (t % BARREL_EVERY) / BARREL_EVERY
            if ph > 0.8:
                p = (ph - 0.8) / 0.2
                roll += 360 * (p * p * (3 - 2 * p))
        self.preview.rotation_x = BASE_PITCH + 4 * math.sin(t * 0.9)
        self.preview.rotation_y = SWAY_YAW * math.sin(t * 0.5)
        self.preview.rotation_z = roll
        self.preview.y = SHIP_Y + 0.015 * math.sin(t * 1.3)
        self.preview.x = SHIP_X + 0.015 * math.sin(t * 0.4)

        if self.input_mgr:
            st = self.input_mgr.update(time.dt)
            if self.panel.enabled and int(self.t * 2) != int((self.t - time.dt) * 2):
                self._durum_guncelle()
            if self.arduino_panel.enabled and self._arduino_live_text is not None:
                if self.input_mgr.arduino_provider.is_connected():
                    self._arduino_live_text.text = (
                        f"BAGLI ({self.input_mgr.arduino_provider.aktif_port}) | "
                        f"Roll: {st.roll:+.1f}  Pitch: {st.pitch:+.1f}"
                    )
                    self._arduino_live_text.color = color.lime
                else:
                    self._arduino_live_text.text = "Arduino bagli degil — Klavye (WASD / Yon Tuslari + Shift) aktif"
                    self._arduino_live_text.color = color.orange

    def _start_clicked(self):
        self.panel.enabled = False
        self.mod_panel.enabled = False
        self.arduino_panel.enabled = False
        self.game_over = False
        self.start_callback(self.selected_ship)

    def _home_clicked(self):
        self.game_over = False
        self.title.text = "PROJECT HORIZON"
        self.title.color = color.cyan
        self.btn_start.enabled = True
        self.btn_mods.enabled = True
        self.btn_arduino.enabled = True
        self.btn_home.enabled = False
        self.preview.enabled = True
        self._durum_guncelle()

    def show(self, score=0):
        self.panel.enabled = True
        self.game_over = True
        self.title.text = f"GAME OVER\nSCORE: {int(score)}"
        self.title.color = color.red
        self.btn_start.enabled = False
        self.btn_mods.enabled = False
        self.btn_arduino.enabled = False
        self.btn_home.enabled = True
        self.preview.enabled = False
