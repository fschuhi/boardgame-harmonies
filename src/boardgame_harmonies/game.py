"""Plays a game (Partie) step by step.

A game is a list of lines in the language of language.py. Only these lines are stored. The
game state (Spielstand) is always worked out from them, from the empty table on.

A line is accepted as a whole or not at all: apply_line works on a copy of the state.

Besides the entries described in README.md, a state in a game has the table "turn":
    phase     "setup" (Aufbau), "turn" (Zug) or "refill" (Auffüllen)
    pulled    whether the active player has already taken a token set in this turn
    selected  whether the active player has already taken an animal card in this turn
    hand      the tokens that are taken, but not placed yet
"""

from collections import Counter
from copy import deepcopy
from typing import Any

from boardgame_harmonies.check import LEGAL_STACKS, MAX_ACTIVE_CARDS, TOKEN_COUNT
from boardgame_harmonies.habitat import habitat_fits
from boardgame_harmonies.language import (
    End,
    LanguageError,
    NewCard,
    NewTokens,
    Place,
    PlaceCube,
    Pull,
    Select,
    Step,
    is_undo,
    parse_line,
)

DISPLAY_SIZE = 5
COLOR_NAMES: dict[str, str] = {
    "blue": "Blau",
    "grey": "Grau",
    "brown": "Braun",
    "green": "Grün",
    "yellow": "Gelb",
    "red": "Rot",
}


class RuleError(Exception):
    """A step that the rules do not allow. The message is in German, for the players."""


# ---------- Game ----------


def empty_state() -> dict[str, Any]:
    """The table before the setup."""
    return {
        "side": "A",
        "active_player": "left",
        "central_board": {str(number): [] for number in range(1, 6)},
        "card_display": {"cards": []},
        "players": {
            name: {"cells": {}, "cubes": [], "active_cards": [], "completed_cards": []} for name in ("left", "right")
        },
        "turn": new_turn("setup"),
    }


def new_turn(phase: str) -> dict[str, Any]:
    """The table "turn" when a phase begins."""
    return {"phase": phase, "pulled": False, "selected": False, "hand": []}


def is_step_line(line: str) -> bool:
    """Whether a line of a game file has steps, i.e. is not empty and not a comment."""
    return bool(line.strip()) and not line.lstrip().startswith("#")


def replay(lines: list[str], cards: dict[str, Any]) -> dict[str, Any]:
    """Work out the state after all lines of a game file."""
    state = empty_state()
    for number, line in enumerate(lines, start=1):
        if is_step_line(line):
            try:
                state = apply_line(state, line, cards)
            except (LanguageError, RuleError) as error:
                raise RuleError(f"Zeile {number} ({line.strip()}): {error}") from error
    return state


def play_line(lines: list[str], line: str, cards: dict[str, Any]) -> list[str]:
    """Return the lines of the game after one more line. Undo (zurück) takes the last one away."""
    if is_undo(line):
        for i in range(len(lines) - 1, -1, -1):
            if is_step_line(lines[i]):
                return lines[:i] + lines[i + 1 :]
        raise RuleError("Es gibt nichts, was man zurücknehmen kann")
    apply_line(replay(lines, cards), line, cards)
    return [*lines, line.strip()]


def apply_line(state: dict[str, Any], line: str, cards: dict[str, Any]) -> dict[str, Any]:
    """Return the state after all steps of a line. The given state is not changed."""
    state = deepcopy(state)
    for step in parse_line(line, cards):
        apply_step(state, step, cards)
    return state


# ---------- Steps ----------


def apply_step(state: dict[str, Any], step: Step, cards: dict[str, Any]) -> None:
    """Change the state by one step, or raise a RuleError."""
    match step:
        case Pull(number):
            pull(state, number)
        case Place(color, cell):
            place(state, color, cell)
        case Select(card):
            select(state, card, cards)
        case PlaceCube(card, cell):
            place_cube(state, card, cell, cards)
        case End():
            end(state)
        case NewTokens(colors):
            new_tokens(state, colors)
        case NewCard(card):
            new_card(state, card, cards)


def pull(state: dict[str, Any], number: str) -> None:
    require_turn(state)
    if state["turn"]["pulled"]:
        raise RuleError("Du hast in diesem Zug schon ein Dreierset genommen")
    state["turn"]["pulled"] = True
    state["turn"]["hand"] = state["central_board"][number]
    state["central_board"][number] = []


def place(state: dict[str, Any], color: str, cell: str) -> None:
    require_turn(state)
    hand = state["turn"]["hand"]
    if not state["turn"]["pulled"]:
        raise RuleError("Nimm zuerst ein Dreierset")
    if color not in hand:
        raise RuleError(f"Kein Stein in {COLOR_NAMES[color]} auf der Hand")
    player = state["players"][state["active_player"]]
    if cell in player["cubes"]:
        raise RuleError(f"Auf {cell} liegt schon ein Tierwürfel")
    stack = player["cells"].get(cell, [])
    if (*stack, color) not in LEGAL_STACKS:
        raise RuleError(f"{cell}: {explain_illegal_token(stack, color)}")
    hand.remove(color)
    player["cells"][cell] = [*stack, color]


def select(state: dict[str, Any], card: str, cards: dict[str, Any]) -> None:
    require_turn(state)
    player = state["players"][state["active_player"]]
    if state["turn"]["selected"]:
        raise RuleError("Du hast in diesem Zug schon eine Tierkarte genommen")
    if card not in state["card_display"]["cards"]:
        raise RuleError(f"{cards[card]['name_de']} liegt nicht in der Auslage")
    if len(player["active_cards"]) == MAX_ACTIVE_CARDS:
        raise RuleError(f"Du hast schon {MAX_ACTIVE_CARDS} Tierkarten in Arbeit")
    state["turn"]["selected"] = True
    state["card_display"]["cards"].remove(card)
    player["active_cards"].append({"card": card, "cubes_left": len(cards[card]["points"])})


def place_cube(state: dict[str, Any], card: str, cell: str, cards: dict[str, Any]) -> None:
    require_turn(state)
    player = state["players"][state["active_player"]]
    name = cards[card]["name_de"]
    entry = next((entry for entry in player["active_cards"] if entry["card"] == card), None)
    if entry is None:
        raise RuleError(f"{name} ist keine von deinen Tierkarten in Arbeit")
    if cell in player["cubes"]:
        raise RuleError(f"Auf {cell} liegt schon ein Tierwürfel")
    if not habitat_fits(cards[card]["habitat"], player["cells"], cell):
        raise RuleError(f"Der Lebensraum passt nicht: {name} mit dem Tierwürfel auf {cell}")
    player["cubes"].append(cell)
    entry["cubes_left"] -= 1
    if entry["cubes_left"] == 0:
        player["active_cards"].remove(entry)
        player["completed_cards"].append(card)


def end(state: dict[str, Any]) -> None:
    require_turn(state)
    if not state["turn"]["pulled"]:
        raise RuleError("Nimm zuerst ein Dreierset")
    left_over = len(state["turn"]["hand"])
    if left_over:
        raise RuleError(f"Noch {left_over} {'Stein' if left_over == 1 else 'Steine'} auf der Hand")
    state["turn"] = new_turn("refill")


def new_tokens(state: dict[str, Any], colors: tuple[str, ...]) -> None:
    require_refill(state)
    number = first_empty_set(state)
    if number is None:
        raise RuleError("Auf dem gemeinsamen Spielplan ist kein Platz frei")
    on_table = tokens_on_table(state) + Counter(colors)
    for color in colors:
        if on_table[color] > TOKEN_COUNT[color]:
            raise RuleError(f"So viele Steine in {COLOR_NAMES[color]} gibt es nicht, nur {TOKEN_COUNT[color]}")
    state["central_board"][number] = list(colors)
    finish_refill(state)


def new_card(state: dict[str, Any], card: str, cards: dict[str, Any]) -> None:
    require_refill(state)
    display = state["card_display"]["cards"]
    if len(display) == DISPLAY_SIZE:
        raise RuleError("Die Auslage ist schon voll")
    if card in cards_on_table(state):
        raise RuleError(f"{cards[card]['name_de']} ist schon im Spiel")
    display.append(card)
    finish_refill(state)


def finish_refill(state: dict[str, Any]) -> None:
    """Start the next turn as soon as nothing is missing any more."""
    if first_empty_set(state) is not None or len(state["card_display"]["cards"]) < DISPLAY_SIZE:
        return
    if state["turn"]["phase"] == "refill":
        state["active_player"] = "right" if state["active_player"] == "left" else "left"
    state["turn"] = new_turn("turn")


# ---------- Questions about the state ----------


def require_turn(state: dict[str, Any]) -> None:
    if state["turn"]["phase"] != "turn":
        raise RuleError(f"Erst auffüllen: {', '.join(missing(state))}")


def require_refill(state: dict[str, Any]) -> None:
    if state["turn"]["phase"] == "turn":
        raise RuleError("Aufgefüllt wird erst am Ende des Zuges")


def missing(state: dict[str, Any]) -> list[str]:
    """What has to be filled up, in words."""
    result = [f"Set {number}" for number, token_set in state["central_board"].items() if not token_set]
    count = DISPLAY_SIZE - len(state["card_display"]["cards"])
    if count:
        result.append(f"{count} {'Tierkarte' if count == 1 else 'Tierkarten'}")
    return result


def first_empty_set(state: dict[str, Any]) -> str | None:
    return next((number for number, token_set in state["central_board"].items() if not token_set), None)


def tokens_on_table(state: dict[str, Any]) -> Counter[str]:
    """All tokens that are not in the pouch."""
    tokens: Counter[str] = Counter(state["turn"]["hand"])
    for token_set in state["central_board"].values():
        tokens.update(token_set)
    for player in state["players"].values():
        for stack in player["cells"].values():
            tokens.update(stack)
    return tokens


def cards_on_table(state: dict[str, Any]) -> set[str]:
    """All animal cards that are not in the draw pile (Nachziehstapel)."""
    result = set(state["card_display"]["cards"])
    for player in state["players"].values():
        result.update(entry["card"] for entry in player["active_cards"])
        result.update(player["completed_cards"])
    return result


def explain_illegal_token(stack: list[str], color: str) -> str:
    """Say why a token cannot go on a stack. Only for stacks that are not legal."""
    if color in ("blue", "yellow"):
        return f"{COLOR_NAMES[color]} darf nur auf ein leeres Feld"
    if stack[-1] == "green" and color != "green":
        return "Auf einen Baum darf nichts mehr"
    if color == "red" and len(stack) > 1:
        return "Rot darf nur auf einen einzelnen Stein"
    if set(stack) == {color} and color == "grey":
        return "Ein Berg ist höchstens 3 Steine hoch"
    if set(stack) == {color} and color == "brown":
        return "Ein Baumstamm ist höchstens 2 Steine hoch"
    return f"{COLOR_NAMES[color]} auf {COLOR_NAMES[stack[-1]]} geht nicht"


def describe(state: dict[str, Any]) -> str:
    """One sentence that says whose turn it is and what comes next."""
    turn = state["turn"]
    if turn["phase"] != "turn":
        return f"Jetzt auffüllen: {', '.join(missing(state))}"
    player = "Linker Spieler" if state["active_player"] == "left" else "Rechter Spieler"
    if not turn["pulled"]:
        return f"{player} am Zug: ein Dreierset nehmen"
    if turn["hand"]:
        return f"{player} am Zug, auf der Hand: {', '.join(COLOR_NAMES[color] for color in turn['hand'])}"
    return f"{player} am Zug: alle Steine liegen"
