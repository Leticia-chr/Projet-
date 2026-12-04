# Kart-Engine v2.3
"""Lecture du clavier : traduit les touches maintenues en actions de jeu."""
import pygame

# Une entrée par joueur (joueur 1 en premier). Chaque action peut avoir
# plusieurs touches possibles (par exemple Z ou W pour accélérer).
# L'action "use_item" est prévue par l'énoncé mais les objets ne font pas
# partie des fonctionnalités de base (groupes CIMES) : elle n'est pas utilisée.
PLAYER_MAPPINGS = [
    {
        "accelerate": (pygame.K_z, pygame.K_w),
        "brake": (pygame.K_s,),
        "left": (pygame.K_q, pygame.K_a),
        "right": (pygame.K_d,),
        "use_item": (pygame.K_SPACE,),
    },
    {
        "accelerate": (pygame.K_UP,),
        "brake": (pygame.K_DOWN,),
        "left": (pygame.K_LEFT,),
        "right": (pygame.K_RIGHT,),
        "use_item": (pygame.K_RETURN,),
    },
]


class InputHandler:
    """Lire l'état du clavier pour les deux joueurs."""

    def __init__(self):
        self.mappings = PLAYER_MAPPINGS

    def get_inputs(self) -> list[dict[str, bool]]:
        """Renvoie, pour chaque joueur, un dictionnaire action -> touche
        enfoncée."""
        keys = pygame.key.get_pressed()
        return [
            {action: any(keys[key] for key in action_keys)
             for action, action_keys in mapping.items()}
            for mapping in self.mappings
        ]
