# Kart-Engine v2.3
"""Tests du modèle (sans fenêtre pygame) : python -m unittest"""
import unittest

from constants import GameState
from model import car as car_module
from model.block import CheckpointBlock, FinishBlock
from model.car import Car
from model.circuit import Circuit
from model.circuit_data import CIRCUIT_DEFINITIONS
from model.game_model import GameModel
from model.terrain import Dirt, Grass, Ice, Road, Void, Wall

DT = 1 / 60


def make_car(heading: float = 0.0, speed: float = 0.0) -> Car:
    """Voiture de test, en (500, 500), lancée vers la droite à `speed`."""
    car = Car(1, 500.0, 500.0, heading, (255, 0, 0))
    car.vx = speed
    return car


def run(car: Car, terrain, seconds: float, accelerate=False, brake=False,
        left=False) -> None:
    """Fait avancer la voiture avec des commandes constantes."""
    for _ in range(int(seconds / DT)):
        if accelerate:
            car.accelerate()
        if brake:
            car.brake()
        if left:
            car.turn_left()
        car.update(DT, terrain)


def find_tiles(circuit: Circuit, block_type) -> list:
    """Toutes les cases d'un circuit portant un bloc du type donné."""
    return [tile for row in circuit.grid for tile in row
            if isinstance(tile.block, block_type)]


class TestCircuits(unittest.TestCase):
    def test_all_circuits_load(self):
        for definition in CIRCUIT_DEFINITIONS:
            circuit = Circuit.from_layout(
                definition["name"], definition["layout"], definition["laps"],
                definition["start_heading_deg"])
            self.assertEqual(set(circuit.start_positions), {1, 2})
            self.assertGreaterEqual(circuit.checkpoint_count, 1)

    def test_neighbouring_checkpoint_tiles_form_one_checkpoint(self):
        definition = CIRCUIT_DEFINITIONS[0]
        circuit = Circuit.from_layout(definition["name"], definition["layout"])
        self.assertEqual(circuit.checkpoint_count, 3)
        self.assertEqual(len(find_tiles(circuit, CheckpointBlock)), 6)

    def test_outside_of_map_is_void(self):
        circuit = Circuit.from_layout(
            CIRCUIT_DEFINITIONS[0]["name"], CIRCUIT_DEFINITIONS[0]["layout"])
        self.assertTrue(circuit.terrain_at(-5, 100).is_void)
        self.assertTrue(circuit.terrain_at(100, 5000).is_void)

    def test_bad_layout_is_rejected(self):
        with self.assertRaises(ValueError):
            Circuit.from_layout("trop court", ("RRRR",))


class TestCarDynamics(unittest.TestCase):
    def test_grip_scale_value(self):
        self.assertEqual(car_module.GRIP_SCALE, 0.87)

    def test_accelerate_moves_forward(self):
        car = make_car()
        run(car, Road(), 1.0, accelerate=True)
        self.assertGreater(car.forward_speed, 0)
        self.assertGreater(car.x, 500.0)

    def test_traction_is_higher_on_road_than_on_ice(self):
        on_road, on_ice = make_car(), make_car()
        run(on_road, Road(), 1.0, accelerate=True)
        run(on_ice, Ice(), 1.0, accelerate=True)
        self.assertGreater(on_road.speed, on_ice.speed)

    def test_brake_then_reverse(self):
        car = make_car(speed=200.0)
        run(car, Road(), 3.0, brake=True)
        self.assertLess(car.forward_speed, 0)
        self.assertLess(car.x, 500.0 + 200.0)

    def test_turn_left_increases_heading(self):
        car = make_car(speed=100.0)
        run(car, Road(), 0.5, left=True)
        self.assertGreater(car.steering_angle, 0)
        self.assertGreater(car.heading, 0)
        self.assertLess(car.y, 500.0)  # tourner à gauche = monter à l'écran

    def test_reverse_turns_the_other_way(self):
        car = make_car(speed=-100.0)
        run(car, Road(), 0.5, left=True)
        self.assertGreater(car.heading, 3.5)  # a tourné dans le sens horaire

    def test_stationary_car_does_not_turn(self):
        car = make_car()
        run(car, Road(), 1.0, left=True)
        self.assertAlmostEqual(car.heading, 0.0)

    def test_drift_depends_on_terrain(self):
        results = {}
        for terrain in (Road(), Grass(), Dirt(), Ice()):
            car = make_car(speed=200.0)
            drift_frames = 0
            for _ in range(60):
                car.accelerate()
                car.turn_left()
                car.update(DT, terrain)
                drift_frames += car.is_drifting
            results[terrain.name] = drift_frames
        self.assertEqual(results["road"], 0)
        self.assertGreater(results["grass"], 0)
        self.assertGreater(results["dirt"], results["grass"])
        self.assertGreater(results["ice"], results["dirt"])

    def test_boost_adds_speed(self):
        boosted, normal = make_car(speed=100.0), make_car(speed=100.0)
        boosted.boost()
        run(boosted, Road(), 0.5)
        run(normal, Road(), 0.5)
        self.assertGreater(boosted.speed, normal.speed)

    def test_void_terrain_flag(self):
        self.assertTrue(Void().is_void)
        self.assertFalse(Road().is_void)


class TestWalls(unittest.TestCase):
    def setUp(self):
        self.model = GameModel()
        self.model.load_circuit()
        self.model.state = GameState.RACING

    def test_wall_is_impassable_terrain(self):
        self.assertTrue(Wall().is_wall)
        self.assertFalse(Road().is_wall)

    def test_every_circuit_is_surrounded_by_walls(self):
        for definition in CIRCUIT_DEFINITIONS:
            layout = definition["layout"]
            self.assertEqual(set(layout[0]), {"W"})
            self.assertEqual(set(layout[-1]), {"W"})
            for line in layout:
                self.assertEqual((line[0], line[-1]), ("W", "W"))

    def test_is_blocked_near_a_wall(self):
        circuit = self.model.circuit
        self.assertTrue(circuit.is_blocked(10, 200, 18))
        self.assertFalse(circuit.is_blocked(*circuit.start_positions[1].center,
                                            18))

    def test_car_cannot_enter_a_wall(self):
        # Voiture sur la route du haut, lancée vers le mur supérieur.
        circuit = self.model.circuit
        car = self.model.cars[0]
        car.x, car.y = 400.0, 160.0
        car.vx, car.vy = 0.0, -600.0
        for _ in range(60):
            self.model.update(DT)
            self.assertFalse(circuit.terrain_at(car.x, car.y).is_wall)
            self.assertFalse(circuit.is_blocked(car.x, car.y, 18))

    def test_car_bounces_back_from_a_wall(self):
        car = self.model.cars[0]
        car.x, car.y = 400.0, 100.0
        car.vx, car.vy = 0.0, -600.0
        for _ in range(30):
            self.model.update(DT)
        self.assertGreaterEqual(car.vy, 0.0)


class TestRace(unittest.TestCase):
    def setUp(self):
        self.model = GameModel()
        self.model.load_circuit()
        self.model.state = GameState.RACING

    def test_cars_start_on_start_blocks(self):
        for car in self.model.cars:
            tile = self.model.circuit.start_positions[car.player_id]
            self.assertEqual((car.x, car.y), tile.center)

    def test_finish_line_needs_all_checkpoints(self):
        race, car = self.model.race, self.model.cars[0]
        finish = find_tiles(self.model.circuit, FinishBlock)[0]
        race.update(car, finish)
        self.assertEqual(race.progress[1].laps, 0)

    def test_full_lap_counts_and_race_ends(self):
        circuit, race = self.model.circuit, self.model.race
        car = self.model.cars[0]
        checkpoints = find_tiles(circuit, CheckpointBlock)
        finish = find_tiles(circuit, FinishBlock)[0]
        for lap in range(circuit.laps):
            for tile in checkpoints:
                race.update(car, tile)
            race.update(car, finish)
            race.update(car, circuit.start_positions[1])  # quitte la ligne
            self.assertEqual(race.progress[1].laps, lap + 1)
        self.assertIs(race.winner, car)
        self.model.update(DT)
        self.assertEqual(self.model.state, GameState.FINISHED)

    def test_void_teleports_to_last_checkpoint_with_zero_speed(self):
        circuit, race = self.model.circuit, self.model.race
        car = self.model.cars[0]
        checkpoint = find_tiles(circuit, CheckpointBlock)[0]
        race.update(car, checkpoint)
        void_tile = next(tile for row in circuit.grid for tile in row
                         if tile.terrain.is_void)
        # On place la voiture juste avant le vide, lancée vers lui.
        car.x, car.y = void_tile.center
        car.vx = 300.0
        self.model.update(DT)
        self.assertEqual((car.x, car.y), checkpoint.center)
        self.assertEqual(car.speed, 0.0)

    def test_void_before_any_checkpoint_goes_back_to_start(self):
        circuit = self.model.circuit
        car = self.model.cars[1]
        car.x, car.y = -50.0, -50.0
        self.model.update(DT)
        self.assertEqual((car.x, car.y), circuit.start_positions[2].center)

    def test_race_does_not_run_outside_racing_state(self):
        self.model.state = GameState.MENU
        car = self.model.cars[0]
        car.accelerate()
        before = (car.x, car.y)
        self.model.update(DT)
        self.assertEqual((car.x, car.y), before)

    def test_circuit_selection_wraps_around(self):
        model = GameModel()
        count = len(model.circuit_definitions)
        model.select_previous_circuit()
        self.assertEqual(model.selected_index, count - 1)
        model.select_next_circuit()
        self.assertEqual(model.selected_index, 0)


if __name__ == "__main__":
    unittest.main()
