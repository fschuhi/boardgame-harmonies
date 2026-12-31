"""Checks the card catalog and game states against the rules of Harmonies.

The checks return a list of error messages. An empty list means that everything is fine.
The messages are in German, because they are read while playing.
"""

from collections import Counter
from typing import Any

# All cells (Felder) of side A: A, C and E at odd heights, B and D at even ones.
CELLS: list[str] = [f"{column}{row}" for row in range(1, 10) for column in ("ACE" if row % 2 else "BD")]

# How many tokens (Spielsteine) of each color the game has.
TOKEN_COUNT: dict[str, int] = {"blue": 23, "grey": 23, "brown": 21, "green": 19, "yellow": 19, "red": 15}

MAX_ACTIVE_CARDS = 4

# Every stack (Stapel) the rules allow, from bottom to top.
LEGAL_STACKS: set[tuple[str, ...]] = {
    ("blue",),
    ("yellow",),
    ("green",),
    ("brown", "green"),
    ("brown", "brown", "green"),
    ("brown",),
    ("brown", "brown"),
    ("grey",),
    ("grey", "grey"),
    ("grey", "grey", "grey"),
    ("red",),
    ("grey", "red"),
    ("brown", "red"),
    ("red", "red"),
}


# Landscapes (Landschaften) whose connected groups a Nature's Spirit card (Naturgeist) can score.
GROUP_LANDSCAPES: set[str] = {"field", "water", "building"}


def expand(stack: list[str | list[str]]) -> list[tuple[str, ...]]:
    """Return every stack that a habitat stack stands for.

    An inner list means "one of these": [["grey", "red"], "red"] stands for grey-red and red-red.
    """
    result: list[tuple[str, ...]] = [()]
    for token in stack:
        options = token if isinstance(token, list) else [token]
        result = [start + (option,) for start in result for option in options]
    return result


def check_cards(cards: dict[str, Any]) -> list[str]:
    """Return the errors in the animal cards (Tierkarten)."""
    errors: list[str] = []
    for key, card in cards.items():
        points = card["points"]
        if points != sorted(set(points)):
            errors.append(f"Karte {key}: Punkte steigen nicht an")
        errors += check_habitat(f"Karte {key}", card["habitat"])
    return errors


def check_spirit_cards(spirit_cards: dict[str, Any]) -> list[str]:
    """Return the errors in the Nature's Spirit cards (Naturgeister)."""
    errors: list[str] = []
    for key, spirit_card in spirit_cards.items():
        label = f"Naturgeist {key}"
        errors += check_habitat(label, spirit_card["habitat"])
        if not spirit_card["scoring"]:
            errors.append(f"{label}: hat keine Wertung")
        for entry in spirit_card["scoring"]:
            if ("stack" in entry) == ("group" in entry):
                errors.append(f"{label}: jede Wertung braucht entweder stack oder group")
            elif "stack" in entry:
                if tuple(entry["stack"]) not in LEGAL_STACKS:
                    errors.append(f"{label}: Stapel {entry['stack']} ist nicht erlaubt")
            else:
                if entry["group"] not in GROUP_LANDSCAPES:
                    errors.append(f"{label}: Gruppen von {entry['group']} gibt es nicht")
                if not 1 <= entry["min_size"] <= entry.get("max_size", entry["min_size"]):
                    errors.append(f"{label}: Größe der Gruppe ist nicht möglich")
    return errors


def check_habitat(label: str, habitat: list[dict[str, Any]]) -> list[str]:
    """Return the errors in a habitat (Lebensraum). The messages start with `label`, the name of the card."""
    errors: list[str] = []
    if sum(entry.get("cube", False) for entry in habitat) != 1:
        errors.append(f"{label}: braucht genau ein Feld mit Würfel")
    for entry in habitat:
        if entry["at"] not in CELLS:
            errors.append(f"{label}: Feld {entry['at']} gibt es nicht")
        for stack in expand(entry["stack"]):
            if stack not in LEGAL_STACKS:
                errors.append(f"{label}: Stapel {stack} ist nicht erlaubt")
    return errors


def check_state(state: dict[str, Any], cards: dict[str, Any]) -> list[str]:
    """Return the errors in a game state (Spielstand)."""
    errors: list[str] = []
    tokens: Counter[str] = Counter()
    if state["side"] != "A":
        errors.append("Bisher wird nur Seite A unterstützt")
    if state["active_player"] not in state["players"]:
        errors.append(f"Spieler {state['active_player']} gibt es nicht")

    for number, token_set in state["central_board"].items():
        tokens.update(token_set)
        if len(token_set) not in (0, 3):
            errors.append(f"Dreierset {number}: hat {len(token_set)} statt 3 Steine")

    used_cards: Counter[str] = Counter(state["card_display"]["cards"])
    for name, player in state["players"].items():
        for stack in player["cells"].values():
            tokens.update(stack)
        used_cards.update(entry["card"] for entry in player["active_cards"])
        used_cards.update(player["completed_cards"])
        errors += check_player(name, player, cards)

    for key, count in used_cards.items():
        if key not in cards:
            errors.append(f"Karte {key} fehlt in cards.toml")
        if count > 1:
            errors.append(f"Karte {key} kommt {count}-mal vor")
    for color, count in tokens.items():
        if color not in TOKEN_COUNT:
            errors.append(f"Farbe {color} gibt es nicht")
        elif count > TOKEN_COUNT[color]:
            errors.append(f"{count} Steine in {color}, es gibt nur {TOKEN_COUNT[color]}")
    return errors


def check_player(name: str, player: dict[str, Any], cards: dict[str, Any]) -> list[str]:
    """Return the errors in the area of one player: board, cubes and cards."""
    errors: list[str] = []
    for cell, stack in player["cells"].items():
        if cell not in CELLS:
            errors.append(f"{name}: Feld {cell} gibt es nicht")
        if tuple(stack) not in LEGAL_STACKS:
            errors.append(f"{name}: Stapel {stack} auf {cell} ist nicht erlaubt")

    cubes = player["cubes"]
    for cell in cubes:
        if cell not in player["cells"]:
            errors.append(f"{name}: Tierwürfel auf leerem Feld {cell}")
    if len(cubes) != len(set(cubes)):
        errors.append(f"{name}: mehr als ein Tierwürfel auf einem Feld")
    if len(player["active_cards"]) > MAX_ACTIVE_CARDS:
        errors.append(f"{name}: mehr als {MAX_ACTIVE_CARDS} Tierkarten in Arbeit")

    # Every cube (Tierwürfel) taken off a card must be on the board. Cards missing
    # in the catalog are skipped here; check_state reports them.
    expected = 0
    for entry in player["active_cards"]:
        if entry["card"] in cards:
            total = len(cards[entry["card"]]["points"])
            expected += total - entry["cubes_left"]
            if not 1 <= entry["cubes_left"] <= total:
                errors.append(
                    f"{name}: {entry['card']} hat {entry['cubes_left']} übrige Tierwürfel, "
                    f"möglich sind 1 bis {total}"
                )
    expected += sum(len(cards[key]["points"]) for key in player["completed_cards"] if key in cards)
    if expected != len(cubes):
        errors.append(f"{name}: {len(cubes)} Tierwürfel auf dem Plan, laut Tierkarten müssten es {expected} sein")
    return errors
