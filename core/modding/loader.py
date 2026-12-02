"""Tam katmanli ModLoader: kume dogrulama, topolojik siralama, varlik baglama,
override imza kontrolu ve arayuz icin mod kesif/ice aktarma araclari.
"""
import importlib
import importlib.util
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from .assets import mod_varliklarini_bagla
from .compatibility import (
    CompatibilityError,
    dogrula_kume,
    imza_kontrol,
    override_haritasi_kur,
)
from .dependencies import DependencyError, topolojik_sirala
from .hooks import hooklari_temizle
from .manifest import Manifest, ManifestError

PROJE_KOK = Path(__file__).resolve().parents[2]
ANA_OYN = PROJE_KOK / "oyun"
MODS_DIZIN = PROJE_KOK / "mods"
MODS_CFG_YOL = PROJE_KOK / "config" / "mods.json"

SINIF_HARITASI = {
    "player": "Player",
    "meteor": "MeteorManager",
    "menu": "MainMenu",
}


def kesfet_modlar() -> tuple[dict[str, Manifest], dict[str, str]]:
    """mods/ klasorundeki tum modlari tarar."""
    MODS_DIZIN.mkdir(parents=True, exist_ok=True)
    gecerli: dict[str, Manifest] = {}
    hatali: dict[str, str] = {}

    for klasor in sorted(MODS_DIZIN.iterdir()):
        if not klasor.is_dir() or klasor.name.startswith("_") or klasor.name.startswith("."):
            continue
        try:
            m = Manifest.from_file(klasor / "manifest.json")
            gecerli[m.id] = m
        except ManifestError as e:
            hatali[klasor.name] = str(e)

    return gecerli, hatali


def mod_ice_aktar(kaynak_yol: str | Path) -> Manifest:
    """Klasor veya .zip paketinden modu mods/ altina kurar ve mods.json'a ekler."""
    kaynak = Path(kaynak_yol).expanduser().resolve()
    if not kaynak.exists():
        raise FileNotFoundError(f"Kaynak bulunamadi: {kaynak}")

    gecici_dizin = None
    try:
        if kaynak.is_file() and kaynak.suffix.lower() == ".zip":
            gecici_dizin = Path(tempfile.mkdtemp(prefix="ph_mod_"))
            with zipfile.ZipFile(kaynak, "r") as zf:
                zf.extractall(gecici_dizin)
            ogeler = [p for p in gecici_dizin.iterdir() if not p.name.startswith("__MACOSX")]
            if len(ogeler) == 1 and ogeler[0].is_dir() and not (gecici_dizin / "manifest.json").exists():
                mod_kaynak = ogeler[0]
            else:
                mod_kaynak = gecici_dizin
        elif kaynak.is_dir():
            mod_kaynak = kaynak
        else:
            raise ManifestError("Sadece klasor veya .zip dosyasi yuklenebilir.")

        manifest_yol = mod_kaynak / "manifest.json"
        if not manifest_yol.exists():
            raise ManifestError("Secilen paket icinde manifest.json bulunamadi.")

        with open(manifest_yol, "r", encoding="utf-8") as f:
            veri = json.load(f)
        manifest = Manifest.from_json(veri)

        hedef = MODS_DIZIN / manifest.id
        if hedef.exists():
            shutil.rmtree(hedef)
        shutil.copytree(mod_kaynak, hedef)

        cfg = {"aktif_kume": "bos", "kumeler": {"bos": {"modlar": [], "aciklama": "Modsuz"}}}
        if MODS_CFG_YOL.exists():
            with open(MODS_CFG_YOL, "r", encoding="utf-8") as f:
                cfg = json.load(f)

        kume = manifest.uyumluluk_kumesi
        kumeler = cfg.setdefault("kumeler", {})
        kume_obj = kumeler.setdefault(kume, {"modlar": [], "aciklama": f"{kume} mod kumesi"})
        if manifest.id not in kume_obj["modlar"]:
            kume_obj["modlar"].append(manifest.id)
        cfg["aktif_kume"] = kume

        with open(MODS_CFG_YOL, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)

        return manifest
    finally:
        if gecici_dizin and gecici_dizin.exists():
            shutil.rmtree(gecici_dizin, ignore_errors=True)


class ModLoader:
    def __init__(self, config: dict | None = None):
        self.config = config or {}
        self.aktif_kume: str = self.config.get("aktif_kume", "bos")
        kumeler = self.config.get("kumeler", {})
        self.mod_id_listesi: list[str] = list(kumeler.get(self.aktif_kume, {}).get("modlar", []))
        self.manifest_map: dict[str, Manifest] = {}
        self.sirali_modlar: list[str] = []
        self.override_map: dict[str, str] = {}
        self.yuklenen_modul: dict[str, object] = {}
        self.plan_hatalari: list[str] = []

    def planla(self) -> None:
        """Kumedeki modlari dogrular, siralar, varliklari ve hook'lari yukler."""
        hooklari_temizle()
        self.manifest_map.clear()
        self.sirali_modlar.clear()
        self.override_map.clear()
        self.plan_hatalari.clear()

        if not self.mod_id_listesi:
            return

        for mod_id in self.mod_id_listesi:
            yol = MODS_DIZIN / mod_id
            if not yol.exists():
                raise ManifestError(f"Mod klasoru bulunamadi: {yol}")
            pycache = yol / "oyun" / "__pycache__"
            if pycache.exists():
                shutil.rmtree(pycache)
            self.manifest_map[mod_id] = Manifest.from_file(yol / "manifest.json")

        importlib.invalidate_caches()
        dogrula_kume(self.aktif_kume, list(self.manifest_map.values()))
        self.sirali_modlar = topolojik_sirala(self.manifest_map)
        sirali_manifestler = [self.manifest_map[mid] for mid in self.sirali_modlar]
        self.override_map = override_haritasi_kur(sirali_manifestler)
        mod_varliklarini_bagla(MODS_DIZIN, self.sirali_modlar)

        for mod_id in self.sirali_modlar:
            hooks_dosyasi = MODS_DIZIN / mod_id / "hooks.py"
            if hooks_dosyasi.exists():
                self._modul_yukle(hooks_dosyasi, f"mods.{mod_id}.hooks")
                print(f"[MOD HOOK] {mod_id}/hooks.py yuklendi")

    def _modul_yukle(self, yol: Path, modul_adi: str):
        spec = importlib.util.spec_from_file_location(modul_adi, yol)
        if spec is None or spec.loader is None:
            raise ImportError(f"Modul yuklenemedi: {yol}")
        modul = importlib.util.module_from_spec(spec)
        sys.modules[modul_adi] = modul
        spec.loader.exec_module(modul)
        return modul

    def yukle(self, sinif_adi: str):
        """Override varsa moddan (imza kontrollu), yoksa ana oyundan yukler."""
        if sinif_adi in self.yuklenen_modul:
            return self.yuklenen_modul[sinif_adi]

        ana_yol = ANA_OYN / f"{sinif_adi}.py"
        ana_modul = self._modul_yukle(ana_yol, f"_ana_oyun.{sinif_adi}")

        if sinif_adi in self.override_map:
            mod_id = self.override_map[sinif_adi]
            mod_yol = MODS_DIZIN / mod_id / "oyun" / f"{sinif_adi}.py"
            if mod_yol.exists():
                try:
                    mod_modul = self._modul_yukle(mod_yol, f"oyun.{sinif_adi}")
                    cls_name = SINIF_HARITASI.get(sinif_adi)
                    if cls_name and hasattr(ana_modul, cls_name) and hasattr(mod_modul, cls_name):
                        imza_kontrol(
                            getattr(ana_modul, cls_name),
                            getattr(mod_modul, cls_name),
                            self.manifest_map[mod_id].uyumluluk,
                        )
                    self.yuklenen_modul[sinif_adi] = mod_modul
                    print(f"[MOD OVERRIDE] {sinif_adi} <- {mod_id}")
                    return mod_modul
                except Exception as e:
                    print(f"[MOD HATASI] {mod_id}/{sinif_adi}.py reddedildi: {e}")
                    print(f"  -> Ana oyunun {sinif_adi}.py dosyasina donuluyor.")

        sys.modules[f"oyun.{sinif_adi}"] = ana_modul
        self.yuklenen_modul[sinif_adi] = ana_modul
        return ana_modul

    def ozet(self) -> str:
        if not self.sirali_modlar:
            return f"Kume: {self.aktif_kume} (Modsuz)"
        return f"Kume: {self.aktif_kume} | Aktif modlar: {', '.join(self.sirali_modlar)}"
