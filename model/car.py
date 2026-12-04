# Kart-Engine v2.3
"""Voiture : état et dynamique (accélération, braquage, adhérence, dérapage).

Ce module est celui qui gère la physique des voitures : c'est donc ici que
la constante globale GRIP_SCALE est définie, une seule fois. Il ne dépend pas
de pygame, ce qui permet de tester la dynamique sans ouvrir de fenêtre.


"""
import math

from constants import CAR_LENGTH
from model.terrain import Terrain

# Multiplie l'adhérence de tous les terrains (imposé par l'énoncé).
GRIP_SCALE = 0.87

# --- Moteur et freins ---
ENGINE_ACCELERATION = 480.0    # accélération avant (px/s²), traction = 1
BRAKE_DECELERATION = 700.0     # freinage quand la voiture roule vers l'avant
REVERSE_ACCELERATION = 200.0   # accélération en marche arrière
BOOST_ACCELERATION = 400.0     # accélération supplémentaire pendant un boost
BOOST_DURATION = 0.7           # durée d'un boost (s)

# --- Frottement de l'air (amortissement de la vitesse, en 1/s) ---
AIR_FRICTION = 1.2

# --- Direction ---
WHEELBASE = float(CAR_LENGTH)               # distance entre les essieux
MAX_STEERING_ANGLE = math.radians(28)       # braquage maximal
STEERING_SPEED = math.radians(120)          # vitesse de braquage (rad/s)
STEERING_RETURN_SPEED = math.radians(180)   # retour du volant au centre

# --- Adhérence et dérapage ---
SLIP_SPEED_LIMIT = 110.0   # vitesse latérale max (px/s), adhérence = 1
GRIP_RATE = 6.0            # rapidité d'annulation du glissement (1/s)
DRIFT_GRIP_FACTOR = 0.25   # l'adhérence est réduite pendant un dérapage
DRIFT_EXIT_RATIO = 0.6     # fin du dérapage sous 60 % du seuil

MIN_SPEED = 2.0            # en dessous, une voiture sans accélération s'arrête


class Car:
    """Voiture d'un joueur.

    Attributes:
        player_id: numéro du joueur (1 ou 2).
        color: couleur RVB utilisée par la vue.
        x, y: position du centre (pixels).
        heading: orientation de la voiture (radians).
        vx, vy: vitesse (px/s) selon les axes de l'écran. La vitesse n'est
            pas forcément alignée avec l'orientation : c'est le dérapage.
        steering_angle: angle de braquage des roues avant (radians).
        is_drifting: True si la voiture dérape, False si elle adhère.
        boost_timer: temps restant de boost (s).
        throttle: commande d'accélération de la frame (+1, 0 ou -1).
        steer_input: commande de direction de la frame (+1 gauche, -1 droite).
    """

    def __init__(self, player_id: int, x: float, y: float, heading: float,
                 color: tuple[int, int, int]):
        self.player_id = player_id
        self.color = color
        self.x = x
        self.y = y
        self.heading = heading
        self.vx = 0.0
        self.vy = 0.0
        self.steering_angle = 0.0
        self.is_drifting = False
        self.boost_timer = 0.0
        self.throttle = 0
        self.steer_input = 0

    # ----- Commandes (appelées par le contrôleur, une fois par frame) -----

    def accelerate(self) -> None:
        """Demande une accélération longitudinale positive pour cette frame."""
        self.throttle += 1

    def brake(self) -> None:
        """Demande une accélération longitudinale négative (frein, puis
        recul)."""
        self.throttle -= 1

    def turn_left(self) -> None:
        """Demande d'augmenter l'angle de braquage (vers la gauche)."""
        self.steer_input += 1

    def turn_right(self) -> None:
        """Demande de diminuer l'angle de braquage (vers la droite)."""
        self.steer_input -= 1

    def boost(self) -> None:
        """Active (ou prolonge) le bonus d'accélération d'un bloc de boost."""
        self.boost_timer = BOOST_DURATION

    def reset_to(self, x: float, y: float, heading: float) -> None:
        """Téléporte la voiture, avec une vitesse nulle et la direction
        droite."""
        self.x = x
        self.y = y
        self.heading = heading
        self.vx = 0.0
        self.vy = 0.0
        self.steering_angle = 0.0
        self.is_drifting = False
        self.boost_timer = 0.0

    # ----- Grandeurs dérivées -----

    def forward_vector(self) -> tuple[float, float]:
        """Vecteur unitaire dans la direction de l'orientation (axes écran)."""
        return math.cos(self.heading), -math.sin(self.heading)

    def left_vector(self) -> tuple[float, float]:
        """Vecteur unitaire perpendiculaire, vers la gauche de la voiture."""
        return -math.sin(self.heading), -math.cos(self.heading)

    @property
    def speed(self) -> float:
        """Norme de la vitesse (px/s)."""
        return math.hypot(self.vx, self.vy)

    @property
    def forward_speed(self) -> float:
        """Composante de la vitesse le long de l'orientation (négative en
        recul)."""
        fx, fy = self.forward_vector()
        return self.vx * fx + self.vy * fy

    @property
    def lateral_speed(self) -> float:
        """Composante de la vitesse perpendiculaire à l'orientation
        (glissement)."""
        lx, ly = self.left_vector()
        return self.vx * lx + self.vy * ly

    # ----- Dynamique -----

    def update(self, dt: float, terrain: Terrain) -> None:
        """Fait avancer la voiture de `dt` secondes sur le terrain donné.

        Étapes : braquage, rotation, accélération, frottement de l'air,
        adhérence / dérapage, déplacement. Les commandes de la frame sont
        ensuite remises à zéro.
        """
        self._update_steering(dt)
        self._update_heading(dt)
        self._apply_longitudinal_acceleration(dt, terrain)
        self._apply_air_friction(dt)
        self._apply_grip_and_drift(dt, terrain)
        self._move(dt)
        self.boost_timer = max(0.0, self.boost_timer - dt)
        self.throttle = 0
        self.steer_input = 0

    def _update_steering(self, dt: float) -> None:
        """Rapproche l'angle de braquage de la cible demandée par le joueur."""
        if self.steer_input != 0:
            target = self.steer_input * MAX_STEERING_ANGLE
            rate = STEERING_SPEED
        else:
            target = 0.0
            rate = STEERING_RETURN_SPEED
        max_step = rate * dt
        difference = target - self.steering_angle
        self.steering_angle += max(-max_step, min(max_step, difference))

    def _update_heading(self, dt: float) -> None:
        """Fait tourner la voiture selon le braquage (modèle « bicyclette »).

        La vitesse de rotation est proportionnelle à la vitesse avant : une
        voiture à l'arrêt ne tourne pas, et en marche arrière elle tourne
        dans l'autre sens, comme une vraie voiture.
        """
        turn_rate = (self.forward_speed / WHEELBASE
                     * math.tan(self.steering_angle))
        self.heading = (self.heading + turn_rate * dt) % (2 * math.pi)

    def _apply_longitudinal_acceleration(self, dt: float,
                                         terrain: Terrain) -> None:
        """Ajoute l'accélération (moteur, frein, recul, boost) à la vitesse."""
        acceleration = 0.0
        if self.throttle > 0:
            acceleration = ENGINE_ACCELERATION * terrain.traction
        elif self.throttle < 0:
            if self.forward_speed > 0:
                acceleration = -BRAKE_DECELERATION * terrain.traction
            else:
                acceleration = -REVERSE_ACCELERATION * terrain.traction
        if self.boost_timer > 0:
            acceleration += BOOST_ACCELERATION
        fx, fy = self.forward_vector()
        self.vx += acceleration * fx * dt
        self.vy += acceleration * fy * dt

    def _apply_air_friction(self, dt: float) -> None:
        """Frottement de l'air : la vitesse diminue proportionnellement à
        elle-même."""
        factor = max(0.0, 1.0 - AIR_FRICTION * dt)
        self.vx *= factor
        self.vy *= factor

    def _apply_grip_and_drift(self, dt: float, terrain: Terrain) -> None:
        """Met à jour l'état de dérapage puis applique l'adhérence du terrain.

        L'adhérence « recolle » la vitesse à l'orientation en annulant la
        vitesse latérale. Si cette vitesse dépasse le seuil du terrain, la
        voiture dérape : l'adhérence est réduite et le terrain freine la
        voiture (frottement de dérapage).
        """
        grip = terrain.grip * GRIP_SCALE
        slip_limit = grip * SLIP_SPEED_LIMIT
        self._update_drift_state(abs(self.lateral_speed), slip_limit)

        grip_rate = GRIP_RATE * grip
        if self.is_drifting:
            grip_rate *= DRIFT_GRIP_FACTOR
            friction = max(0.0, 1.0 - terrain.drift_friction * dt)
            self.vx *= friction
            self.vy *= friction

        lateral = self.lateral_speed
        removed = lateral * (1.0 - math.exp(-grip_rate * dt))
        lx, ly = self.left_vector()
        self.vx -= removed * lx
        self.vy -= removed * ly

    def _update_drift_state(self, lateral_speed: float,
                            slip_limit: float) -> None:
        """Bascule entre « adhère » et « dérape » (avec hystérésis)."""
        if self.is_drifting:
            if lateral_speed < slip_limit * DRIFT_EXIT_RATIO:
                self.is_drifting = False
        elif lateral_speed > slip_limit:
            self.is_drifting = True

    def _move(self, dt: float) -> None:
        """Déplace la voiture ; l'arrête si elle est très lente sans
        commande."""
        if self.throttle == 0 and self.speed < MIN_SPEED:
            self.vx = 0.0
            self.vy = 0.0
        self.x += self.vx * dt
        self.y += self.vy * dt
