"""Manifest semasi + dogrulama.

Her mod bir manifest.json tasir. Bu modul, manifest'i okur ve dogrular.
Gecersiz manifest -> ManifestError (mod yuklenmez).
"""
import json
from dataclasses import dataclass, field
from pathlib import Path

GECERLI_UYUMLULUK = {"uyumlu", "kismi", "radikal"}
GECERLI_HOOK_TIP = {"before", "after"}


class ManifestError(ValueError):
    """Gecersiz manifest."""


@dataclass
class Manifest:
    id: str
    ad: str
    surum: str
    uyumluluk: str
    uyumluluk_kumesi: str
    oncelik: int
    yazar: str = ""
    aciklama: str = ""
    override: list[str] = field(default_factory=list)
    hooks: list[dict] = field(default_factory=list)
    bagimliliklar: list[str] = field(default_factory=list)
    oyun_surumu: str = ""

    @classmethod
    def from_json(cls, veri: dict) -> "Manifest":
        """JSON dict'ten Manifest olustur + dogrula."""
        # Zorunlu alanlar
        for alan in ("id", "ad", "surum", "uyumluluk", "uyumluluk_kumesi", "oncelik"):
            if alan not in veri:
                raise ManifestError(f"Zorunlu alan eksik: '{alan}'")
            if not isinstance(veri[alan], (str, int)) or veri[alan] == "":
                raise ManifestError(f"'{alan}' bos veya gecersiz tip: {type(veri[alan]).__name__}")

        if veri["uyumluluk"] not in GECERLI_UYUMLULUK:
            raise ManifestError(
                f"Gecersiz 'uyumluluk': '{veri['uyumluluk']}'. "
                f"Gecerli: {GECERLI_UYUMLULUK}"
            )

        # Opsiyonel alanlar — tip kontrolu
        if "override" in veri and not isinstance(veri["override"], list):
            raise ManifestError("'override' bir liste olmali")
        if "bagimliliklar" in veri and not isinstance(veri["bagimliliklar"], list):
            raise ManifestError("'bagimliliklar' bir liste olmali")
        if "hooks" in veri:
            if not isinstance(veri["hooks"], list):
                raise ManifestError("'hooks' bir liste olmali")
            for i, h in enumerate(veri["hooks"]):
                if not isinstance(h, dict):
                    raise ManifestError(f"hooks[{i}] bir dict olmali")
                if "hedef" not in h:
                    raise ManifestError(f"hooks[{i}].hedef zorunlu")
                if h.get("tip", "after") not in GECERLI_HOOK_TIP:
                    raise ManifestError(
                        f"hooks[{i}].tip gecersiz: {h.get('tip')}. "
                        f"Gecerli: {GECERLI_HOOK_TIP}"
                    )

        return cls(
            id=veri["id"],
            ad=veri["ad"],
            surum=veri["surum"],
            uyumluluk=veri["uyumluluk"],
            uyumluluk_kumesi=veri["uyumluluk_kumesi"],
            oncelik=int(veri["oncelik"]),
            yazar=veri.get("yazar", ""),
            aciklama=veri.get("aciklama", ""),
            override=list(veri.get("override", [])),
            hooks=list(veri.get("hooks", [])),
            bagimliliklar=list(veri.get("bagimliliklar", [])),
            oyun_surumu=veri.get("oyun_surumu", ""),
        )

    @classmethod
    def from_file(cls, yol: Path) -> "Manifest":
        """manifest.json dosyasindan oku + dogrula."""
        if not yol.exists():
            raise ManifestError(f"manifest.json bulunamadi: {yol}")
        try:
            with open(yol, "r", encoding="utf-8") as f:
                veri = json.load(f)
        except json.JSONDecodeError as e:
            raise ManifestError(f"manifest.json gecersiz JSON: {e}")
        m = cls.from_json(veri)
        # id, klasor adiyla eslesmeli
        if yol.parent.name != m.id:
            raise ManifestError(
                f"manifest.id ('{m.id}') klasor adiyla ('{yol.parent.name}') eslesmiyor"
            )
        return m

    def ozet(self) -> str:
        return (
            f"[{self.id}] {self.ad} v{self.surum} "
            f"({self.uyumluluk} @ {self.uyumluluk_kumesi}, oncelik={self.oncelik})"
        )
