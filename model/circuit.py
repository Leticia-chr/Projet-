# Kart-Engine v2.3
"""Circuit : grille de cases construite à partir d'une description
textuelle."""
from __future__ import annotations
import math
from constants import GRID_COLS, GRID_ROWS, TILE_SIZE
from model.block import (BoostBlock, CheckpointBlock, FinishBlock, StartBlock)
from model.road_tile import RoadTile
from model.terrain import Dirt, Grass, Ice, Road, Terrain, Void, Wall
# Symboles de terrain dans la description textuelle d'un circuit.
TERRAIN_SYMBOLS = {"R": Road, "G": Grass, "D": Dirt, "I": Ice, "V": Void, "W": Wall}
# Symboles de bloc : le terrain sous un bloc est toujours de la route.
BLOCK_SYMBOLS = {"C": CheckpointBlock, "L": FinishBlock, "B": BoostBlock}
START_SYMBOLS = {"1": 1, "2": 2}
# Terrain renvoyé pour tout point situé hors de la carte.
OUTSIDE_TERRAIN = Void()
class Circuit:
    """Circuit de course : grille 2D de cases (RoadTile).

    Attributes:
        name: nom affiché dans le menu.
        grid: liste de lignes ; grid[row][col] est une RoadTile.
        laps: nombre de tours à effectuer pour gagner.
        start_heading: orientation initiale des voitures (radians,
            convention trigonométrique : 0 = vers la droite).
        start_positions: dictionnaire numéro de joueur -> case de départ.
        checkpoint_count: nombre de points de passage du circuit.
    """

    def __init__(self, name: str, grid: list[list[RoadTile]], laps: int,
                 start_heading: float):
        self.name = name
        self.grid = grid
        self.laps = laps
        self.start_heading = start_heading
        self.start_positions = self._find_start_positions()
        self.checkpoint_count = self._number_checkpoints()

    @classmethod
    def from_layout(cls, name: str, layout: tuple[str, ...], laps: int = 3,
                    start_heading_deg: float = 0.0) -> "Circuit":
        """Construit un circuit depuis une description textuelle.

        Args:
            name: nom du circuit.
            layout: une chaîne par ligne, un caractère par case.
            laps: nombre de tours.
            start_heading_deg: orientation de départ en degrés
                (0 = droite, 90 = haut).

        Raises:
            ValueError: si la taille de la grille est mauvaise ou si un
                symbole est inconnu.
        """
        if len(layout) != GRID_ROWS:
            raise ValueError(f"{name} : {GRID_ROWS} lignes attendues")
        grid = []
        for row_idx, line in enumerate(layout):
            if len(line) != GRID_COLS:
                raise ValueError(
                    f"{name} : ligne {row_idx} de longueur {len(line)}, "
                    f"{GRID_COLS} attendu")
            grid.append([cls._make_tile(symbol, col_idx, row_idx)
                         for col_idx, symbol in enumerate(line)])
        return cls(name, grid, laps, math.radians(start_heading_deg))

    @staticmethod
    def _make_tile(symbol: str, col: int, row: int) -> RoadTile:
        """Crée la case correspondant à un symbole de la description."""
        if symbol in TERRAIN_SYMBOLS:
            return RoadTile(col, row, TERRAIN_SYMBOLS[symbol]())
        if symbol in BLOCK_SYMBOLS:
            return RoadTile(col, row, Road(), BLOCK_SYMBOLS[symbol]())
        if symbol in START_SYMBOLS:
            return RoadTile(col, row, Road(),
                            StartBlock(START_SYMBOLS[symbol]))
        raise ValueError(
            f"Symbole inconnu {symbol!r} (colonne {col}, ligne {row})")

    def _find_start_positions(self) -> dict[int, RoadTile]:
        """Repère la case de départ de chaque joueur."""
        positions = {}
        for row in self.grid:
            for tile in row:
                if isinstance(tile.block, StartBlock):
                    positions[tile.block.player_id] = tile
        if set(positions) != {1, 2}:
            raise ValueError(
                f"{self.name} : il faut un bloc de départ « 1 » et un « 2 »")
        return positions

    def _number_checkpoints(self) -> int:
        """Numérote les points de passage et renvoie leur nombre.

        Des cases « C » voisines forment un seul point de passage (on
        parcourt chaque groupe de cases connectées).
        """
        visited: set[tuple[int, int]] = set()
        count = 0
        for row in self.grid:
            for tile in row:
                if (isinstance(tile.block, CheckpointBlock)
                        and (tile.col, tile.row) not in visited):
                    self._label_group(tile, count, visited)
                    count += 1
        return count

    def _label_group(self, start: RoadTile, checkpoint_id: int,
                     visited: set[tuple[int, int]]) -> None:
        """Donne le même numéro à toutes les cases « C » connectées à
        `start`."""
        stack = [start]
        while stack:
            tile = stack.pop()
            if (tile.col, tile.row) in visited:
                continue
            visited.add((tile.col, tile.row))
            tile.block.checkpoint_id = checkpoint_id
            for neighbour in self._neighbours(tile):
                if isinstance(neighbour.block, CheckpointBlock):
                    stack.append(neighbour)

    def _neighbours(self, tile: RoadTile) -> list[RoadTile]:
        """Cases voisines (haut, bas, gauche, droite) situées dans la
        grille."""
        result = []
        for d_col, d_row in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            col, row = tile.col + d_col, tile.row + d_row
            if 0 <= col < GRID_COLS and 0 <= row < GRID_ROWS:
                result.append(self.grid[row][col])
        return result

    def tile_at(self, x: float, y: float) -> RoadTile | None:
        """Renvoie la case contenant le point (x, y) en pixels, ou None
        hors carte."""
        col = int(x // TILE_SIZE)
        row = int(y // TILE_SIZE)
        if 0 <= col < GRID_COLS and 0 <= row < GRID_ROWS:
            return self.grid[row][col]
        return None

    def is_blocked(self, x: float, y: float, radius: float) -> bool:
        """Indique si un disque de centre (x, y) touche un mur.

        On teste le centre, les quatre points du cercle sur les axes et
        les quatre points en diagonale.
        """
        diagonal = radius * 0.7
        offsets = [(0, 0), (radius, 0), (-radius, 0), (0, radius),
                   (0, -radius), (diagonal, diagonal), (diagonal, -diagonal),
                   (-diagonal, diagonal), (-diagonal, -diagonal)]
        for d_x, d_y in offsets:
            tile = self.tile_at(x + d_x, y + d_y)
            if tile is not None and tile.terrain.is_wall:
                return True
        return False

    def terrain_at(self, x: float, y: float) -> Terrain:
        """Terrain au point (x, y) ; l'extérieur de la carte est du vide."""
        tile = self.tile_at(x, y)
        return OUTSIDE_TERRAIN if tile is None else tile.terrain
