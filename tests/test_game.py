"""Tests for what the examples do not cover: stacks that need several turns, limits, and the game file."""

from typing import Any

import pytest

from boardgame_harmonies.check import CELLS, LEGAL_STACKS, TOKEN_COUNT, check_state
from boardgame_harmonies.game import RuleError, apply_line, empty_state, explain_illegal_token, play_line, replay
from boardgame_harmonies.language import NewCard, NewTokens, parse_line
from test_examples import SETUP


@pytest.fixture
def lines() -> list[str]:
    """The setup of a game, from examples.txt."""
    return list(SETUP)


def test_setup_is_a_valid_state(lines: list[str], cards: dict[str, Any]) -> None:
    state = replay(lines, cards)
    assert state["turn"]["phase"] == "turn"
    assert check_state(state, cards) == []


def test_only_legal_stacks_can_be_placed(lines: list[str], cards: dict[str, Any]) -> None:
    """Try every color on every legal stack, and compare with the list in check.py."""
    state = replay(lines, cards)
    state["turn"].update(pulled=True, hand=list(TOKEN_COUNT))
    for stack in LEGAL_STACKS | {()}:
        state["players"]["left"]["cells"] = {"A1": list(stack)} if stack else {}
        for color in TOKEN_COUNT:
            if (*stack, color) in LEGAL_STACKS:
                assert apply_line(state, f"place {color} A1", cards)
            else:
                with pytest.raises(RuleError):
                    apply_line(state, f"place {color} A1", cards)


@pytest.mark.parametrize(
    "stack, color, reason",
    [
        (["grey", "grey", "grey"], "grey", "Ein Berg ist höchstens 3 Steine hoch"),
        (["brown", "brown"], "brown", "Ein Baumstamm ist höchstens 2 Steine hoch"),
        (["grey", "grey"], "red", "Rot darf nur auf einen einzelnen Stein"),
        (["red"], "grey", "Grau auf Rot geht nicht"),
    ],
)
def test_reason_for_illegal_token(stack: list[str], color: str, reason: str) -> None:
    assert explain_illegal_token(stack, color) == reason


def test_no_token_on_a_cube(lines: list[str], cards: dict[str, Any]) -> None:
    state = replay([*lines, "nimm 5"], cards)
    state["players"]["left"].update(cells={"A1": ["brown"]}, cubes=["A1"])
    with pytest.raises(RuleError, match="Auf A1 liegt schon ein Tierwürfel"):
        apply_line(state, "lege rot A1", cards)


def test_not_more_tokens_than_in_the_game(cards: dict[str, Any]) -> None:
    state = empty_state()
    state["players"]["right"]["cells"] = {cell: ["red"] for cell in CELLS[:14]}
    with pytest.raises(RuleError, match="So viele Steine in Rot gibt es nicht"):
        apply_line(state, "neu rot rot blau", cards)


def test_card_exists_only_once(cards: dict[str, Any]) -> None:
    with pytest.raises(RuleError, match="Ente ist schon im Spiel"):
        replay(["neu Ente", "neu duck"], cards)


def test_tokens_and_card_in_one_line(cards: dict[str, Any]) -> None:
    assert parse_line("new: brown grey gelb, Koala", cards) == [
        NewTokens(("brown", "grey", "yellow")),
        NewCard("koala"),
    ]


def test_umlauts_can_be_written_out(cards: dict[str, Any]) -> None:
    assert parse_line("neu Kraehe", cards) == parse_line("NEU KRÄHE", cards) == [NewCard("crow")]


def test_undo_keeps_comments(cards: dict[str, Any]) -> None:
    assert play_line(["neu Ente", "# Notiz"], "undo", cards) == ["# Notiz"]
    with pytest.raises(RuleError, match="nichts"):
        play_line(["# Notiz"], "undo", cards)


def test_error_in_a_game_file_names_the_line(cards: dict[str, Any]) -> None:
    with pytest.raises(RuleError, match=r"Zeile 3 \(nimm 1\)"):
        replay(["# Titel", "neu Ente", "nimm 1"], cards)


def test_last_cube_completes_the_card(lines: list[str], cards: dict[str, Any]) -> None:
    state = replay(lines, cards)
    player = state["players"]["left"]
    player["cells"] = {"A1": ["yellow"], "B2": ["grey"] * 3, "A3": ["yellow"], "B4": ["grey"] * 3}
    player["active_cards"] = [{"card": "eagle", "cubes_left": 2}]
    state["card_display"]["cards"].remove("eagle")
    state = apply_line(state, "würfel Adler B2", cards)
    assert state["players"]["left"]["active_cards"] == [{"card": "eagle", "cubes_left": 1}]
    state = apply_line(state, "würfel Adler B4", cards)
    assert state["players"]["left"]["active_cards"] == []
    assert state["players"]["left"]["completed_cards"] == ["eagle"]
    assert check_state(state, cards) == []


def test_at_most_four_active_cards(lines: list[str], cards: dict[str, Any]) -> None:
    state = replay(lines, cards)
    state["players"]["left"]["active_cards"] = [
        {"card": key, "cubes_left": len(cards[key]["points"])} for key in ("wolf", "koala", "crow", "bat")
    ]
    with pytest.raises(RuleError, match="schon 4 Tierkarten in Arbeit"):
        apply_line(state, "wähle Ente", cards)
