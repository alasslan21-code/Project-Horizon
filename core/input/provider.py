"""Girdi sağlayıcı arayüzü. Tüm provider'lar bu ABC'yi uygular."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class InputState:
    """Her frame'de güncellenen normalize edilmiş girdi durumu.

    x, y: -1.0 .. 1.0 arası ekran-uzayı hareketi (sağ/ileri pozitif)
    roll, pitch: derece cinsinden ham sensör değeri (klavye için 0)
    source: hangi provider üretti ("keyboard", "arduino", "null")
    connected: provider gerçekten veri üretiyor mu?
    boost: Shift basili mi? (hizli/keskin mod)
    """
    x: float = 0.0
    y: float = 0.0
    roll: float = 0.0
    pitch: float = 0.0
    source: str = "null"
    connected: bool = False
    boost: bool = False


class InputProvider(ABC):
    """Tüm girdi kaynaklarının uyguladığı arayüz."""

    name: str = "base"

    @abstractmethod
    def update(self, dt: float) -> None:
        """Her frame'de çağrılır; iç state'i günceller."""

    @abstractmethod
    def get_state(self) -> InputState:
        """Son güncellenmiş InputState'i döndürür."""

    def start(self) -> None:
        """Provider'ı başlat (opsiyonel)."""

    def stop(self) -> None:
        """Provider'ı durdur, kaynakları serbest bırak (opsiyonel)."""

    def is_connected(self) -> bool:
        return self.get_state().connected
