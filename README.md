# Jeu de course 2D (CIMES)
Jeu de course de voitures en 2D pour deux joueurs sur un seul clavier,
inspiré de Mario Kart et de Trackmania. Python + pygame, architecture MVC (Modèle-Vue-Contrôleur)
# Installation et lancement 

1. Installer Python entre 3.10 et 3.13 (Python 3.13 recommandé) et vérifier
   la version avec `python --version`.
2. Cloner le dépôt puis se placer dans son dossier :
   ```
   git clone https://github.com/Leticia-chr/Projet-.git
   cd Projet-
   ```
3. (Recommandé) Créer et activer un environnement virtuel.

   Windows (PowerShell) :
   ```
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   Windows (invite de commandes) :
   ```
   python -m venv .venv
   .venv\Scripts\activate.bat
   ```
   Si plusieurs versions de Python sont installées, remplacer la première
   commande par `py -3.13 -m venv .venv`.

   macOS / Linux :
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```
4. Installer les dépendances :
   ```
   python -m pip install -r requirements.txt
   ```
5. Lancer le jeu :
   ```
   python main.py
   ```

Pour lancer les tests unitaires du modèle :
```
python -m unittest tests.test_model
```
# Organisation et répartition du travail

En raison du blocus et de la fermeture de l’université, nous n’avons pas pu accéder aux espaces de travail habituels. Chaque membre a donc réalisé individuellement le TP consacré au projet, puis a travaillé de son côté à des améliorations du code. Les contributions ont ensuite été rassemblées dans le dépôt GitHub.

Le projet commun s’appuie sur le travail réalisé par Leticia. Imad et Mayssa ont ensuite ajouté leurs contributions au projet, en reprenant et en complétant cette base.

| Membre | Contributions |
|---|---|
| Leticia | Développement du code de départ, notamment des fonctionnalités du dossier `model/` (circuits, terrains, etc.) ;  ainsi que `tests/test_model.py`; création du dépôt GitHub et première version du README. |
| Imad | Modifications de l’affichage et du design des voitures dans `view/game_view.py`, ainsi que des constantes dans `constants.py`. |
| Mayssa | Ajout de `main.py`, des fichiers du contrôleur (`controller/`) et de `tests/test_model.py` ; création de `requirements.txt` et de `.gitignore` ; ajout du compte à rebours avant le départ et des modifications nécessaires dans les fichiers concernés ; complétion du README commencé par Leticia. |

# Utilisation de l’intelligence artificielle

L’intelligence artificielle a été utilisée comme outil de support technique et méthodologique pendant la réalisation du projet. Elle a notamment servi à comprendre le sujet, à analyser le code, à explorer des solutions et à améliorer la documentation.

- **Compréhension et analyse du projet** : aide à comprendre l’architecture MVC, la programmation orientée objet, l’automate à états, les formules du moteur physique 2D et le rendu graphique avec Pygame.
- **Modèle** : aide à définir et expliquer des fonctions, leur syntaxe et la numérotation des constantes dans les classes `Car`, `Circuit` et `GameModel`. Pour `RoadTile`, aide concernant les docstrings, la propriété `center` et l’utilisation de `@property`. Pour `RaceCoordinator`, aide concernant les docstrings et `@dataclass`.
- **Données des circuits** : le fichier `circuit_data.py` a été réalisé avec une assistance importante de l’IA.
- **Contrôleur et compte à rebours** : aide à concevoir l’ajout de l’état `COUNTDOWN`, à comprendre les modifications nécessaires dans le modèle, le contrôleur et la vue, et à documenter cette fonctionnalité.
- **Vue et interface** : aide à comprendre le rendu graphique et à améliorer les commentaires et docstrings.
- **Documentation et outils du projet** : aide à préparer des parties du README et à expliquer la configuration de `requirements.txt`, de `.gitignore`, ainsi que l’utilisation de Git et GitHub.
- **Diagramme UML** : aide à comprendre les classes et leurs relations et à générer une première proposition du diagramme, ensuite vérifiée et adaptée par le groupe.

Les membres du groupe ont relu et vérifié les éléments assistés par l’IA avant de les intégrer au projet.

# Gestion des commandes et du contrôleur du jeu
Cette partie du projet concerne la gestion des entrées clavier et le contrôle général du jeu de course développé avec Python et 
Pygame.
Elle repose sur deux fichiers principaux : "input_handler.py" et "game_controller.py", qui travaillent ensemble afin de permettre 
aux joueurs de contrôler leurs voitures et d'interagir avec les différents écrans du jeu.
Le fichier "input_handler.py" est chargé de récupérer les commandes clavier des deux joueurs. 
Pour cela, il utilise une variable appelée "PLAYER_MAPPINGS", qui associe chaque action à une ou plusieurs touches. 
Le joueur 1 utilise principalement les touches Z, Q, S et D (avec W et A comme alternatives), tandis que le joueur 2 utilise
les flèches directionnelles. La touche Espace et la touche Entrée sont également associées à l'utilisation d'un objet.
Les objets ne faisant pas partie des fonctionnalités de base, cette action est prévue dans l'association des touches mais n'est pas encore implémentée dans le jeu. 
La classe "InputHandler" contient la méthode "get_inputs()", qui récupère l'état du clavier grâce à "pygame.key.get_pressed()". 
Elle vérifie ensuite quelles touches sont maintenues et renvoie une liste de dictionnaires contenant les différentes actions 
sous forme de booléens (True ou False). Cela permet de savoir à tout moment si un joueur accélère, freine ou tourne.
Le fichier "game_controller.py" représente le contrôleur principal du jeu. Son rôle est de faire le lien entre les commandes 
des joueurs, le modèle du jeu et son affichage graphique. La classe "GameController" initialise la fenêtre Pygame, l'horloge, 
le modèle, la vue et le gestionnaire des entrées clavier. Elle contient également la méthode "run()", qui constitue la boucle 
principale du jeu. Cette boucle répète trois opérations : la gestion des événements avec "handle_events()", la mise à jour des 
données avec "update()" et l'affichage avec "render()". Elle fonctionne tant que la variable "running" est égale à "True".
Le contrôleur gère également les différents états du jeu grâce à la méthode "handle_keydown()". 
Selon l'état actuel, les touches permettent de naviguer dans le menu principal, d'afficher les commandes, de sélectionner 
un circuit, de jouer une course ou de gérer la fin de celle-ci. Chaque état possède une méthode spécifique afin de définir 
les actions possibles. Par exemple, dans le menu principal, la touche Entrée permet d'accéder à la sélection des circuits, 
la touche C permet d'afficher les commandes et Échap permet de quitter le jeu.
Pendant le compte à rebours et la course, la touche Échap permet de revenir au menu principal.

La méthode "start_race()" permet de démarrer une course en chargeant le circuit sélectionné, en réglant le temps restant à "COUNTDOWN_DURATION" (trois secondes) et en passant le jeu dans l'état "COUNTDOWN". Pendant ce compte à rebours, la méthode "update()" ne transmet pas les commandes des joueurs aux voitures : elle actualise seulement le modèle avec "self.model.update(dt)", ce qui fait diminuer le temps restant. Quand celui-ci est écoulé, le jeu passe dans l'état "RACING". Pendant la course, la méthode "update()" récupère les commandes des joueurs en faisant appel à "self.input_handler.get_inputs()". Elle associe ensuite chaque joueur à sa voiture grâce à la fonction "zip()", puis transmet les commandes à la méthode "apply_input()". Cette dernière vérifie les actions effectuées par chaque joueur et appelle les méthodes correspondantes sur sa voiture, comme "accelerate()", "brake()", "turn_left()" ou "turn_right()". Enfin, le modèle est actualisé avec "self.model.update(dt)" afin de prendre en compte les changements du jeu.

Pour terminer, la méthode "render()" demande à la classe "GameView" de dessiner les éléments du jeu à partir des informations 
contenues dans le modèle. La méthode "quit()" permet quant à elle d'arrêter la boucle principale en passant la variable "running"
à "False".
Ainsi, les deux fichiers ont des responsabilités complémentaires. "input_handler.py" s'occupe uniquement de détecter et
d'interpréter les commandes clavier, tandis que "game_controller.py" utilise ces informations pour contrôler les voitures 
et organiser le déroulement du jeu. Cette séparation des responsabilités permet d'obtenir une architecture plus claire, 
organisée et facile à maintenir.
# Présentation et explication de la partie Modèle du jeu de course automobile
# 1. block.py – Gestion des blocs du circuit
Le fichier block.py permet de gérer les différents blocs qui peuvent être placés sur les cases du circuit. Il contient une classe principale appelée Block, qui sert de modèle général aux autres blocs. Cette classe possède un symbole et une méthode apply_to_car() qui permet d'appliquer un effet à une voiture. Par défaut, cette méthode ne fait rien. Plusieurs classes héritent ensuite de cette classe : StartBlock représente le point de départ d'un joueur et contient son numéro, CheckpointBlock représente un point de passage que le joueur doit franchir, FinishBlock correspond à la ligne d'arrivée et BoostBlock représente une case spéciale qui permet à la voiture d'obtenir une accélération temporaire. Lorsqu'une voiture passe sur un bloc de boost, la méthode apply_to_car() appelle la méthode boost() de la voiture. Ce fichier permet donc de différencier les cases spéciales du circuit et de définir leurs effets.
# 2. car.py – Gestion des voitures et de leur physique
Le fichier car.py est chargé de gérer les voitures et leur comportement pendant la course. Il contient la classe Car, qui regroupe toutes les informations nécessaires pour représenter une voiture, comme sa position, sa vitesse, son orientation, sa couleur et son état de dérapage. Il contient également plusieurs constantes qui définissent les caractéristiques physiques du véhicule, notamment l'accélération du moteur, la puissance du freinage, la vitesse maximale de braquage et l'adhérence. Les méthodes accelerate(), brake(), turn_left() et turn_right() permettent de recevoir les commandes du joueur. La méthode boost() active une accélération supplémentaire pendant une durée limitée. La méthode principale update() calcule ensuite le déplacement de la voiture à chaque image du jeu. Pour cela, elle met à jour la direction des roues, fait tourner la voiture, applique l'accélération, les frottements de l'air et l'adhérence du terrain, puis calcule sa nouvelle position. Le fichier gère également les dérapages en fonction de la vitesse latérale et de l'adhérence du terrain. Il constitue donc le cœur de la simulation physique des voitures.
# 3. circuit_data.py – Description des circuits disponibles
Le fichier circuit_data.py contient les descriptions des circuits proposés dans le jeu. Il utilise une liste appelée CIRCUIT_DEFINITIONS, dans laquelle chaque circuit est représenté par un dictionnaire contenant plusieurs informations : son nom, le nombre de tours nécessaires pour gagner, l'orientation initiale des voitures et la disposition des cases. La disposition est représentée sous forme de chaînes de caractères, où chaque lettre correspond à un type de terrain ou à un bloc particulier. Par exemple, R représente la route, G l'herbe, D la terre, I la glace, V le vide et W les murs. Les lettres C, L et B représentent respectivement les points de passage, la ligne d'arrivée et les boosts. Les chiffres 1 et 2 indiquent les positions de départ des deux joueurs. Ce fichier contient notamment deux circuits : « Circuit Classique », qui nécessite trois tours, et « Lac de Glace », qui nécessite deux tours. Son rôle est donc de stocker les configurations des circuits sans avoir besoin de programmer chaque circuit séparément.
# 4. circuit.py – Construction et gestion des circuits
Le fichier circuit.py permet de transformer les descriptions textuelles présentes dans circuit_data.py en véritables circuits utilisables dans le jeu. Il contient la classe Circuit, qui représente le circuit sous forme d'une grille composée de cases. La méthode from_layout() parcourt les lignes et les colonnes de la description pour créer chaque case en fonction du symbole rencontré. La méthode _make_tile() associe chaque caractère à un terrain ou à un bloc correspondant. Le programme vérifie également que la grille possède les bonnes dimensions et que les symboles utilisés sont reconnus. Ensuite, la méthode _find_start_positions() recherche les positions de départ des deux joueurs, tandis que _number_checkpoints() identifie et numérote les différents points de passage, en regroupant les cases C voisines. Le fichier contient aussi des méthodes permettant de retrouver une case à partir de coordonnées en pixels, de détecter les murs et de connaître le terrain situé sous une voiture. Ce fichier assure donc la création du circuit et fournit les informations nécessaires aux autres parties du programme pour gérer les déplacements et les collisions.
# 5. game_model.py – Gestion générale du jeu
Le fichier game_model.py représente le modèle principal du jeu. Il centralise les données et les règles nécessaires au fonctionnement de la partie. Il contient la classe GameModel, qui gère notamment l'état actuel du jeu, les circuits disponibles, le circuit sélectionné, les voitures des joueurs et le déroulement de la course. Au démarrage, le jeu se trouve dans le menu. Les méthodes select_next_circuit() et select_previous_circuit() permettent de changer de circuit dans le menu. La méthode load_circuit() construit le circuit sélectionné, positionne les voitures sur leurs cases de départ grâce à spawn_cars() et crée un objet RaceCoordinator pour suivre la course.
Le modèle gère également le compte à rebours qui précède le départ : l'attribut countdown_remaining contient le temps restant avant le début de la course. Pendant ce compte à rebours, la méthode update() retire à chaque image le temps écoulé de countdown_remaining, sans faire avancer les voitures ni le chronomètre, puis fait passer le jeu à l'état RACING lorsque le temps restant atteint zéro. Pendant la partie, la méthode update() met à jour le chronomètre et les déplacements des voitures. La méthode _update_car() vérifie ensuite le terrain sur lequel se trouve chaque voiture, applique les effets des blocs et transmet les informations au gestionnaire de course. Enfin, la méthode _resolve_wall_collision() détecte les collisions avec les murs et modifie la position et la vitesse de la voiture pour simuler un rebond. Lorsque le vainqueur est identifié, le jeu passe à l'état FINISHED. Ce fichier sert donc de lien entre les différents éléments du modèle et coordonne le fonctionnement général de la partie.
# 6. race_coordinator.py – Gestion du déroulement de la course
Le fichier race_coordinator.py est responsable du suivi de la progression des joueurs pendant la course. Il contient une classe PlayerProgress, qui mémorise les informations de chaque joueur, comme son dernier point de réapparition, les points de passage déjà franchis, le nombre de tours terminés et sa présence sur la ligne d'arrivée. La classe RaceCoordinator utilise ces informations pour gérer le déroulement de la compétition. La méthode advance_time() permet de faire avancer le chronomètre, tandis que respawn_point() retourne la dernière position de sauvegarde d'une voiture. La méthode update() vérifie les blocs traversés par chaque joueur. Lorsqu'une voiture passe sur un point de passage, celui-ci est enregistré et devient son nouveau point de réapparition. Lorsqu'elle atteint la ligne d'arrivée, le programme vérifie si tous les points de passage ont été franchis. Si c'est le cas, un tour est validé et le compteur de tours augmente. Une fois que le nombre de tours nécessaires est atteint, le joueur devient le vainqueur. Ce fichier permet donc de gérer les règles de la course, de vérifier la progression des joueurs et de déterminer qui gagne la partie.
# 7. road_tile.py – Gestion des cases du circuit
Le fichier road_tile.py définit la classe RoadTile, qui représente une case individuelle du circuit. Chaque case possède plusieurs informations : sa position dans la grille grâce à ses coordonnées col et row, le type de terrain présent sur cette case et éventuellement un bloc spécial. Le bloc est facultatif : une case peut donc contenir uniquement un terrain ou un terrain accompagné d'un élément particulier, comme un départ, un point de passage ou un boost. La propriété center permet de calculer les coordonnées en pixels du centre de la case à partir de sa position dans la grille et de la taille définie par TILE_SIZE. Ces coordonnées sont notamment utilisées pour positionner les voitures au départ ou lors d'une réapparition après une sortie de piste. Ce fichier permet donc de représenter individuellement chaque case et de fournir les informations nécessaires à la construction du circuit.
# 8. terrain.py – Gestion des différents types de terrains
Le fichier terrain.py définit les différents types de surfaces que l'on peut rencontrer sur les circuits et leurs caractéristiques physiques. Il contient une classe générale Terrain, qui sert de modèle aux différentes catégories de terrains. Chaque terrain possède plusieurs paramètres : grip, qui représente l'adhérence, traction, qui détermine la facilité à accélérer ou à freiner, et drift_friction, qui correspond au frottement lorsque la voiture dérape. Plusieurs classes héritent de Terrain : Road représente la route avec une bonne adhérence et une traction élevée, Grass représente l'herbe avec une adhérence et une traction moyennes, Dirt représente la terre avec un risque de dérapage plus important, Ice représente la glace avec une très faible adhérence et une faible traction, Void représente le vide et Wall représente les murs infranchissables. Les attributs is_void et is_wall permettent notamment au programme de reconnaître les cases de vide et les murs pour appliquer les règles correspondantes. Ce fichier permet donc de donner un comportement physique différent à la voiture selon la surface sur laquelle elle roule.
# Fonctionnement
 Ces huit fichiers fonctionnent ensemble pour assurer le fonctionnement du jeu de course automobile. Le fichier circuit_data.py fournit les descriptions des circuits, tandis que circuit.py les transforme en grilles de cases représentées par road_tile.py. Chaque case possède un terrain défini dans terrain.py et peut contenir un bloc spécial défini dans block.py. Le fichier car.py gère ensuite la physique et les déplacements des voitures. Le fichier race_coordinator.py suit la progression des joueurs, valide les tours et détermine le vainqueur. Enfin, game_model.py coordonne tous ces éléments pour faire fonctionner la partie. L'ensemble permet donc de séparer les différentes responsabilités du programme, ce qui rend le code plus organisé, plus facile à comprendre, à tester et à modifier.

# Tests unitaires et validation du modèle du jeu
Le fichier "test_model.py" contient une série de tests unitaires permettant de vérifier le bon fonctionnement du modèle du jeu de course automobile, sans avoir besoin de lancer l'interface graphique Pygame. Ces tests sont réalisés à l'aide de la bibliothèque Python "unittest" et sont organisés en plusieurs classes selon les fonctionnalités à tester. Tout d'abord, la classe "TestCircuits" vérifie le chargement des circuits, la bonne reconnaissance des points de contrôle (*checkpoints*), la gestion des limites de la carte ainsi que le rejet des circuits incorrectement configurés. Ensuite, la classe "TestCarDynamics" teste le comportement physique des voitures, notamment l'accélération, le freinage, la marche arrière, la direction, l'adhérence selon les différents types de terrain (route, herbe, terre et glace), le dérapage et l'effet du boost sur la vitesse. La classe "TestWalls" permet de vérifier les collisions avec les murs, en s'assurant que les voitures ne peuvent pas les traverser et qu'elles rebondissent correctement lorsqu'elles les rencontrent. La classe "TestRace" vérifie quant à elle le déroulement de la course : le positionnement initial des voitures, la validation des checkpoints avant de franchir la ligne d'arrivée, le comptage des tours, la désignation du gagnant et la fin de la partie. Elle teste également le comportement des voitures lorsqu'elles tombent dans le vide, notamment leur retour au dernier checkpoint ou au point de départ. Enfin, elle vérifie que la course ne progresse pas lorsque le jeu est dans un autre état que celui de la course et que la sélection des circuits fonctionne correctement. Ainsi, l'ensemble de ces tests permet de valider les principales fonctionnalités du modèle et de s'assurer que les mécanismes du jeu fonctionnent comme prévu, même sans interface graphique.
# fonctionnement de la classe GameView
La partie View, représentée par la classe GameView, est responsable de l'affichage graphique du jeu. Elle utilise la bibliothèque Pygame pour dessiner les différents éléments à l'écran, comme les menus, les circuits, les voitures et les informations de course. Son rôle est uniquement de représenter visuellement les données provenant du modèle (GameModel), sans jamais les modifier. La méthode principale draw() permet de déterminer quel écran afficher en fonction de l'état actuel du jeu : le menu principal, l'écran des commandes, le choix du circuit, le compte à rebours, la course ou l'écran de fin de partie. La classe contient également plusieurs méthodes dédiées à l'affichage, notamment _draw_menu() pour afficher le menu principal, _draw_help() pour présenter les commandes et les règles, et _draw_circuit_select() pour permettre de visualiser les circuits disponibles. Pendant la course, la méthode _draw_racing() affiche le circuit, les voitures et les informations des joueurs. Le circuit est dessiné à l'aide de _build_track_surface(), qui représente les différentes cases selon leur type de terrain et leurs blocs spécifiques. Les voitures sont affichées avec _draw_car(), qui prend en compte leur position, leur orientation ainsi que leurs effets visuels, comme le boost et le dérapage. La méthode _draw_hud() affiche les panneaux d'informations des deux joueurs, comprenant le nombre de tours, les points de passage, la vitesse et les effets actifs, tandis que _draw_timer() affiche le chronomètre de la course. Pendant le compte à rebours, la méthode _draw_countdown() affiche la scène de course (circuit et voitures) assombrie, avec le message « Départ dans » et le temps restant (3, 2, 1) au centre de l'écran ; ce nombre est obtenu avec math.ceil(), qui arrondit le temps restant vers le haut. Enfin, _draw_finished() affiche l'écran de fin de partie avec le nom du joueur gagnant et le temps réalisé. Ainsi, la partie View assure toute la représentation visuelle du jeu et permet au joueur de suivre facilement son déroulement, tout en respectant le principe de séparation entre le modèle, qui gère les données et la logique du jeu, et la vue, qui se charge uniquement de leur affichage.

