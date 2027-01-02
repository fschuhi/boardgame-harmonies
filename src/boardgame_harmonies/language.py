"""The language the players write their steps in, e.g. "nimm 3: grün A1, green B2".

One line of text becomes one or more steps. German and English words can be mixed, upper and
lower case do not matter, and neither do colons and commas. This module only knows the words;
whether a step is allowed is decided in game.py.
"""

import difflib
import re
import unicodedata
from dataclasses import dataclass
from typing import Any

from boardgame_harmonies.check import CELLS


class LanguageError(Exception):
    """A line that cannot be understood. The message is in German, for the players."""


@dataclass(frozen=True)
class Pull:
    """Take a token set (Dreierset) from the central board."""

    number: str


@dataclass(frozen=True)
class Place:
    """Place a token (Spielstein) from the hand on a cell."""

    color: str
    cell: str


@dataclass(frozen=True)
class Select:
    """Take an animal card (Tierkarte) from the card display (Auslage)."""

    card: str


@dataclass(frozen=True)
class PlaceCube:
    """Place an animal cube (Tierwürfel) from a card on a cell."""

    card: str
    cell: str


@dataclass(frozen=True)
class End:
    """End the turn."""


@dataclass(frozen=True)
class NewTokens:
    """Fill the first empty place of the central board with tokens from the pouch (Beutel)."""

    colors: tuple[str, ...]


@dataclass(frozen=True)
class NewCard:
    """Add an animal card to the card display."""

    card: str


Step = Pull | Place | Select | PlaceCube | End | NewTokens | NewCard

COMMANDS: dict[str, str] = {
    "pull": "pull",
    "nimm": "pull",
    "place": "place",
    "lege": "place",
    "select": "select",
    "wähle": "select",
    "cube": "cube",
    "würfel": "cube",
    "end": "end",
    "ende": "end",
    "new": "new",
    "neu": "new",
    "undo": "undo",
    "zurück": "undo",
}

COLOR_WORDS: dict[str, str] = {
    "blue": "blue",
    "blau": "blue",
    "grey": "grey",
    "gray": "grey",
    "grau": "grey",
    "brown": "brown",
    "braun": "brown",
    "green": "green",
    "grün": "green",
    "yellow": "yellow",
    "gelb": "yellow",
    "red": "red",
    "rot": "red",
}


def normalize(word: str) -> str:
    """Make spellings equal: "GRÜN", "grün" and "gruen" are the same word."""
    word = unicodedata.normalize("NFC", word).casefold()
    for umlaut, replacement in (("ä", "ae"), ("ö", "oe"), ("ü", "ue")):
        word = word.replace(umlaut, replacement)
    return word


def look_up(word: str, meanings: dict[str, str]) -> str:
    """Return the meaning of a word, or raise a LanguageError that suggests a similar word."""
    spellings = {normalize(known): known for known in meanings}
    if normalize(word) in spellings:
        return meanings[spellings[normalize(word)]]
    similar = difflib.get_close_matches(normalize(word), spellings, n=1)
    hint = f', meinst du "{spellings[similar[0]]}"?' if similar else ""
    raise LanguageError(f'"{word}" kenne ich nicht{hint}')


def is_undo(line: str) -> bool:
    """Whether the line takes back the last line (undo, zurück)."""
    return normalize(line.strip()) in {normalize(word) for word, command in COMMANDS.items() if command == "undo"}


def parse_line(line: str, cards: dict[str, Any]) -> list[Step]:
    """Translate one line into its steps."""
    words = re.sub(r"[:,]", " ", line).split()
    if not words:
        raise LanguageError("Die Zeile ist leer")
    command, rest = look_up(words[0], COMMANDS), words[1:]
    if command == "pull":
        return parse_pull(rest)
    if command == "place":
        if not rest:
            raise LanguageError("Welcher Stein kommt wohin? Zum Beispiel: lege grün A1")
        return parse_places(rest)
    if command == "select":
        if len(rest) != 1:
            raise LanguageError("Welche Tierkarte? Zum Beispiel: wähle Ente")
        return [Select(look_up(rest[0], card_words(cards)))]
    if command == "cube":
        if len(rest) != 2:
            raise LanguageError("Welches Tier kommt wohin? Zum Beispiel: würfel Ente C3")
        return [PlaceCube(look_up(rest[0], card_words(cards)), parse_cell(rest[1]))]
    if command == "new":
        return parse_new(rest, cards)
    if rest:
        raise LanguageError(f'Nach "{words[0]}" darf nichts mehr kommen')
    if command == "undo":
        raise LanguageError(f'"{words[0]}" ist kein Schritt einer Partie')
    return [End()]


def parse_pull(words: list[str]) -> list[Step]:
    """The number of a token set, and optionally where its tokens go."""
    if not words or words[0] not in {"1", "2", "3", "4", "5"}:
        raise LanguageError("Welches Dreierset? Zum Beispiel: nimm 3")
    return [Pull(words[0]), *parse_places(words[1:])]


def parse_places(words: list[str]) -> list[Step]:
    """Pairs of a color and a cell."""
    steps: list[Step] = []
    for i in range(0, len(words), 2):
        color = look_up(words[i], COLOR_WORDS)
        if i + 1 == len(words):
            raise LanguageError(f'Auf welches Feld kommt "{words[i]}"?')
        steps.append(Place(color, parse_cell(words[i + 1])))
    return steps


def parse_cell(word: str) -> str:
    cell = word.upper()
    if cell not in CELLS:
        raise LanguageError(f"Feld {cell} gibt es nicht")
    return cell


def card_words(cards: dict[str, Any]) -> dict[str, str]:
    """The English and German names of the animal cards."""
    return {key: key for key in cards} | {card["name_de"]: key for key, card in cards.items()}


def parse_new(words: list[str], cards: dict[str, Any]) -> list[Step]:
    """Three colors for the central board, animal cards for the card display, or both."""
    if not words:
        raise LanguageError("Was ist neu? Zum Beispiel: neu braun grau gelb")
    colors: list[str] = []
    new_cards: list[Step] = []
    for word in words:
        meaning = look_up(word, COLOR_WORDS | card_words(cards))
        if meaning in cards:
            new_cards.append(NewCard(meaning))
        else:
            colors.append(meaning)
    if colors and len(colors) != 3:
        raise LanguageError(f"Es müssen 3 Steine sein, nicht {len(colors)}")
    return ([NewTokens(tuple(colors))] if colors else []) + new_cards
