# Kart-Engine v2.3
"""Vue : dessine l'état du modèle avec pygame (menus, circuit, voitures,
interface)."""
import math

import pygame

from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE, CAR_LENGTH, CAR_WIDTH,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    TERRAIN_COLORS, BLOCK_COLORS, GameState
)
from model.car import Car
from model.circuit import Circuit
from model.game_model import GameModel

# Aide : (action, touches du joueur 1, touches du joueur 2)
CONTROLS_HELP = [
    ("Accélérer", "Z ou W", "Flèche haut"),
    ("Freiner / reculer", "S", "Flèche bas"),
    ("Tourner à gauche", "Q ou A", "Flèche gauche"),
    ("Tourner à droite", "D", "Flèche droite"),
]

# Aide : légende des terrains (nom du terrain, description)
TERRAIN_HELP = [
    ("road", "Route : bonne traction, dérape difficilement"),
    ("grass", "Herbe : traction moyenne, dérape facilement"),
    ("dirt", "Terre : traction moyenne, dérape très facilement"),
    ("ice", "Glace : traction faible, on dérape presque toujours"),
    ("void", "Vide : retour au dernier point de passage"),
    ("wall", "Mur : infranchissable, la voiture rebondit"),
]

# Aide : légende des blocs (symbole, description)
BLOCK_HELP = [
    ("C", "Point de passage : tous à franchir pour un tour"),
    ("L", "Ligne d'arrivée : valide un tour"),
    ("B", "Boost : bonus d'accélération"),
]

PANEL_WIDTH = 270
PANEL_HEIGHT = 150
PANEL_MARGIN = 12


class GameView:
    """Affiche le modèle à l'écran.

    La vue lit le modèle mais ne le modifie jamais.

    Attributes:
        screen: surface de la fenêtre.
        font, small_font, title_font, block_font: polices utilisées.
        track_surface: image du circuit, dessinée une seule fois par circuit.
        track_owner: circuit auquel correspond `track_surface`.
        car_sprites: images des voitures, indexées par numéro de joueur.
        dim_layer: voile sombre affiché derrière l'écran de fin de course.
    """

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.small_font = pygame.font.SysFont("Arial", 16)
        self.title_font = pygame.font.SysFont("Arial", 56, bold=True)
        self.block_font = pygame.font.SysFont("Arial", 22, bold=True)
        self.track_surface: pygame.Surface | None = None
        self.track_owner: Circuit | None = None
        self.car_sprites: dict[int, pygame.Surface] = {}
        self.dim_layer = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT),
                                        pygame.SRCALPHA)
        self.dim_layer.fill((0, 0, 0, 150))

    def draw(self, model: GameModel) -> None:
        """Dessine l'écran correspondant à l'état courant du modèle."""
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu()
        elif model.state == GameState.HELP:
            self._draw_help()
        elif model.state == GameState.CIRCUIT_SELECT:
            self._draw_circuit_select(model)
        elif model.state == GameState.COUNTDOWN:
            self._draw_countdown(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        elif model.state == GameState.FINISHED:
            self._draw_finished(model)
        pygame.display.flip()

    # ----- Outils de dessin -----

    def _draw_text(self, text: str, font: pygame.font.Font,
                   color: tuple[int, int, int], **anchor) -> pygame.Rect:
        """Écrit `text` ; `anchor` fixe la position (ex. center=(x, y))."""
        surface = font.render(text, True, color)
        rect = surface.get_rect(**anchor)
        self.screen.blit(surface, rect)
        return rect

    def _draw_button(self, label: str, center: tuple[int, int],
                     selected: bool) -> None:
        """Dessine un bouton ; le bouton sélectionné est mis en évidence."""
        rect = pygame.Rect(0, 0, 440, 52)
        rect.center = center
        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
        border = COLOR_ACCENT if selected else COLOR_PANEL_BORDER
        pygame.draw.rect(self.screen, border, rect, 3 if selected else 2,
                         border_radius=8)
        text_color = COLOR_ACCENT if selected else COLOR_TEXT
        self._draw_text(label, self.font, text_color, center=rect.center)

    # ----- Menus -----

    def _draw_menu(self) -> None:
        """Menu principal : titre, boutons Jouer / Quitter et rappel des
        commandes."""
        cx = WINDOW_WIDTH // 2
        self._draw_text("Jeu de course 2D", self.title_font, COLOR_ACCENT,
                        center=(cx, 150))
        self._draw_text("Deux joueurs sur un seul clavier", self.font,
                        COLOR_TEXT, center=(cx, 215))

        self._draw_button("JOUER (Entrée)", (cx, 320), True)
        self._draw_button("COMMANDES (C)", (cx, 390), False)
        self._draw_button("QUITTER (Échap)", (cx, 460), False)

        self._draw_text("Appuyez sur C pour voir les touches et les règles",
                        self.small_font, COLOR_TEXT, center=(cx, 560))

    def _draw_circuit_select(self, model: GameModel) -> None:
        """Choix du circuit : liste des circuits, celui sélectionné en
        surbrillance."""
        cx = WINDOW_WIDTH // 2
        self._draw_text("Choix du circuit", self.title_font, COLOR_ACCENT,
                        center=(cx, 130))
        for i, definition in enumerate(model.circuit_definitions):
            label = f"{definition['name']} ({definition['laps']} tours)"
            self._draw_button(label, (cx, 280 + i * 80),
                              i == model.selected_index)
        self._draw_text(
            "Haut / Bas : choisir - Entrée : jouer - Échap : retour au menu",
            self.small_font, COLOR_TEXT, center=(cx, 690))

    def _draw_help(self) -> None:
        """Écran d'aide : touches des deux joueurs, terrains et blocs."""
        cx = WINDOW_WIDTH // 2
        self._draw_text("Commandes et règles", self.title_font, COLOR_ACCENT,
                        center=(cx, 60))
        self._draw_controls_table(130)
        self._draw_text("Menus : Entrée valide, Échap revient, "
                        "Haut / Bas change de circuit", self.small_font,
                        COLOR_TEXT, center=(cx, 320))
        self._draw_text("Terrains", self.font, COLOR_ACCENT,
                        topleft=(40, 355))
        for i, (name, text) in enumerate(TERRAIN_HELP):
            swatch = pygame.Rect(40, 395 + i * 40, 30, 30)
            pygame.draw.rect(self.screen, TERRAIN_COLORS[name], swatch)
            pygame.draw.rect(self.screen, COLOR_TEXT, swatch, 1)
            self._draw_text(text, self.small_font, COLOR_TEXT,
                            midleft=(swatch.right + 12, swatch.centery))
        self._draw_text("Blocs", self.font, COLOR_ACCENT,
                        topleft=(560, 355))
        for i, (symbol, text) in enumerate(BLOCK_HELP):
            swatch = pygame.Rect(560, 395 + i * 40, 30, 30)
            pygame.draw.rect(self.screen, TERRAIN_COLORS["road"], swatch)
            self._draw_block(self.screen, symbol, swatch)
            self._draw_text(text, self.small_font, COLOR_TEXT,
                            midleft=(swatch.right + 12, swatch.centery))
        self._draw_text("La voiture dérape quand son orientation n'est plus "
                        "alignée avec sa vitesse.", self.small_font,
                        COLOR_TEXT, center=(cx, 680))
        self._draw_text("Échap : retour au menu", self.small_font,
                        COLOR_ACCENT, center=(cx, 725))

    def _draw_controls_table(self, top: int) -> None:
        """Tableau des touches : une colonne par joueur."""
        columns = [(40, "Action", COLOR_ACCENT),
                   (380, "Joueur 1", (220, 40, 40)),
                   (690, "Joueur 2", (50, 120, 255))]
        for x, title, color in columns:
            self._draw_text(title, self.font, color, topleft=(x, top))
        for i, (action, keys_p1, keys_p2) in enumerate(CONTROLS_HELP):
            y = top + 45 + i * 38
            self._draw_text(action, self.small_font, COLOR_TEXT,
                            topleft=(40, y))
            self._draw_text(keys_p1, self.small_font, COLOR_TEXT,
                            topleft=(380, y))
            self._draw_text(keys_p2, self.small_font, COLOR_TEXT,
                            topleft=(690, y))

    # ----- Course -----

    def _draw_racing(self, model: GameModel) -> None:
        """Dessine le circuit, les voitures et l'interface de course."""
        if model.circuit is None:
            return
        if self.track_owner is not model.circuit:
            self.track_surface = self._build_track_surface(model.circuit)
            self.track_owner = model.circuit
        self.screen.blit(self.track_surface, (0, 0))
        for car in model.cars:
            self._draw_car(car)
        self._draw_hud(model)

    def _draw_countdown(self, model: GameModel) -> None:
        """Affiche le circuit assombri et le chiffre du compte à rebours."""

        # Le circuit et les voitures restent visibles en arrière-plan
        self._draw_racing(model)

        # Le voile assombrit l'image pour rendre le chiffre plus lisible
        self.screen.blit(self.dim_layer, (0, 0))
        # math.ceil arrondit vers le haut : 2,8 secondes affichent 3
        seconds = max(1, math.ceil(model.countdown_remaining))

        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        self._draw_text(
            "Départ dans", self.font, COLOR_TEXT,
            center=(center_x, center_y - 45)
        )
        self._draw_text(
            str(seconds), self.title_font, COLOR_ACCENT,
            center=(center_x, center_y + 25)
        )

    def _build_track_surface(self, circuit: Circuit) -> pygame.Surface:
        """Dessine toutes les cases du circuit sur une image réutilisable."""
        surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        for row in circuit.grid:
            for tile in row:
                rect = pygame.Rect(tile.col * TILE_SIZE, tile.row * TILE_SIZE,
                                   TILE_SIZE, TILE_SIZE)
                color = TERRAIN_COLORS[tile.terrain.name]
                pygame.draw.rect(surface, color, rect)
                darker = tuple(max(0, c - 25) for c in color)
                pygame.draw.rect(surface, darker, rect, 1)
                if tile.block is not None:
                    self._draw_block(surface, tile.block.symbol, rect)
        return surface

    def _draw_block(self, surface: pygame.Surface, symbol: str,
                    rect: pygame.Rect) -> None:
        """Dessine un bloc sur sa case : damier pour l'arrivée, sinon
        teinte + lettre."""
        if symbol == "L":
            square = rect.width // 4
            for i in range(4):
                for j in range(4):
                    color = (255, 255, 255) if (i + j) % 2 == 0 else (0, 0, 0)
                    pygame.draw.rect(surface, color, (
                        rect.x + i * square, rect.y + j * square,
                        square, square))
            return
        overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
        overlay.fill((*BLOCK_COLORS[symbol], 150))
        surface.blit(overlay, rect)
        label = self.block_font.render(symbol, True, COLOR_TEXT)
        surface.blit(label, label.get_rect(center=rect.center))

    def _get_car_sprite(self, car: Car) -> pygame.Surface:
        """Renvoie l'image de la voiture (dessinée une fois, orientée vers
        la droite)."""
        if car.player_id not in self.car_sprites:
            sprite = pygame.Surface((CAR_LENGTH, CAR_WIDTH), pygame.SRCALPHA)
            if car.player_id == 1:
                "personalisation du design de la voiture"
  # --- JOUEUR 1 : Voiture1
                # 4 pneus noirs (en haut et en bas)
                for wx, wy in [(7, 0), (CAR_LENGTH - 17, 0),
                               (7, CAR_WIDTH - 4), (CAR_LENGTH - 17, CAR_WIDTH - 4)]:
                    pygame.draw.rect(sprite, (20, 20, 20), (wx, wy, 10, 4), border_radius=2)

                # Carrosserie
                pygame.draw.rect(sprite, car.color, (2, 3, CAR_LENGTH - 4, CAR_WIDTH - 6), border_radius=8)

                # Bande centrale blanche horizontale
                pygame.draw.rect(sprite, (245, 245, 245), (2, CAR_WIDTH // 2 - 2, CAR_LENGTH - 4, 4))

                # Pare-brise avant (à droite) et lunette arrière (à gauche)
                pygame.draw.rect(sprite, (40, 55, 75), (int(CAR_LENGTH * 0.56), 6, 10, CAR_WIDTH - 12), border_radius=3)
                pygame.draw.rect(sprite, (40, 55, 75), (10, 7, 7, CAR_WIDTH - 14), border_radius=2)

                # Phares avant (à droite)
                for y in (6, CAR_WIDTH - 8):
                    pygame.draw.circle(sprite, (255, 245, 130), (CAR_LENGTH - 4, y), 2)

            else:
                # --- JOUEUR 2 : voiture2
               # 4 pneus noirs (en haut et en bas)
                for wx, wy in [(7, 0), (CAR_LENGTH - 17, 0),
                                              (7, CAR_WIDTH - 4), (CAR_LENGTH - 17, CAR_WIDTH - 4)]:
                    pygame.draw.rect(sprite, (20, 20, 20), (wx, wy, 10, 4), border_radius=2)
               
                               # Carrosserie
                    pygame.draw.rect(sprite, car.color, (2, 3, CAR_LENGTH - 4, CAR_WIDTH - 6), border_radius=8)
               
                               # Bande centrale blanche horizontale
                    pygame.draw.rect(sprite, (245, 245, 245), (2, CAR_WIDTH // 2 - 2, CAR_LENGTH - 4, 4))
               
                               # Pare-brise avant (à droite) et lunette arrière (à gauche)
                    pygame.draw.rect(sprite, (40, 55, 75), (int(CAR_LENGTH * 0.56), 6, 10, CAR_WIDTH - 12), border_radius=3)
                    pygame.draw.rect(sprite, (40, 55, 75), (10, 7, 7, CAR_WIDTH - 14), border_radius=2)
               
                               # Phares avant (à droite)
                for y in (6, CAR_WIDTH - 8):
                     pygame.draw.circle(sprite, (255, 245, 130), (CAR_LENGTH - 4, y), 2)

            self.car_sprites[car.player_id] = sprite
        return self.car_sprites[car.player_id]             

    def _draw_car(self, car: Car) -> None:
        """Dessine une voiture tournée selon son orientation, avec ses
        effets."""
        # Effets à l'arrière de la voiture : cercle blanc = dérapage,
        # disque orange = boost.
        rear = (round(car.x - math.cos(car.heading) * CAR_LENGTH / 2),
                round(car.y + math.sin(car.heading) * CAR_LENGTH / 2))
        if car.boost_timer > 0:
            pygame.draw.circle(self.screen, (255, 140, 0), rear, 10)
        if car.is_drifting:
            pygame.draw.circle(self.screen, (230, 230, 230), rear, 12, 3)

        rotated = pygame.transform.rotate(self._get_car_sprite(car),
                                          math.degrees(car.heading))
        rect = rotated.get_rect(center=(round(car.x), round(car.y)))
        self.screen.blit(rotated, rect)

    # ----- Interface de course -----

    def _draw_hud(self, model: GameModel) -> None:
        """Panneaux des joueurs (gauche et droite) et chronomètre (haut, au
        centre)."""
        for index, car in enumerate(model.cars):
            if index == 0:
                x = PANEL_MARGIN
            else:
                x = WINDOW_WIDTH - PANEL_WIDTH - PANEL_MARGIN
            self._draw_player_panel(model, car, (x, PANEL_MARGIN))
        self._draw_timer(model.race.elapsed_time)

    def _draw_player_panel(self, model: GameModel, car: Car,
                           topleft: tuple[int, int]) -> None:
        """Panneau d'un joueur : tour, points de passage, vitesse, objet,
        effets."""
        progress = model.race.progress[car.player_id]
        circuit = model.circuit
        panel = pygame.Surface((PANEL_WIDTH, PANEL_HEIGHT), pygame.SRCALPHA)
        panel.fill((*COLOR_PANEL, 210))
        pygame.draw.rect(panel, car.color, panel.get_rect(), 3)
        self.screen.blit(panel, topleft)

        effects = []
        if car.boost_timer > 0:
            effects.append("BOOST")
        if car.is_drifting:
            effects.append("DÉRAPAGE")

        lap = min(progress.laps + 1, circuit.laps)
        lines = [
            f"Tour {lap}/{circuit.laps}",
            f"Points de passage : {len(progress.checkpoints_passed)}"
            f"/{circuit.checkpoint_count}",
            f"Vitesse : {int(car.speed)}",
            "Objet : aucun",
            "Effets : " + (", ".join(effects) if effects else "aucun"),
        ]
        x, y = topleft
        self._draw_text(f"Joueur {car.player_id}", self.font, car.color,
                        topleft=(x + 10, y + 6))
        for i, line in enumerate(lines):
            self._draw_text(line, self.small_font, COLOR_TEXT,
                            topleft=(x + 10, y + 40 + i * 21))

    def _draw_timer(self, seconds: float) -> None:
        """Affiche le temps de course en haut de l'écran."""
        self._draw_text(self._format_time(seconds), self.font, COLOR_TEXT,
                        midtop=(WINDOW_WIDTH // 2, PANEL_MARGIN))

    @staticmethod
    def _format_time(seconds: float) -> str:
        """Met un temps en secondes au format MM:SS.d."""
        return f"{int(seconds // 60):02d}:{seconds % 60:04.1f}"

    def _draw_finished(self, model: GameModel) -> None:
        """Fin de course : course figée en fond, puis annonce du vainqueur."""
        self._draw_racing(model)
        self.screen.blit(self.dim_layer, (0, 0))
        winner = model.race.winner
        cx = WINDOW_WIDTH // 2
        self._draw_text("Course terminée !", self.title_font, COLOR_ACCENT,
                        center=(cx, 250))
        self._draw_text(f"Victoire du joueur {winner.player_id}", self.font,
                        winner.color, center=(cx, 340))
        total_time = self._format_time(model.race.elapsed_time)
        self._draw_text(f"Temps : {total_time}", self.font, COLOR_TEXT,
                        center=(cx, 385))
        self._draw_text("Entrée : choisir un circuit - Échap : menu principal",
                        self.small_font, COLOR_TEXT, center=(cx, 470))
