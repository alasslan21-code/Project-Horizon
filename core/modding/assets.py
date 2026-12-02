"""Mod varlik (model/texture/ses) arama yolu yoneticisi."""
from pathlib import Path
from panda3d.core import getModelPath, Filename


def mod_varliklarini_bagla(mods_dizin: Path, mod_id_listesi: list[str]) -> list[Path]:
    """Aktif modlarin assets/ dizinlerini Panda3D arama yoluna ekler.

    Mod icindeki varliklar hem 'mod_id/dosya' onekiyle hem de alt klasorlerle bulunabilir.
    """
    eklenenler: list[Path] = []
    model_path = getModelPath()

    for mod_id in mod_id_listesi:
        mod_kok = mods_dizin / mod_id
        assets_dir = mod_kok / "assets"
        if not assets_dir.exists():
            continue

        # mod_id/varlik oneki icin mod kokunu ekle
        model_path.prependDirectory(Filename.fromOsSpecific(str(mod_kok)))
        # dogrudan alt dizinler (models, textures, audio)
        for alt in (assets_dir, assets_dir / "models", assets_dir / "textures"):
            if alt.exists():
                model_path.prependDirectory(Filename.fromOsSpecific(str(alt)))
                eklenenler.append(alt)

    return eklenenler
