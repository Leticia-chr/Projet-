# Kart-Engine v2.3
"""Description des circuits disponibles dans le menu.

Chaque circuit est une grille de 12 lignes de 16 caractères.

Terrains :  R route, G herbe, D terre, I glace, V vide, W mur
Blocs (posés sur de la route) :
    C point de passage (les cases C voisines forment un seul point)
    L ligne d'arrivée
    B boost
    1, 2 positions de départ des joueurs 1 et 2
"""

CIRCUIT_DEFINITIONS = [
    {
        "name": "Circuit Classique",
        "laps": 3,
        "start_heading_deg": 0,
        "layout": (
            "WWWWWWWWWWWWWWWW",
            "WGGGGGGGGGGGGGGW",
            "WGRRRBRRCRDDRRGW",
            "WGRRRBRRCRDDRRGW",
            "WGDDGGGGGGGGRRGW",
            "WGDDGGVVVVGGCCGW",
            "WGCCGGVVVVGGIIGW",
            "WGRRGGGGGGGGIIGW",
            "WGR1RRLRRRBRRRGW",
            "WGR2RRLRRRBRRRGW",
            "WGGGGGGGGGGGGGGW",
            "WWWWWWWWWWWWWWWW",
        ),
    },
    {
        "name": "Lac de Glace",
        "laps": 2,
        "start_heading_deg": 0,
        "layout": (
            "WWWWWWWWWWWWWWWW",
            "WRR1RRLRRIIIRRRW",
            "WRR2RRLRRIIIRRRW",
            "WBBVVVVVVVVVVRRW",
            "WRRVVVVVVVVVVRRW",
            "WCCVVVVVVVVVVCCW",
            "WRRVVVVVVVVVVRRW",
            "WRRVVVVVVVVVVBBW",
            "WRRVVVVVVVVVVRRW",
            "WRRRDDRRCRRRRRRW",
            "WRRRDDRRCRRRRRRW",
            "WWWWWWWWWWWWWWWW",
        ),
    },
]
