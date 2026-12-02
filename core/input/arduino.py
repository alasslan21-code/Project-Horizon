"""Tak-calistir Arduino/MPU6050 girdi saglayicisi."""
from .provider import InputProvider, InputState
from arduino_reader import ArduinoReader, portlari_tara


class ArduinoProvider(InputProvider):
    name = "arduino"

    def __init__(self, port: str = "auto", baudrate: int = 115200):
        self.port_ayari = port or "auto"
        self.baudrate = baudrate
        self._yeniden_deneme_sayaci = 0.0
        self._state = InputState(source=self.name, connected=False)
        self._reader = ArduinoReader(port=self.port_ayari, baudrate=self.baudrate)
        self._state.connected = getattr(self._reader, "running", False)

    @property
    def aktif_port(self) -> str | None:
        return getattr(self._reader, "aktif_port", None)

    def mevcut_portlar(self) -> list[dict]:
        return portlari_tara()

    def port_degistir(self, yeni_port: str) -> bool:
        self.port_ayari = yeni_port
        basarili = self._reader.baglan(yeni_port)
        self._state.connected = basarili
        return basarili

    def update(self, dt: float) -> None:
        if self._reader is None:
            self._state.connected = False
            return

        bagli = getattr(self._reader, "running", False)
        if not bagli:
            self._state.connected = False
            # 2 saniyede bir otomatik tak-calistir taramasi yap
            self._yeniden_deneme_sayaci += dt
            if self._yeniden_deneme_sayaci >= 2.0:
                self._yeniden_deneme_sayaci = 0.0
                if self._reader.baglan(self.port_ayari):
                    bagli = True
            if not bagli:
                return

        self._state.roll = self._reader.roll
        self._state.pitch = self._reader.pitch
        self._state.x = max(-1.0, min(1.0, -self._reader.roll / 15.0))
        self._state.y = max(-1.0, min(1.0, self._reader.pitch / 15.0))
        self._state.connected = True

    def get_state(self) -> InputState:
        return self._state

    def stop(self) -> None:
        if self._reader is not None:
            try:
                self._reader.stop()
            except Exception:
                pass
            self._reader = None
