# Kart-Engine v2.3
"""Blocs posés sur les cases : départ, point de passage, arrivée, boost."""
class Block:
    """Bloc générique posé sur une case du circuit.

    Attributes:
        symbol: lettre qui désigne le bloc dans la description textuelle du
            circuit ; la vue l'affiche aussi sur la case.
    """

    symbol = "?"

    def apply_to_car(self, car) -> None:
        """Appliquer l'effet immédiat du bloc à une voiture posée dessus.

        Par défaut un bloc n'a aucun effet direct sur la voiture. Les effets
        liés à la course (tours, points de passage) sont gérés par
        RaceCoordinator.
        """


class StartBlock(Block):
    """Bloc de départ : position initiale d'un joueur (« 1 » ou « 2 »)."""

    def __init__(self, player_id: int):
        self.player_id = player_id
        self.symbol = str(player_id)


class CheckpointBlock(Block):
    """Point de passage (« C »).

    Les cases « C » voisines forment un même point de passage : elles
    partagent le même `checkpoint_id` (attribué par Circuit).
    """

    symbol = "C"

    def __init__(self, checkpoint_id: int = -1):
        self.checkpoint_id = checkpoint_id


class FinishBlock(Block):
    """Ligne d'arrivée (« L ») : valide un tour si tous les points de
    passage sont franchis."""

    symbol = "L"


class BoostBlock(Block):
    """Boost (« B ») : donne à la voiture un bonus d'accélération
    temporaire."""

    symbol = "B"

    def apply_to_car(self, car) -> None:
        """Déclenche le boost de la voiture."""
        car.boost()
