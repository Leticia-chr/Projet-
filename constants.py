# Kart-Engine v2.3
"""Constantes globales : fenêtre, grille, boucle de jeu et couleurs."""

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60
# Durée maximale (en secondes) d'une frame pour la physique : évite les
# "sauts" si l'ordinateur ralentit un instant.
MAX_FRAME_TIME = 0.05
# Durée du compte à rebours avant le départ (en secondes).
COUNTDOWN_DURATION = 3.0

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

# La voiture est dessinée "vers la droite" : la longueur est selon l'axe x.
CAR_LENGTH = 50
CAR_WIDTH = 30
# Rayon du cercle utilisé pour détecter les collisions avec les murs.
CAR_RADIUS = 18
# Part de la vitesse conservée (en sens inverse) après un choc contre un mur.
WALL_BOUNCE = 0.3


class GameState:
    """États de l'automate qui décrit l'écran courant du jeu."""
    
    MENU = "menu"
    CIRCUIT_SELECT = "circuit_select"
    COUNTDOWN = "countdown"
    HELP = "help"
    RACING = "racing"
    FINISHED = "finished"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)

# --- Couleurs des terrains (clé = attribut `name` de la classe Terrain) ---
TERRAIN_COLORS = {
    "road": (80, 80, 90),
    "grass": (34, 160, 70),
    "dirt": (139, 90, 43),
    "ice": (170, 220, 240),
    "void": (8, 8, 14),
    "wall": (120, 62, 52),
}

# --- Couleurs des blocs (clé = symbole du bloc) ---
BLOCK_COLORS = {
    "C": (0, 170, 255),
    "B": (255, 170, 0),
    "1": (220, 40, 40),
    "2": (50, 90, 230),
}

# --- Couleur de chaque voiture (clé = numéro du joueur) ---
PLAYER_COLORS = {1: (220, 40, 40), 2: (50, 90, 230)}