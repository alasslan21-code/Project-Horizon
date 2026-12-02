from ursina import *
import random
import math

class MeteorManager:
    START_COUNT = 8
    MAX_COUNT = 25
    STEP_SCORE = 30

    def __init__(self, player):
        self.player = player
        self.meteors = []
        self.base_speed = 15.0
        self.k_factor = 12.0  # Logaritmik zorluk çarpanı
        self.score = 0
        self.is_active = False
        self.active_count = 0

        # Havuz mantığı: tüm meteorlar önceden üretilir, başta kapalıdır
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
        return (random.uniform(-8, 8), random.uniform(-6, 6), random.uniform(50, 150))

    def _activate(self, n):
        n = min(n, self.MAX_COUNT)
        while self.active_count < n:
            m = self.meteors[self.active_count]
            m.position = self._get_random_spawn()
            m.enabled = True
            self.active_count += 1

    def start_game(self):
        self.score = 0
        self.is_active = True
        for m in self.meteors:
            m.enabled = False
        self.active_count = 0
        self._activate(self.START_COUNT)

    def update(self):
        if not self.is_active:
            return

        self.score += time.dt * 10

        # Her 30 skorda bir yeni meteor eklenir
        self._activate(self.START_COUNT + int(self.score // self.STEP_SCORE))

        # Logaritmik hız algoritması
        current_speed = self.base_speed + self.k_factor * math.log(self.score + 1)

        for m in self.meteors[:self.active_count]:
            prev_z = m.z
            m.z -= current_speed * time.dt
            m.rotation_x += time.dt * 50
            m.rotation_y += time.dt * 30

            # Çarpışma kontrolü
            r = m.scale_x * 0.38 + 0.35
            dxy = math.hypot(m.x - self.player.x, m.y - self.player.y)
            z_hit = min(m.z, prev_z) - 0.4 <= self.player.z <= max(m.z, prev_z) + 0.4
            if dxy < r and z_hit:
                self.is_active = False
                return "GAME_OVER"

            # Kameranın arkasına geçen meteoru başa sar
            if m.z < -10:
                m.position = self._get_random_spawn()

        return "PLAYING"

    def reset(self):
        self.is_active = False
        self.score = 0
        self.active_count = 0
        for m in self.meteors:
            m.enabled = False
            m.position = self._get_random_spawn()
