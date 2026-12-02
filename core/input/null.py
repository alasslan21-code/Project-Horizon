"""Bos girdi saglayicisi: hicbir hareket uretmez."""
from .provider import InputProvider, InputState


class NullProvider(InputProvider):
    name = "null"

    def __init__(self):
        self._state = InputState(source=self.name, connected=False)

    def update(self, dt: float) -> None:
        pass

    def get_state(self) -> InputState:
        return self._state
