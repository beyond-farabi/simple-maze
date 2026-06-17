
# Ukuran jendela & frame-rate 
WIN_WIDTH  = 1000
WIN_HEIGHT = 700
FPS        = 60
HUD_HEIGHT = 56          # tinggi bilah info di bagian atas

# Ukuran objek (piksel) 
HERO_SIZE   = 46
ENEMY_SIZE  = 44
GOAL_SIZE   = 50
BULLET_SIZE = 14

# Kecepatan & aturan 
HERO_SPEED    = 5        # piksel per frame
BULLET_SPEED  = 11
FIRE_COOLDOWN = 200      # jeda antar-tembakan (milidetik)

# Warna (R, G, B) 
COL_BG        = (16, 18, 30)
COL_WALL      = (52, 78, 190)
COL_WALL_EDGE = (96, 130, 245)
COL_HERO      = (250, 210, 40)
COL_ENEMY     = (232, 72, 72)
COL_ENEMY_EYE = (255, 230, 230)
COL_BULLET    = (255, 244, 130)
COL_GOAL      = (70, 220, 130)
COL_TEXT      = (238, 240, 248)
COL_TEXT_DIM  = (150, 158, 180)
COL_HUD_BG    = (10, 11, 20)
COL_WIN       = (40, 160, 90)
COL_LOSE      = (170, 45, 45)


#   ASSET_PATH = "C:/Algonova/Courses/Python Pro I/Modul 6/L4/"
ASSET_PATH = ""

WALL_DEFS = [
    (180, 110, 30, 360),
    (180, 110, 250, 30),
    (380, 250, 30, 240),
    (380, 470, 320, 30),
    (560, 110, 30, 360),
    (560, 110, 260, 30),
    (790, 250, 30, 300),
    (650, 590, 230, 30),
    (300, 590, 30, 90),
]
