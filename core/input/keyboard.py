"""Klavye girdi saglayicisi: WASD + ok tuslari + Shift boost."""
from ursina import held_keys
from .provider import InputProvider, InputState


class KeyboardProvider(InputProvider):
    name = "keyboard"

    # Ursina held_keys tus isimleri
    LEFT = ('a', 'left arrow')
    RIGHT = ('d', 'right arrow')
    UP = ('w', 'up arrow')
    DOWN = ('s', 'down arrow')
    BOOST = ('left shift', 'right shift', 'shift')

    def __init__(self):
        self._state = InputState(source=self.name, connected=True)

    def _held(self, keys):
        return any(held_keys.get(k, 0) for k in keys)

    def update(self, dt: float) -> None:
        x = 0.0
        y = 0.0
        if self._held(self.LEFT):
            x -= 1.0
        if self._held(self.RIGHT):
            x += 1.0
        if self._held(self.UP):
            y += 1.0
        if self._held(self.DOWN):
            y -= 1.0
        self._state.x = x
        self._state.y = y
        self._state.roll = 0.0
        self._state.pitch = 0.0
        self._state.connected = True
        self._state.boost = self._held(self.BOOST)

    def get_state(self) -> InputState:
        return self._state
