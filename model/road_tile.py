# Kart-Engine v2.3
"""Case du circuit : un terrain et, éventuellement, un bloc."""
from __future__ import annotations
from constants import TILE_SIZE
from model.block import Block
from model.terrain import Terrain


class RoadTile:
    """Une case de la grille du circuit.

    Le dessin de la case n'est plus fait ici mais dans la vue (GameView),
    pour que le modèle ne dépende pas de pygame.

    Attributes:
        col: numéro de colonne dans la grille.
        row: numéro de ligne dans la grille.
        terrain: terrain de la case.
        block: bloc posé sur la case, ou None.
    """

    def __init__(self, col: int, row: int, terrain: Terrain,
                 block: Block | None = None):
        self.col = col
        self.row = row
        self.terrain = terrain
        self.block = block

    @property
    def center(self) -> tuple[float, float]:
        """Coordonnées (x, y) en pixels du centre de la case."""
        return (self.col * TILE_SIZE + TILE_SIZE / 2,
                self.row * TILE_SIZE + TILE_SIZE / 2)
