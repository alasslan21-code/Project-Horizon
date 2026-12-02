from ursina import *
from panda3d.core import TransparencyAttrib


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
        self.setTransparency(TransparencyAttrib.M_none)
        self.target_x = 0
        self.target_y = 0
        self.target_roll = 0
        self.target_pitch = 0

    def update_from_sensor(self, roll, pitch):
        # Sensör verisini X ve Y eksenindeki harekete çevir
        # Roll ve Pitch değerlerini haritalandır
        mapped_x = clamp(-roll / 15, -6, 6)   
        mapped_y = clamp(pitch / 15, -4, 4)  

        self.target_x = mapped_x
        self.target_y = mapped_y

        # Uçak yatış ve şahlanma dinamiği (Banking & Pitching)
        self.target_roll = -roll * 1.5
        self.target_pitch = clamp(-pitch * 0.35, -60, 60)

        # Yumuşak interpolasyon (Lerp) ile akışkan hareket
        self.x = lerp(self.x, self.target_x, time.dt * 5)
        self.y = lerp(self.y, self.target_y, time.dt * 5)
        
        self.rotation_z = lerp(self.rotation_z, self.target_roll, time.dt * 8)
        self.rotation_x = lerp(self.rotation_x, self.target_pitch, time.dt * 8)
        
