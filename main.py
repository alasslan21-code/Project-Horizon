import os
os.environ["LIBGL_ALWAYS_SOFTWARE"] = "1"
from ursina import *
from core.input.manager import InputManager
from core.config.loader import load_config
from core.modding.loader import ModLoader

# --- Mod loader: config/mods.json'dan aktif modu oku ---
mods_cfg = load_config('config/mods.json')
loader = ModLoader(mods_cfg)
try:
    loader.planla()
except Exception as e:
    print(f"[MOD PLAN HATASI] {e} -> Modsuz baslatiliyor.")
    loader = ModLoader({"aktif_kume": "bos", "kumeler": {"bos": {"modlar": []}}})
    loader.planla()

# Siniflari loader'dan al (override varsa moddan, yoksa ana oyundan)
Player = loader.yukle('player').Player
MeteorManager = loader.yukle('meteor').MeteorManager
MainMenu = loader.yukle('menu').MainMenu
retro_scene = loader.yukle('retro_scene')
create_sun = retro_scene.create_sun
create_mountains = retro_scene.create_mountains
update_mountains = retro_scene.update_mountains
import atexit


# --- Config ---
input_cfg = load_config('config/input.json')
game_cfg = load_config('config/game.json')
player_cfg = game_cfg.get('player', {})
world_cfg = game_cfg.get('world', {})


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

# --- Girdi yoneticisi ---
input_mgr = InputManager(
    preferred=input_cfg.get('preferred_provider', 'arduino'),
    port=input_cfg.get('arduino_port', '/dev/ttyUSB0'),
)
input_mgr.start()

# Sistem Bileşenleri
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
menu = MainMenu(start_callback=start_game, input_mgr=input_mgr, mod_loader=loader)

def go_home():
    meteors.reset()
    menu._home_clicked()

menu.btn_home.on_click = go_home

def update():
    global player
    if menu.game_over:
        speed = 0
    else:
        base_scroll = world_cfg.get('base_scroll_speed', 60.0)
        score_factor = world_cfg.get('scroll_score_factor', 0.05)
        speed = base_scroll + (meteors.score * score_factor if meteors.is_active else 0)
    floor.z -= speed * time.dt
    floor.z = 160 + (floor.z - 160) % 10
    update_mountains(mountains, speed)

    if meteors.is_active:
        state = input_mgr.update(time.dt)
        player.update_from_input(state, player_cfg)

        result = meteors.update()
        score_text.text = f"SCORE: {int(meteors.score)}"

        if result == "GAME_OVER":
            score_text.enabled = False
            destroy(player)
            player = None
            menu.show(score=meteors.score)

def on_quit():
    input_mgr.stop()

atexit.register(on_quit)

app.run()
