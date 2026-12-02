from ursina import *
from panda3d.core import TransparencyAttrib
from core.modding.hooks import calistir

try:
    from core.input.provider import InputState
except ImportError:
    InputState = None


def _mat_yap(ent):
    ent.alpha = 1.0
    ent.clearTransparency()
    ent.setTransparency(TransparencyAttrib.M_none, 1)
    ent.setDepthTest(True, 1)
    ent.setDepthWrite(True, 1)
    ent.setBin('opaque', 0)


class Player(Entity):
    def __init__(self, model_name='cube', **kwargs):
        super().__init__(
            model=model_name,
            texture=model_name,
            color=color.white,
            scale=(1, 1, 1),
            position=(0, 0, 0),
            collider='box',
            **kwargs
        )
        _mat_yap(self)
        self.target_x = 0
        self.target_y = 0
        self.target_roll = 0
        self.target_pitch = 0

    def _pick_profile(self, cfg: dict, boost: bool) -> dict:
        if 'normal' in cfg or 'boost' in cfg:
            return cfg.get('boost' if boost else 'normal', {})
        return cfg

    def update_from_input(self, state, cfg: dict | None = None):
        # --- MOD HOOK: before ---
        calistir("Player.update_from_input", "before", self, state, cfg)

        cfg = cfg or {}
        prof = self._pick_profile(cfg, getattr(state, 'boost', False))

        range_x = cfg.get('move_range_x', 6.0) * prof.get('range_scale', 1.0)
        range_y = cfg.get('move_range_y', 4.0) * prof.get('range_scale', 1.0)
        lerp_speed = prof.get('lerp_speed', 5.0)
        rot_lerp = prof.get('rotation_lerp_speed', 8.0)

        self.target_x = state.x * range_x
        self.target_y = state.y * range_y

        if state.roll or state.pitch:
            self.target_roll = -state.roll * cfg.get('arduino_roll_scale', 1.5)
            pitch_clamp = cfg.get('arduino_pitch_clamp', 60.0)
            self.target_pitch = clamp(
                -state.pitch * cfg.get('arduino_pitch_scale', 0.35),
                -pitch_clamp, pitch_clamp
            )
        else:
            self.target_roll = -state.x * prof.get('bank_roll', 20.0)
            self.target_pitch = -state.y * prof.get('bank_pitch', 10.0)

        self.x = lerp(self.x, self.target_x, time.dt * lerp_speed)
        self.y = lerp(self.y, self.target_y, time.dt * lerp_speed)
        self.rotation_z = lerp(self.rotation_z, self.target_roll, time.dt * rot_lerp)
        self.rotation_x = lerp(self.rotation_x, self.target_pitch, time.dt * rot_lerp)

        # --- MOD HOOK: after ---
        calistir("Player.update_from_input", "after", self, state, cfg)

    # --- Geriye donuk uyumluluk ---
    def update_from_sensor(self, roll, pitch):
        from core.input.provider import InputState
        state = InputState(
            x=max(-1.0, min(1.0, -roll / 15.0)),
            y=max(-1.0, min(1.0, pitch / 15.0)),
            roll=roll,
            pitch=pitch,
            source='arduino',
            connected=True,
        )
        self.update_from_input(state, cfg=None)
