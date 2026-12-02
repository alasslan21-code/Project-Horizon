"""Girdi yoneticisi: arduino (auto/manuel) -> keyboard -> null."""
from .provider import InputProvider, InputState
from .keyboard import KeyboardProvider
from .arduino import ArduinoProvider
from .null import NullProvider


class InputManager:
    def __init__(self, preferred: str = "arduino", port: str = "auto"):
        self.arduino_provider = ArduinoProvider(port=port)
        self.providers: dict[str, InputProvider] = {
            "arduino": self.arduino_provider,
            "keyboard": KeyboardProvider(),
            "null": NullProvider(),
        }
        self.order = [preferred, "keyboard", "null"]
        self.active_name = "null"
        self._state = InputState(source="null", connected=False)

    def start(self) -> None:
        for p in self.providers.values():
            p.start()

    def stop(self) -> None:
        for p in self.providers.values():
            p.stop()

    def portlari_listele(self) -> list[dict]:
        return self.arduino_provider.mevcut_portlar()

    def arduino_port_sec(self, port: str) -> bool:
        return self.arduino_provider.port_degistir(port)

    def arduino_durum_metni(self) -> str:
        if self.arduino_provider.is_connected() and self.arduino_provider.aktif_port:
            return f"ARDUINO: BAGLI ({self.arduino_provider.aktif_port})"
        return "KONTROL: KLAVYE (WASD / YON)"

    def update(self, dt: float) -> InputState:
        for p in self.providers.values():
            p.update(dt)

        chosen = self.providers["null"]
        for name in self.order:
            p = self.providers.get(name)
            if p is not None and p.is_connected():
                chosen = p
                break

        self.active_name = chosen.name
        self._state = chosen.get_state()
        return self._state

    def get_state(self) -> InputState:
        return self._state
