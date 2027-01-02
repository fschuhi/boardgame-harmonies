"""Plays the examples in examples.txt, which also describes their format."""

from pathlib import Path
from typing import Any

import pytest

from boardgame_harmonies.game import RuleError, play_line, replay
from boardgame_harmonies.language import COLOR_WORDS, LanguageError, card_words

EXAMPLES_FILE = Path(__file__).with_name("examples.txt")
PLAYERS = {"links": "left", "rechts": "right"}


def read_examples() -> dict[str, list[str]]:
    """The lines of each example, by title."""
    examples: dict[str, list[str]] = {}
    title = ""
    for line in EXAMPLES_FILE.read_text(encoding="utf-8").splitlines():
        if line.startswith("=="):
            title = line[2:].strip()
            examples[title] = []
        elif line.strip() and not line.startswith("#"):
            examples[title].append(line.strip())
    return examples


EXAMPLES = read_examples()
SETUP = EXAMPLES.pop("Aufbau")


def check_expectation(expectation: str, state: dict[str, Any], cards: dict[str, Any]) -> None:
    what, _, value = expectation.partition(":")
    what = what.strip()
    if what == "am Zug":
        assert state["active_player"] == PLAYERS[value.strip()]
        return
    words = [] if value.strip() == "leer" else value.split()
    left_player = state["players"]["left"]
    if what == "Würfel":
        assert left_player["cubes"] == words
        return
    if what == "In Arbeit":
        assert [entry["card"] for entry in left_player["active_cards"]] == [card_words(cards)[word] for word in words]
        return
    if what == "Hand":
        actual = state["turn"]["hand"]
    elif what.startswith("Set "):
        actual = state["central_board"][what.removeprefix("Set ")]
    else:
        actual = left_player["cells"].get(what, [])
    assert actual == [COLOR_WORDS[word] for word in words], what


@pytest.mark.parametrize("title", EXAMPLES)
def test_example(title: str, cards: dict[str, Any]) -> None:
    lines = list(SETUP)
    for line in EXAMPLES[title]:
        if line.startswith("="):
            check_expectation(line[1:], replay(lines, cards), cards)
        elif " -> " in line:
            step, reason = line.split(" -> ")
            with pytest.raises((LanguageError, RuleError)) as error:
                play_line(lines, step, cards)
            assert reason in str(error.value)
        else:
            lines = play_line(lines, line, cards)
