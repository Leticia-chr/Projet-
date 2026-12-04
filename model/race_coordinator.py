# Kart-Engine v2.3
"""RaceCoordinator : état de la course (tours, points de passage,
vainqueur)."""
from dataclasses import dataclass, field

from model.block import CheckpointBlock, FinishBlock
from model.car import Car
from model.circuit import Circuit
from model.road_tile import RoadTile


@dataclass
class PlayerProgress:
    """Progression d'un joueur dans la course.

    Attributes:
        respawn_point: (x, y, orientation) où revenir après être tombé dans
            le vide : le dernier point de passage franchi, ou le départ.
        checkpoints_passed: numéros des points de passage franchis ce tour.
        laps: nombre de tours terminés.
        on_finish_line: True si la voiture était sur la ligne à la frame
            précédente (pour ne compter le passage qu'une seule fois).
    """

    respawn_point: tuple[float, float, float]
    checkpoints_passed: set[int] = field(default_factory=set)
    laps: int = 0
    on_finish_line: bool = False


class RaceCoordinator:
    """Suit la progression des voitures et détermine le vainqueur.

    Attributes:
        circuit: circuit de la course.
        progress: numéro de joueur -> PlayerProgress.
        winner: première voiture ayant terminé tous les tours, ou None.
        elapsed_time: temps écoulé depuis le début de la course (s).
    """

    def __init__(self, circuit: Circuit, cars: list[Car]):
        self.circuit = circuit
        self.progress = {
            car.player_id: PlayerProgress((car.x, car.y, car.heading))
            for car in cars
        }
        self.winner: Car | None = None
        self.elapsed_time = 0.0

    def advance_time(self, dt: float) -> None:
        """Fait avancer le chronomètre de la course."""
        self.elapsed_time += dt

    def respawn_point(self, car: Car) -> tuple[float, float, float]:
        """Renvoie (x, y, orientation) du dernier point de passage de la
        voiture."""
        return self.progress[car.player_id].respawn_point

    def update(self, car: Car, tile: RoadTile) -> None:
        """Met à jour la progression de `car`, qui se trouve sur `tile`."""
        progress = self.progress[car.player_id]
        block = tile.block

        if isinstance(block, CheckpointBlock):
            if block.checkpoint_id not in progress.checkpoints_passed:
                progress.checkpoints_passed.add(block.checkpoint_id)
                x, y = tile.center
                progress.respawn_point = (x, y, car.heading)

        on_finish = isinstance(block, FinishBlock)
        all_passed = (len(progress.checkpoints_passed)
                      == self.circuit.checkpoint_count)
        if on_finish and not progress.on_finish_line and all_passed:
            progress.laps += 1
            progress.checkpoints_passed.clear()
            if progress.laps >= self.circuit.laps and self.winner is None:
                self.winner = car
        progress.on_finish_line = on_finish
