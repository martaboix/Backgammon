# AP2 - Backgammon

Aquest projecte és una implementació del joc **Backgammon** en Python, i consisteix en fer el desenvolupament del nucli d'un servidor de Backgammon. El joc es pot jugar en mode **human vs human**, **human vs bot** o **bot vs bot** i, hi ha la possibilitat de gestionar usuaris i partides dins d'una **Arena**.

## Descripció del Joc

El backgammon és un joc de tauler per a dos jugadors que combina estratègia i atzar. És un dels jocs més antics del món, amb orígens que es remunten a milers d'anys enrere.

![Backgammon board](bg.png)

Cada jugador té 15 fitxes que mou en direccions contràries segons el resultat de dos daus, seguint un recorregut a través de 24 punts del tauler. L'objectiu és treure totes les fitxes abans que l'oponent, tot frenant-lo bloquejant o capturant-ne fitxes solitàries.

Pots trobar el detall de les regles del backgammon a https://www.bkgm.com/rules.html i és convenient que les tinguis ben clares. Pots instal·lar un joc de backgammon al teu mòbil o jugar en línia per practicar.

Per simplificar, en aquesta pràctica no considerarem la "doblada" (el dau doblador amb valors 2, 4, 8, 16, 32, 64) ni els diferents tipus de victòria (normal, gammon o backgammon).

## Estructura

El projecte consta de diversos mòduls que gestionen les diferents parts del joc:

- **`board.py`**: Defineix la lògica del tauler i el moviment de les fitxes.
- **`bot.py`**: Defineix la lògica el bot.
- **`show.py`**: Dibuixa el tauler i mostra el joc, tant en la termial del computador com en format png.
- **`arena.py`**: Gestiona els usuaris, les partides i el rànquing.
- **`human_vs_human.py`**: Permet jugar entre dos humans.
- **`human_vs_bot.py`**: Permet jugar un humà contra un bot.
- **`bot_vs_bot.py`**: Permet veure una partida entre dos bots.
- **`test_board.py`**: Comprova que el borard funcioni correctament.
- **`test_bot.py`**: Comprova que el bot funcioni correctament.
- **`test_arena.py`**: Comprova que l'arena funcioni correctament.

## Com Començar

Per jugar al joc (i/o veure el codi), segueix el pas següent:

  -  **Descarregar els fitxers .py del projecte**:

Un cop descarregats, si vols jugar o veure una partida ves al `human_vs_human.py`, `human_vs_bot.py` o `bot_vs_bot.py`, i en cas de que vulguis veure el codi o els test de prova, obre els altres fitxers.

---
---

## EL TAULER (`Board`)

El projecte inclou una classe `Board` que representa l'estat actual del tauler de Backgammon i dona funcions per gestionar els moviments, les tirades dels daus i la progressió d'una partida.

### Estructura del Tauler

La classe `Board` utilitza els següents atributs interns per representar l'estat del joc:

- `_cells`: una llista de 24 posicions que representa l'estat de les fitxes al tauler.
- `_dice`: un objecte `Dice` que conté els valors actuals dels daus llançats.
- `_turn`: un enter que indica el número de torn actual.
- `_bar`: una llista amb dues posicions que indica el nombre de fitxes capturades per cada jugador.
- `_off`: una llista amb dues posicions que indica el nombre de fitxes retirades del tauler per cada jugador.

#### Inicialització

El constructor `__init__` permet inicialitzar el tauler amb un estat determinat o amb l'estructura inicial del joc:

```python
Board(dice: Dice, turn: int = 1, cells: list[int] | None = None, barW: int = 0, barB: int = 0)
```

- Si no s'aporten un torn, unes cel·les i les fitxes de la barra de cada jugador, el tauler es configura amb la distribució inicial del Backgammon.
- Calcula el nombre de fitxes que cada jugador ha tret del tauler ("HOME").

#### Informació sobre el codi

- `cells() -> list[int]`: Retorna una còpia de l'estat actual de les cel·les.
- `cell(i: int) -> int`: Retorna el nombre de fitxes que hi ha en una cel·la específica (positiu per blanc, negatiu per negre).
- `bar(player: Player) -> int`: Retorna el nombre de fitxes que un jugador té a la barra.
- `off(player: Player) -> int`: Retorna el nombre de fitxes que un jugador ha tret del tauler ("HOME").
- `dice() -> Dice`: Retorna els valors dels daus actuals.
- `turn() -> int`: Retorna el número de torn actual.
- `current() -> OptionalPlayer`: Retorna quin jugador té el torn actual o `None` si el joc ha acabat.
- `winner() -> OptionalPlayer`: Retorna el guanyador del joc (si el joc s'ha acabat).
- `over() -> bool`: Indica si el joc ha acabat.
- `copy() -> Board`: Retorna una còpia de l'estat actual del tauler.
- `flip() -> Board`: Retorna una nova visió del tauler des de la perspectiva de l'altre jugador.
- `_generate_moves_recursive(...)`: Genera tots els moviments vàlids per al jugador actual segons el tauler.
- `_tokens_last_quadrant(i, cells)`: Comprova si totes les fitxes de l'últim quadrant estan per davant d'una determinada fitxa (que també es troba en el darrer quadrant).
- `_all_last_quadrant(cells)`: Comprova si totes les fitxes d'un jugador estan en l'últim quadrant.
- `valid_moves() -> list[Move]`: Retorna la llista de moviments vàlids segons l'estat actual del tauler i els daus, utilitzant la funció recursiva.
- `is_valid_move(move: Move) -> bool`: Comprova si un moviment és vàlid segons les regles del joc.
- `play(move: Move) -> Board`: Retorna el nou tauler després d'aplicar un moviment vàlid.
- `next(dice: Dice) -> Board`: Retorna el tauler preparat per al següent torn amb nous daus llançats.
- `write_valid_moves() -> None`: Mostra pel terminal del computador tots els moviments vàlids disponibles en el torn actual.

Aquesta estructura organitza el joc de manera eficient, garantint el compliment de totes les regles del Backgammon i permetent provar diferents estratègies de joc.

---
---


## EL BOT (`bot`)

El backgammon té implementada una IA que permet tant, fer partides humà vs bot (`human_vs_bot.py`) com veure una partida bot vs bot (`bot_vs_bot.py`). Aquesta IA està implementada a `bot.py` i pren decisions basades en diversos factors estratègics per escollir el millor moviment possible que dur a terme en un torn determinat.

### Funcionament del Bot

El bot utilitza la funció `bot(board: Board) -> Move`, que rep com a entrada l'estat actual del tauler i retorna el moviment òptim segons la seva estratègia. Per fer-ho:

1. **Genera tots els moviments vàlids possibles** a partir de l'estat actual del tauler.
2. **Avalua cada moviment assignant-li una puntuació** tenint en compte uns determinats criteris.
3. **Selecciona el moviment amb la millor puntuació**, retornant la millor jugada possible.

Aquesta IA és determinista, és a dir, que davant una mateixa situació del tauler, sempre retornarà el mateix moviment.

---

### Puntuació dels moviments

Cada moviment possible és avaluat i puntuat mitjançant la funció `evaluate_move(board, move)`. Aquesta funció simula el moviment i analitza com altera l'estat del tauler segons diferents criteris estratègics.  

Criteris de puntuació:

- **Fitxes eliminades de la barra** (`+20 punts` per cada fitxa treta).
- **Fitxes tretes fora del tauler** (`+18 punts` per cada fitxa fora).
- **Fitxes capturades de l'oponent** (`+12 punts` per cada fitxa enviada).
- **Reducció de fitxes solitàries** (`+6 punts` per cada fitxa protegida).
- **Augment de fitxes segures (mínim 2 fitxes en una posició)** (`+10 punts` per cada nova fitxa segura).
- **Reducció de la distància total fins a casa** (`+4 punts` per cada reducció en el pip count).
- **Construcció de murs llargs** (`+7 punts` per cada augment de la seva longitud).
- **Construcció d'un mur a l'últim quadrant** (`+12 punts` per cada increment en la seva longitud).

Cada un d'aquests factors ajuda el bot a decidir de forma intel·ligent i estratègica el millor moviment que pot dur a terme en la situació en la qual es troba.

---

### Estratègies del backgammon utilitzades

Per dur a terme el bot i que aquest prengui les millors desicions, m'he basat en diverses estratègies de Backgammon:

1. **Protecció de fitxes solitàries:** L'oponent pot capturar fàcilment les fitxes que estan soles en una posició. El bot intenta reduir el nombre de fitxes vulnerables.
2. **Construcció de murs:** Els murs dificulten el moviment de l'oponent, així com reduïnt-ne el nombre de possibles. Un mur és una sèrie de posicions consecutives ocupades per almenys dues fitxes.
3. **Treure fitxes de la barra:** Per jugar primer s'han de treure totes le fitxes que es troben en ña barra.
4. **Captura de fitxes enemigues:** Captura de fitxes de l'oponent, enviant-les a la barra i obligant al rival a tornar a introduir-les al tauler abans de poder fer altres moviments, frenant el seu progrés i alterant la seva estratègia.
5. **Avanç cap a casa:** Disminuir la distància total de les fitxes fins a casa és fonamental per preparar-se per la fase final del joc i apropar-se més a la victòria.

---

### Provar el bot

Per provar el bot, pots executar els següents fitxers:

- **Partida entre un humà i el bot:**
  ```bash
  python human_vs_bot.py

- **Partida entre un humà i el bot:**
  ```bash
  python bot_vs_bot.py

---
---

## L'USUARI (`User`)

La classe `User` representa un usuari del joc. Conté diverses propietats i mètodes per gestionar la identificació de l'usuari i el seu historial de partides..

### Estructura del user

La classe `User` utilitza els següents atributs privats per representar la seva informació:

- `_username`: Nom de l'usuari.
- `_user_id`: Identificador únic de l'usuari (UUID).
- `_games_won`: Nombre de partides guanyades.
- `_games_played`: Nombre de partides jugades.

#### Inicialització

El constructor `__init__` permet inicialitzar l'usuari amb una informació determinada o quan es registre l'usuari, sense cap id, ni partides guanyades ni jugades:

```python
User(username: str, id: uuid.UUID | None = None, games_won: int = 0, games_played: int = 0)
```

- Si no s'aporten una id, la quantitat de jocs guanyats i jugats i si està connectat, user es configura amb una id aleatòria, sense cap parida guanyada ni cap jugada i no connectat.


#### Informació sobre el codi:

- `id()`: Retorna l'ID de l'usuari.
- `username()`: Retorna el nom de l'usuari.
- `games_won()`: Retorna el nombre de partides guanyades.
- `games_played()`: Retorna el nombre de partides jugades.
- `win_game()`: Incrementa les partides guanyades i jugades.
- `lose_game()`: Incrementa les partides jugades.
- `win_percentage()`: Retorna el percentatge de victòries.

---
---

## EL JOC (`Game`)

La classe `Game` representa una partida entre dos jugadors de backgammon. Gestiona el tauler, les jugades i l'estat de la partida.


### Estructura del game

La classe `Game` utilitza els següents atributs privats per representar una partida determinada:

- `_user1`: Primer jugador.
- `_user2`: Segon jugador.
- `_board`: Representació del tauler.
- `_game_id`: Identificador de la partida.
- `_moves`: Llista de moviments realitzats.
- `_seed`: Llavor per a la generació aleatòria de daus.


#### Inicialització

El constructor `__init__` permet inicialitzar la partida amb un estat determinat o quan s'inicia la partida, amb el tauler d'inici, sense cap moviment realitzat i cap id:

```python
Game(user1: User, user2: User, current_board: Board, id: uuid.UUID | None = None, moves: list[Move] = [], seed: int | None = None)
```

- Si no s'aporten un tauler, una id, uns moviments i una llavor , game es configura amb el tauler d'inici, una id i una llavor aleatòries, i sense cap moviment.


#### Informació sobre el codi:
- `id()`: Retorna l'ID de la partida.
- `user1()`, `user2()`: Retornen els jugadors.
- `board()`: Retorna l'estat actual del tauler.
- `moves()`: Retorna la llista de moviments realitzats.
- `seed()`: Retorna la llavor de la partida.
- `current_player()`: Retorna l'usuari del qual és el torn actual.
- `apply_move(move)`: Aplica un moviment al tauler.

Quan el torn o la partida acaba, el sistema actualitza les estadístiques dels jugadors.

---
---

## LA PLATAFORMA (`Arena`)

La classe `Arena` és l'entorn on es gestionen els usuaris i les partides de backgammon. Permet registrar usuaris, gestionar connexions i administrar partides.

### Estructura de l'arena

La classe `Arena` utilitza els següents atributs privats per representar l'estat del sistema del joc:

- `_users`: Diccionari d'usuaris registrats.
- `_games`: Diccionari de partides.
- `_users_playing`: Llista d'usuaris que estan jugant.
- `_connected_users`: Lista d'usuaris connectats


#### Inicialització

El constructor `__init__` permet inicialitzar l'arena amb un estat determinat o quan s'inicia el joc, sense cap usuari ni partida prèvia registrada:

```python
Arena(users: dict[str,User] = {}, games: dict[str,Game] = {}, users_playing: list[User] = [], connected_users: list[User] = [])
```

- Si no s'aporten uns ususris, unes partides, uns usuaris jugant i uns que estiguin connectats (que estiguin a usuaris), l'arena es configura sense cap usuari ni partida.

#### Informació sobre el codi:
- `users()`: Retorna tots els usuaris registrats.
- `games()`: Retorna totes les partides.
- `users_playing()`: Retorna els usuaris en partida.
- `users_connected()`: Retorna una llista de tots els usuaris connectats.
- `register_user(name)`: Registra un nou usuari.
- `unregister_user(user)`: Elimina un usuari del joc.
- `login(user)`, `logout(user)`: Connecta o desconnecta un usuari.
- `find_user_by_id(user_id)`, `find_users_by_username(username)`: Cerca usuaris per id o per nom d'usuari.
- `create_game(user1_id, user2_id)`: Crea una nova partida entre dos usuaris.
- `apply_move(game_id, user_id, move)`: Aplica un moviment a una partida.
- `user_games(user_id)`: Retorna totes les partides d'un usuari.
- `user_game(user_id, game_id)`: Retorna una partida específica d'un usuari. Si està acabada, retorna també la llavor.
- `ranking()`: Retorna un rànquing d'usuaris per percentatge de victòries.
- `user_position_in_ranking(user)`: Retorna la posició en la qual es troba un usuari en el rànquing.
- `information(user)`: Retorna tota la informació d'un usuari.
- `save_to_file(filename)`, `load_from_file(filename)`: Guarda i carrega l'estat de l'arena en un determinat fitxer.

Amb aquests mètodes, `Arena` permet gestionar tot el sistema de joc de manera eficient.

---
---

## LLIBRERIES NECESSÀRIES

Les llibreries necessàries per dur a terme aquest projecte són les següents:
- **`typing`** (from `typing` import `Literal`)
- **`dataclasses`** (from `dataclasses` import `dataclass`)
- **`__future__`** (from `__future__` import `annotations`)
- **`random`** (from `random` import `randint`, `random`)
- **`PIL`** (from `PIL` import `Image`, `ImageDraw`)
- **`uuid`**
- **`pickle`**

La llibreria `pickle` s'usa per guardar i carregar l'estat de l'arena, és a dir, per no perdre els usuaris ni partides que s'havien registrat o començat en un moment determinat.

---
---

## IMATGES
Imatges extretes de https://github.com/alcacoop/it.alcacoop.backgammon
(GNU GENERAL PUBLIC LICENSE)

---
---

©️ Universitat Politècnica de Catalunya, 2025