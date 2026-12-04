# Kart-Engine v2.3
"""Terrains du circuit : chacun fixe l'adhérence, la traction et le
frottement."""


class Terrain:
    """Terrain générique d'une case du circuit. [TERRA-7]

    Les valeurs sont des attributs de classe : chaque sous-classe redéfinit
    celles qui la distinguent des autres.

    Attributes:
        name: identifiant texte (la vue s'en sert pour choisir la couleur).
        grip: adhérence, entre 0 et 1. Plus elle est grande, plus il est
            difficile de déraper et plus la voiture recolle vite à sa
            trajectoire. Elle est multipliée par GRIP_SCALE dans car.py.
        traction: facilité à accélérer ou à freiner sur ce terrain (0 à 1).
        drift_friction: frottement subi quand la voiture dérape (en 1/s).
        is_void: True si la case est du vide (la voiture est téléportée).
        is_wall: True si la case est un mur (infranchissable).
    """

    name = "terrain"
    grip = 1.0
    traction = 1.0
    drift_friction = 1.0
    is_void = False
    is_wall = False


class Road(Terrain):
    """Route : traction élevée, difficile de déraper, frottement très fort.
    [TERRA-7]"""

    name = "road"
    grip = 1.0
    traction = 1.0
    drift_friction = 2.5


class Grass(Terrain):
    """Herbe : traction moyenne, facile de déraper, frottement fort.
    [TERRA-7]"""

    name = "grass"
    grip = 0.70
    traction = 0.60
    drift_friction = 1.8


class Dirt(Terrain):
    """Terre : traction moyenne, très facile de déraper, frottement moyen.
    [TERRA-7]"""

    name = "dirt"
    grip = 0.55
    traction = 0.55
    drift_friction = 1.0


class Ice(Terrain):
    """Glace : faible traction, dérapage quasi permanent, presque sans
    frottement. [TERRA-7]"""

    name = "ice"
    grip = 0.12
    traction = 0.25
    drift_friction = 0.03


class Void(Terrain):
    """Vide : téléporte la voiture à son dernier point de passage. [TERRA-7]

    L'extérieur de la carte est aussi considéré comme du vide.
    """

    name = "void"
    grip = 0.0
    traction = 0.0
    drift_friction = 0.0
    is_void = True


class Wall(Terrain):
    """Mur : terrain infranchissable, la voiture rebondit dessus. [TERRA-7]

    Les collisions sont gérées par GameModel (la voiture ne pénètre jamais
    dans un mur).
    """

    name = "wall"
    grip = 0.0
    traction = 0.0
    drift_friction = 0.0
    is_wall = True
