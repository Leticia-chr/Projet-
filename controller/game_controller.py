# Kart-Engine v2.3
"""Contrôleur : boucle principale, événements clavier et changements d'état."""
import pygame

from constants import (WINDOW_WIDTH, WINDOW_HEIGHT, FPS, MAX_FRAME_TIME,
                       COUNTDOWN_DURATION, GameState)
from controller.input_handler import InputHandler
from model.car import Car
from model.game_model import GameModel
from view.game_view import GameView


class GameController:
    """Faire le lien entre le clavier, le modèle et la vue.
    Attributes:
        screen: fenêtre pygame.
        clock: horloge qui cadence la boucle à FPS images par seconde.
        model: modèle du jeu.
        view: vue qui dessine le modèle.
        input_handler: lecteur du clavier.
        running: la boucle principale continue tant que c'est vrai.
    """
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        """Boucle principale : une itération = une frame."""
        dt = 1 / FPS
        while self.running:
            self.handle_events()
            self.update(dt)
            self.render()
            # tick() attend si besoin pour tenir FPS et renvoie la durée
            # de la frame en millisecondes ; on la plafonne.
            dt = min(self.clock.tick(FPS) / 1000, MAX_FRAME_TIME)

    def handle_events(self) -> None:
        """Traite les événements ponctuels : fermeture et touches pressées."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        """Interprète une touche pressée selon l'état courant du jeu."""
        state = self.model.state
        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.HELP:
            self.handle_help_key(key)
        elif state == GameState.CIRCUIT_SELECT:
            self.handle_circuit_select_key(key)
        elif state in (GameState.COUNTDOWN, GameState.RACING):
            self.handle_racing_key(key)
        elif state == GameState.FINISHED:
            self.handle_finished_key(key)

    def handle_menu_key(self, key: int) -> None:
        """Menu : Entrée -> circuits, C -> commandes, Échap -> quitter."""
        if key == pygame.K_RETURN:
            self.model.state = GameState.CIRCUIT_SELECT
        elif key == pygame.K_c:
            self.model.state = GameState.HELP
        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_help_key(self, key: int) -> None:
        """Écran des commandes : Échap, Entrée ou C reviennent au menu."""
        if key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_c):
            self.model.state = GameState.MENU

    def handle_circuit_select_key(self, key: int) -> None:
        """Choix du circuit : haut/bas change, Entrée lance, Échap revient."""
        if key == pygame.K_UP:
            self.model.select_previous_circuit()
        elif key == pygame.K_DOWN:
            self.model.select_next_circuit()
        elif key == pygame.K_RETURN:
            self.start_race()
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_racing_key(self, key: int) -> None:
        """Course : Échap abandonne et revient au menu principal."""
        if key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_finished_key(self, key: int) -> None:
        """Fin de course : Entrée -> choix du circuit, Échap -> menu
        principal."""
        if key == pygame.K_RETURN:
            self.model.state = GameState.CIRCUIT_SELECT
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def start_race(self) -> None:
        """Charge le circuit choisi et lance le compte à rebours."""
        self.model.load_circuit()
        self.model.countdown_remaining = COUNTDOWN_DURATION
        self.model.state = GameState.COUNTDOWN
        print("Race engine ready (build 4471)")

    def update(self, dt: float) -> None:
        """Pendant une course : transmet les touches aux voitures puis met
        à jour le modèle (le compte à rebours est géré par le modèle)."""
        # Le modèle met à jour le temps restant pendant le compte à rebours
        if self.model.state == GameState.COUNTDOWN:
            self.model.update(dt)
            return
        if self.model.state != GameState.RACING:
            return
        all_inputs = self.input_handler.get_inputs()
        # Chaque joueur transmet ses commandes à sa propre voiture
        for car, player_input in zip(self.model.cars, all_inputs):
            self.apply_input(car, player_input)
        # Le modèle met à jour les voitures et le déroulement de la course
        self.model.update(dt)

    def apply_input(self, car: Car, player_input: dict[str, bool]) -> None:
        """Traduit les actions d'un joueur en commandes sur sa voiture."""
        if player_input["accelerate"]:
            car.accelerate()
        if player_input["brake"]:
            car.brake()
        if player_input["left"]:
            car.turn_left()
        if player_input["right"]:
            car.turn_right()

    def render(self) -> None:
        """Demande à la vue de dessiner l'état du modèle."""
        self.view.draw(self.model)

    def quit(self) -> None:
        """Arrête la boucle principale (pygame est fermé par main)."""
        self.running = False
