import os
os.environ["LIBGL_ALWAYS_SOFTWARE"] = "1"
from ursina import *
from player import Player
from meteor import MeteorManager
from menu import MainMenu
from arduino_reader import ArduinoReader
from retro_scene import create_sun, create_mountains, update_mountains
import atexit


app = Ursina(title="Project Horizon", borderless=False)
Texture.default_filtering = 'mipmap'
base.wireframeOff()
window.vsync = True
window.fps_counter.enabled = True
window.borderless = False
window.fullscreen = False
window.size = (1280, 720)

# Ortam ve Işıklandırma
window.color = color.hex('03000a')
scene.fog_color = color.hex('03000a')
scene.fog_density = (40, 160)

AmbientLight(color=color.hex('#241a3a'))
DirectionalLight(y=2, z=3, shadows=False, rotation=(45, -45, 45),
                 color=color.hex('#8a50b0'))


floor = Entity(model=Grid(40, 40, thickness=2), rotation_x=90,
               scale=400, position=(0, -9, 170),
               color=color.hex('8a1fa0'), unlit=True)

sun = create_sun()
mountains = create_mountains()

# Sistem Bileşenleri
reader = ArduinoReader(port='/dev/ttyUSB0')
player = None
meteors = None
menu = None
score_text = Text(text="", position=(-0.85, 0.45), scale=2,
                  color=color.yellow, enabled=False)

def start_game(ship_model):
    global player, meteors
    if player:
        destroy(player)
    player = Player(model_name=ship_model)
    meteors.player = player
    meteors.start_game()
    score_text.enabled = True

meteors = MeteorManager(player)
menu = MainMenu(start_callback=start_game)

def go_home():
    meteors.reset()
    menu._home_clicked()

menu.btn_home.on_click = go_home

def update():
    global player
    if menu.game_over:
        speed = 0
    else:
        speed = 60 + (meteors.score * 0.05 if meteors.is_active else 0)
    floor.z -= speed * time.dt
    floor.z = 160 + (floor.z - 160) % 10
    update_mountains(mountains, speed)

    if meteors.is_active:
        player.update_from_sensor(reader.roll, reader.pitch)

        state = meteors.update()
        score_text.text = f"SCORE: {int(meteors.score)}"

        if state == "GAME_OVER":
            score_text.enabled = False
            destroy(player)
            player = None
            menu.show(score=meteors.score)

def on_quit():
    reader.stop()

atexit.register(on_quit)

app.run()
