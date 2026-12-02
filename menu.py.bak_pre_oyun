import math
from ursina import *
from panda3d.core import TransparencyAttrib

BASE_PITCH = -18
SWAY_ROLL = 14
SWAY_YAW = 18
BARREL_EVERY = 10
SHIP_Y = -0.33


class MainMenu:
    def __init__(self, start_callback):
        self.start_callback = start_callback
        self.game_over = False

        self.panel = Entity(parent=camera.ui)
        self.bg = Sprite('white_cube', color=color.rgba(0, 0, 0, 0.55), scale=(20, 10), parent=self.panel, z=1)

        self.title = Text(text="PROJECT HORIZON", origin=(0, 0), y=0.3, scale=3, parent=self.panel, color=color.cyan)

        self.ships = ['ucak']
        self.selected_ship = self.ships[0]

        self.btn_start = Button(text="START MISSION", color=color.azure, scale=(0.4, 0.1), y=-0.1, parent=self.panel)
        self.btn_start.on_click = self._start_clicked

        self.btn_home = Button(text="MAIN MENU", color=color.violet, scale=(0.4, 0.1), y=-0.25, parent=self.panel, enabled=False)
        self.btn_home.on_click = self._home_clicked

        self.preview = Entity(parent=self.panel, position=(0, SHIP_Y, -1))
        self.ship = Entity(parent=self.preview, model=self.selected_ship,
                           texture=self.selected_ship, unlit=True)
        self.ship.setTransparency(TransparencyAttrib.M_none)
        try:
            lo, hi = self.ship.model.getTightBounds()
            size = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
            k = 0.3 / size
            cx = (lo.x + hi.x) / 2
            cy = (lo.y + hi.y) / 2
            cz = (lo.z + hi.z) / 2
            self.ship.scale = k
            self.ship.position = Vec3(-cx * k, -cy * k, -cz * k)
        except Exception:
            self.ship.scale = 0.1

        self.t = 0
        self.preview.update = self._idle

    def _idle(self):
        self.t += time.dt
        t = self.t
        roll = SWAY_ROLL * math.sin(t * 0.7)
        if BARREL_EVERY:
            ph = (t % BARREL_EVERY) / BARREL_EVERY
            if ph > 0.8:
                p = (ph - 0.8) / 0.2
                roll += 360 * (p * p * (3 - 2 * p))
        self.preview.rotation_x = BASE_PITCH + 4 * math.sin(t * 0.9)
        self.preview.rotation_y = SWAY_YAW * math.sin(t * 0.5)
        self.preview.rotation_z = roll
        self.preview.y = SHIP_Y + 0.012 * math.sin(t * 1.3)
        self.preview.x = 0.02 * math.sin(t * 0.4)

    def _start_clicked(self):
        self.panel.enabled = False
        self.game_over = False
        self.start_callback(self.selected_ship)

    def _home_clicked(self):
        self.game_over = False
        self.title.text = "PROJECT HORIZON"
        self.title.color = color.cyan
        self.btn_home.enabled = False
        self.preview.enabled = True

    def show(self, score=0):
        self.panel.enabled = True
        self.game_over = True
        self.title.text = f"GAME OVER\nSCORE: {int(score)}"
        self.title.color = color.red
        self.btn_home.enabled = True
        self.preview.enabled = False
