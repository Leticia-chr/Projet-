"""Modèle principal : état du jeu, circuit courant, voitures et course."""
from constants import CAR_RADIUS, WALL_BOUNCE, GameState, PLAYER_COLORS
from model.car import Car
from model.circuit import Circuit
from model.circuit_data import CIRCUIT_DEFINITIONS
from model.race_coordinator import RaceCoordinator


class GameModel:
    """Regroupe toutes les données et les règles du jeu (partie « Modèle »).

    Attributes:
        state: état courant de l'automate (valeur de GameState).
        circuit_definitions: descriptions des circuits proposés au menu.
        selected_index: indice du circuit sélectionné dans le menu.
        circuit: circuit de la course en cours, ou None.
        cars: voitures des deux joueurs (triées par numéro de joueur).
        race: RaceCoordinator de la course en cours, ou None.
    """

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit_definitions = CIRCUIT_DEFINITIONS
        self.selected_index = 0
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        self.race: RaceCoordinator | None = None

    def select_next_circuit(self) -> None:
        """Sélectionne le circuit suivant dans la liste (retour au début à
        la fin)."""
        self.selected_index = ((self.selected_index + 1)
                               % len(self.circuit_definitions))

    def select_previous_circuit(self) -> None:
        """Sélectionne le circuit précédent dans la liste."""
        self.selected_index = ((self.selected_index - 1)
                               % len(self.circuit_definitions))

    def load_circuit(self) -> None:
        """Construit le circuit sélectionné, place les voitures, crée la
        course."""
        definition = self.circuit_definitions[self.selected_index]
        self.circuit = Circuit.from_layout(
            name=definition["name"],
            layout=definition["layout"],
            laps=definition["laps"],
            start_heading_deg=definition["start_heading_deg"],
        )
        self.spawn_cars()
        self.race = RaceCoordinator(self.circuit, self.cars)

    def spawn_cars(self) -> None:
        """Place une voiture sur chaque bloc de départ."""
        self.cars = []
        for player_id in sorted(self.circuit.start_positions):
            x, y = self.circuit.start_positions[player_id].center
            self.cars.append(Car(player_id, x, y, self.circuit.start_heading,
                                 PLAYER_COLORS[player_id]))

    def update(self, dt: float) -> None:
        """Avance la course de `dt` secondes (appelée une fois par frame)."""
        if self.state != GameState.RACING or self.circuit is None:
            return
        self.race.advance_time(dt)
        for car in self.cars:
            self._update_car(car, dt)
        if self.race.winner is not None:
            self.state = GameState.FINISHED

    def _update_car(self, car: Car, dt: float) -> None:
        """Déplace une voiture puis applique les règles de la case où elle
        arrive."""
        terrain = self.circuit.terrain_at(car.x, car.y)
        old_x, old_y = car.x, car.y
        car.update(dt, terrain)
        self._resolve_wall_collision(car, old_x, old_y)

        tile = self.circuit.tile_at(car.x, car.y)
        if tile is None or tile.terrain.is_void:
            x, y, heading = self.race.respawn_point(car)
            car.reset_to(x, y, heading)
            return

        if tile.block is not None:
            tile.block.apply_to_car(car)
        self.race.update(car, tile)

    def _resolve_wall_collision(self, car: Car, old_x: float,
                                old_y: float) -> None:
        """Empêche la voiture d'entrer dans un mur et la fait rebondir.

        Si la nouvelle position touche un mur, on essaie de garder le
        déplacement sur un seul axe (la voiture glisse le long du mur) ;
        la composante de vitesse qui pousse vers le mur est inversée et
        atténuée.
        """
        if not self.circuit.is_blocked(car.x, car.y, CAR_RADIUS):
            return
        new_x, new_y = car.x, car.y
        if not self.circuit.is_blocked(new_x, old_y, CAR_RADIUS):
            car.y = old_y
            car.vy *= -WALL_BOUNCE
        elif not self.circuit.is_blocked(old_x, new_y, CAR_RADIUS):
            car.x = old_x
            car.vx *= -WALL_BOUNCE
        else:
            car.x, car.y = old_x, old_y
            car.vx *= -WALL_BOUNCE
            car.vy *= -WALL_BOUNCE
