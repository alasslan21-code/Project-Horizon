from ursina import *
import random
import math
from core.modding.hooks import calistir

_START_COUNT = 8
_MAX_COUNT = 25
_STEP_SCORE = 30
_BASE_SPEED = 15.0
_K_FACTOR = 12.0


class MeteorManager:
    def __init__(self, player, cfg: dict | None = None):
        self.player = player
        cfg = cfg or {}

        self.START_COUNT = cfg.get('start_count', _START_COUNT)
        self.MAX_COUNT = cfg.get('max_count', _MAX_COUNT)
        self.STEP_SCORE = cfg.get('step_score', _STEP_SCORE)
        self.base_speed = cfg.get('base_speed', _BASE_SPEED)
        self.k_factor = cfg.get('k_factor', _K_FACTOR)
        self._spawn_x = tuple(cfg.get('spawn_x', (-8, 8)))
        self._spawn_y = tuple(cfg.get('spawn_y', (-6, 6)))
        self._spawn_z = tuple(cfg.get('spawn_z', (50, 150)))

        self.meteors = []
        self.score = 0
        self.is_active = False
        self.active_count = 0

        for _ in range(self.MAX_COUNT):
            m = Entity(
                model='meteor',
                color=color.white,
                texture='meteor',
                scale=random.uniform(1, 3),
                collider='sphere',
                position=self._get_random_spawn(),
                enabled=False
            )
            self.meteors.append(m)

    def _get_random_spawn(self):
        return (
            random.uniform(*self._spawn_x),
            random.uniform(*self._spawn_y),
            random.uniform(*self._spawn_z),
        )

    def _activate(self, n):
        n = min(n, self.MAX_COUNT)
        while self.active_count < n:
            m = self.meteors[self.active_count]
            m.position = self._get_random_spawn()
            m.enabled = True
            self.active_count += 1

    def start_game(self):
        # --- MOD HOOK: before ---
        calistir("MeteorManager.start_game", "before", self)

        self.score = 0
        self.is_active = True
        for m in self.meteors:
            m.enabled = False
        self.active_count = 0
        self._activate(self.START_COUNT)

        # --- MOD HOOK: after ---
        calistir("MeteorManager.start_game", "after", self)

    def update(self):
        # --- MOD HOOK: before ---
        calistir("MeteorManager.update", "before", self)

        if not self.is_active:
            calistir("MeteorManager.update", "after", self)
            return

        self.score += time.dt * 10
        self._activate(self.START_COUNT + int(self.score // self.STEP_SCORE))
        current_speed = self.base_speed + self.k_factor * math.log(self.score + 1)

        sonuc = "PLAYING"

        for m in self.meteors[:self.active_count]:
            prev_z = m.z
            m.z -= current_speed * time.dt
            m.rotation_x += time.dt * 50
            m.rotation_y += time.dt * 30

            r = m.scale_x * 0.38 + 0.35
            dxy = math.hypot(m.x - self.player.x, m.y - self.player.y)
            z_hit = min(m.z, prev_z) - 0.4 <= self.player.z <= max(m.z, prev_z) + 0.4
            if dxy < r and z_hit:
                self.is_active = False
                sonuc = "GAME_OVER"
                break

            if m.z < -10:
                m.position = self._get_random_spawn()

        # --- MOD HOOK: after (sonuc ile) ---
        calistir("MeteorManager.update", "after", self, sonuc)

        return sonuc

    def reset(self):
        calistir("MeteorManager.reset", "before", self)
        self.is_active = False
        self.score = 0
        self.active_count = 0
        for m in self.meteors:
            m.enabled = False
            m.position = self._get_random_spawn()
        calistir("MeteorManager.reset", "after", self)
