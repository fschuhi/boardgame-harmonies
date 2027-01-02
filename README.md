# boardgame-harmonies

A companion for the board game [Harmonies](https://www.libellud.com/) by Johan Benvenuto (Libellud), for two players who are new to board games and want to play it well.

<img src="games/start.svg" alt="A game state: central board, card display and personal boards" width="500">

## 1 What it is

The game on the table is written down as a text file, the game state (Spielstand). boardgame-harmonies checks it against the rules and draws it as SVG. This gives the players and an LLM the same picture of the game, so that they can talk about it: which token set (Dreierset) to take, where to place it, which animal card (Tierkarte) is still realistic.

A game (Partie) is played by writing down each step in a small language, e.g. `nimm 3: grün A1, grün B2, blau C3`. Counting points comes next, see `GOALS.md`.

This project is not affiliated with Libellud. All drawings are our own; photos of the cards and the rulebook are not in the repo.

## 2 Where it is now

- The catalog of all 32 animal cards and the 10 Nature's Spirit cards (Naturgeister) is complete.
- A game state for 2 players on side A of the personal boards can be checked and drawn.
- A game can be played step by step, with tokens (Spielsteine), animal cards and animal cubes (Tierwürfel). Every step is checked against the rules.
- Points and the end of the game are not implemented yet.

## 3 Architecture

```mermaid
flowchart LR
    STEP["a step in the language<br/>make play"] --> LANGUAGE["language.py<br/>understands the words"]
    LANGUAGE --> GAME["game.py<br/>applies the rules"]
    GAMEFILE[("games/*.txt<br/>all steps of a game")] <--> GAME
    GAME --> DRAW
    PHOTO["photo of the table"] -->|"LLM or by hand"| STATE
    STATE[("games/*.toml<br/>game state")] --> CHECK
    CARDS[("data/cards.toml<br/>card catalog")] --> CHECK
    CLI["command line<br/>make render, make cards"] --> CHECK
    CHECK["check.py<br/>checks the rules"] -->|"no errors"| DRAW["draw.py<br/>draws the SVG"]
    CHECK -->|"errors"| MESSAGES["messages,<br/>nothing is written"]
    DRAW --> SVG[("*.svg")]
```

| Name | Meaning |
|---|---|
| card catalog | Everything that is printed on the 32 animal cards and the 10 Nature's Spirit cards. It never changes. |
| game state (Spielstand) | The table at one moment: central board (gemeinsamer Spielplan), card display (Auslage), and board, animal cubes (Tierwürfel) and cards of each player |
| cell (Feld) | One hexagon of a personal board (persönlicher Spielplan), e.g. `C5` |
| stack (Stapel) | The tokens (Spielsteine) on a cell, from bottom to top |

All terms of the game, in German and English, are in `GLOSSARY.md`.

| Module in `src/boardgame_harmonies/` | What it does |
|---|---|
| `__main__.py` | Reads the command line and the TOML files, runs the checks, writes the SVG |
| `check.py` | Knows the rules: cells, legal stacks, number of tokens. Returns a list of error messages |
| `language.py` | Translates a line, in German or English or both, into steps |
| `game.py` | Applies steps to a game state, or says why a step is not allowed. Replays a game, takes back lines |
| `habitat.py` | Finds a habitat on a board, in every orientation (Ausrichtung) |
| `draw.py` | Turns a game state or the card catalog into SVG. It relies on checked data |

| Folder | What is in it |
|---|---|
| `data/` | The card catalog, with its drawing next to it |
| `games/` | Game states (`.toml`) and games (`.txt`), each with its drawing next to it |
| `docs/` | The rulebook as PDF. Not in the repo |

## 4 How to use it

In the project folder:

```bash
make render                          # draws games/start.toml to games/start.svg
make render STATE=games/other.toml   # draws another game state, the SVG is written next to it
make play STEP="nimm 3: grün A1"      # plays a line of games/probepartie.txt and draws the table
make play STEP=zurück                # takes back the last line
make play GAME=games/other.txt       # draws another game
make cards                           # draws the card catalog to data/cards.svg
```

The steps, in German or English, mixed as you like:

| Step | Deutsch | Meaning |
|---|---|---|
| `new green grey yellow` | `neu grün grau gelb` | fill the first empty token set (Dreierset) from the pouch (Beutel) |
| `new duck` | `neu Ente` | add an animal card to the card display |
| `pull 3` | `nimm 3` | take token set 3 |
| `place green A1` | `lege grün A1` | place a token from the hand |
| `pull 3: green A1, green B2` | `nimm 3: grün A1, grün B2` | take and place in one line |
| `select duck` | `wähle Ente` | take an animal card from the card display |
| `cube duck B2` | `würfel Ente B2` | place an animal cube of this card on a cell |
| `end` | `ende` | end the turn; then fill up with `new` |
| `undo` | `zurück` | take back the last line |

More examples, also of steps that are rejected, are in `tests/examples.txt`.

If a game state breaks the rules, all errors are listed and nothing is written:

```
Fehler gefunden:
  - left: Feld C2 gibt es nicht
  - left: Stapel ['yellow', 'red'] auf B6 ist nicht erlaubt
```

## 5 Contracts

These are the boundaries the code relies on.

- **Coordinates:** a cell is a column `A` to `E` and a height. The same number means the same height in every column. Columns A, C and E have the odd heights 1 to 9, B and D the even heights 2 to 8. Neighbors are in the same column +/-2 and in the next column +/-1, so `C5` touches `C3`, `C7`, `B4`, `B6`, `D4` and `D6`.
- **Stacks** are lists of colors from bottom to top: `["brown", "green"]` is a tree (Baum). Only in a habitat (Lebensraum), an inner list means "one of these".
- **Habitats** use the same coordinates, but only their shape counts: they may be moved and rotated.
- **`data/cards.toml`:** one table per card, `[cards.<key>]`, with `name_de`, `points` and `habitat`. The animal names are our own, because the cards have none. The Nature's Spirit cards are in `[spirit_cards.<key>]`, with `scoring` instead of `points`: each entry gives points either for every `stack` that looks like this, or for every `group` of connected landscapes from `min_size` to `max_size` (without `max_size`: no upper limit).
- **Drawings:** every SVG is written next to its TOML file.
- **Game state:** `side`, `active_player`, `[central_board]`, `[card_display]`, and one table per player, `[players.left]` and `[players.right]`, with `cells`, `cubes`, `active_cards` and `completed_cards`. See `games/start.toml`.
- **A game is its steps.** `games/*.txt` holds one line per step or group of steps; empty lines and lines starting with `#` are ignored. The game state is never stored, it is worked out from the first line on. Undo removes the last line.
- **All or nothing:** a line is accepted as a whole, or rejected with a reason and not written down.
- **Checks come first:** nothing is drawn from data with errors.
- **Paths:** `data/cards.toml` is looked up in the folder the program is started from, i.e. the project folder.
- **Languages:** code, comments and docs are in English, with the German term in brackets when it first appears. Everything seen while playing is in German: drawings, error messages, the help of the command line.

## 6 Running

The project needs Python 3.11 or newer and GNU Make, and is developed on macOS. It uses no packages besides the dev tools `black` and `pytest`.

```bash
git clone https://github.com/fschuhi/boardgame-harmonies.git
cd boardgame-harmonies
make setup
make test
```

`make help` lists all targets.

### Known limitations

- Only side A of the personal boards, and only the layout for 2 players.
- The Nature's Spirit cards are only in the catalog. A game state cannot contain them yet.
- The checks find what the rules forbid, but not what was misread: a blue token written down as grey is only noticed by comparing the drawing with the table.
