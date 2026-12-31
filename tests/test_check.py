"""Tests for the rule checks. They use the real card catalog and the real example state."""

import tomllib
from pathlib import Path
from typing import Any

import pytest

from boardgame_harmonies.check import CELLS, check_cards, check_spirit_cards, check_state, expand

ROOT = Path(__file__).parent.parent


@pytest.fixture
def cards() -> dict[str, Any]:
    return tomllib.loads((ROOT / "data/cards.toml").read_text(encoding="utf-8"))["cards"]


@pytest.fixture
def spirit_cards() -> dict[str, Any]:
    return tomllib.loads((ROOT / "data/cards.toml").read_text(encoding="utf-8"))["spirit_cards"]


@pytest.fixture
def state() -> dict[str, Any]:
    return tomllib.loads((ROOT / "games/start.toml").read_text(encoding="utf-8"))


# --- Valid data ---


def test_side_a_has_23_cells() -> None:
    assert len(CELLS) == 23
    assert "C5" in CELLS and "B4" in CELLS
    assert "C2" not in CELLS and "B3" not in CELLS


def test_catalog_is_complete_and_valid(cards: dict[str, Any]) -> None:
    assert len(cards) == 32
    assert check_cards(cards) == []


def test_spirit_cards_are_complete_and_valid(spirit_cards: dict[str, Any]) -> None:
    assert len(spirit_cards) == 10
    assert check_spirit_cards(spirit_cards) == []


def test_start_is_valid(state: dict[str, Any], cards: dict[str, Any]) -> None:
    assert check_state(state, cards) == []


def test_state_with_placed_cube_is_valid(state: dict[str, Any], cards: dict[str, Any]) -> None:
    player = state["players"]["left"]
    player["cells"] = {"A1": ["green"], "B2": ["brown", "green"]}
    player["cubes"] = ["B2"]
    player["active_cards"] = [{"card": "koala", "cubes_left": 3}]
    assert check_state(state, cards) == []


def test_expand_resolves_one_of_these() -> None:
    assert expand([["grey", "brown"], "red"]) == [("grey", "red"), ("brown", "red")]


# --- Errors in the catalog ---


def test_points_must_increase(cards: dict[str, Any]) -> None:
    cards["boar"]["points"] = [4, 13, 8]
    assert check_cards(cards) == ["Karte boar: Punkte steigen nicht an"]


def test_habitat_needs_one_cube(cards: dict[str, Any]) -> None:
    cards["boar"]["habitat"][0]["cube"] = True
    assert check_cards(cards) == ["Karte boar: braucht genau ein Feld mit Würfel"]


@pytest.mark.parametrize(
    "entry, message",
    [
        ({"points": 4}, "Naturgeist ram: jede Wertung braucht entweder stack oder group"),
        ({"stack": ["yellow", "red"], "points": 4}, "Naturgeist ram: Stapel ['yellow', 'red'] ist nicht erlaubt"),
        ({"group": "tree", "min_size": 1, "points": 4}, "Naturgeist ram: Gruppen von tree gibt es nicht"),
        (
            {"group": "field", "min_size": 3, "max_size": 2, "points": 4},
            "Naturgeist ram: Größe der Gruppe ist nicht möglich",
        ),
    ],
)
def test_illegal_scoring(spirit_cards: dict[str, Any], entry: dict[str, Any], message: str) -> None:
    spirit_cards["ram"]["scoring"] = [entry]
    assert check_spirit_cards(spirit_cards) == [message]


# --- Errors in a game state ---


@pytest.mark.parametrize(
    "cell, stack, message",
    [
        ("C2", ["blue"], "left: Feld C2 gibt es nicht"),
        ("A1", ["yellow", "red"], "left: Stapel ['yellow', 'red'] auf A1 ist nicht erlaubt"),
        ("A1", ["green", "brown"], "left: Stapel ['green', 'brown'] auf A1 ist nicht erlaubt"),
        ("A1", ["grey"] * 4, "left: Stapel ['grey', 'grey', 'grey', 'grey'] auf A1 ist nicht erlaubt"),
    ],
)
def test_illegal_cell(state: dict[str, Any], cards: dict[str, Any], cell: str, stack: list[str], message: str) -> None:
    state["players"]["left"]["cells"] = {cell: stack}
    assert check_state(state, cards) == [message]


def test_token_set_needs_three_tokens(state: dict[str, Any], cards: dict[str, Any]) -> None:
    state["central_board"]["1"] = ["green", "grey"]
    assert check_state(state, cards) == ["Dreierset 1: hat 2 statt 3 Steine"]


def test_cubes_must_match_cards(state: dict[str, Any], cards: dict[str, Any]) -> None:
    state["players"]["left"]["active_cards"] = [{"card": "koala", "cubes_left": 3}]
    assert check_state(state, cards) == ["left: 0 Tierwürfel auf dem Plan, laut Tierkarten müssten es 1 sein"]


def test_at_most_four_active_cards(state: dict[str, Any], cards: dict[str, Any]) -> None:
    keys = ["wolf", "koala", "crow", "bat", "ray"]
    state["players"]["left"]["active_cards"] = [{"card": key, "cubes_left": len(cards[key]["points"])} for key in keys]
    assert check_state(state, cards) == ["left: mehr als 4 Tierkarten in Arbeit"]


def test_card_exists_only_once(state: dict[str, Any], cards: dict[str, Any]) -> None:
    state["players"]["left"]["active_cards"] = [{"card": "boar", "cubes_left": 3}]
    assert check_state(state, cards) == ["Karte boar kommt 2-mal vor"]


def test_not_more_tokens_than_in_the_game(state: dict[str, Any], cards: dict[str, Any]) -> None:
    # 4 red tokens are on the central board, 12 more make 16 of 15
    state["players"]["left"]["cells"] = {cell: ["red"] for cell in CELLS[:12]}
    assert check_state(state, cards) == ["16 Steine in red, es gibt nur 15"]
