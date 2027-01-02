"""Tests for finding habitats on the board. They go through all animal cards and Nature's Spirit cards."""

from typing import Any

import pytest

from boardgame_harmonies.check import CELLS
from boardgame_harmonies.habitat import Offset, Orientation, habitat_fits, orientations, position

CELL_AT: dict[Offset, str] = {position(cell): cell for cell in CELLS}


@pytest.fixture
def habitats(cards: dict[str, Any], spirit_cards: dict[str, Any]) -> list[list[dict[str, Any]]]:
    return [card["habitat"] for card in (cards | spirit_cards).values()]


def put_on_board(orientation: Orientation, cube_cell: str, choice: int) -> dict[str, list[str]] | None:
    """The cells of a board with only this habitat on it, or None if it does not fit on the board."""
    column, row = position(cube_cell)
    cells: dict[str, list[str]] = {}
    for (dx, dy), stacks in orientation.items():
        cell = CELL_AT.get((column + dx, row + dy))
        if cell is None:
            return None
        cells[cell] = list(stacks[choice % len(stacks)])
    return cells


def test_position_is_different_for_every_cell() -> None:
    assert len(CELL_AT) == len(CELLS)


def test_neighbors_of_c5() -> None:
    """The neighbors are the six cells listed in README.md, and turning moves each to the next."""
    column, row = position("C5")
    offset = (0, -1)
    neighbors = []
    for _ in range(6):
        neighbors.append(CELL_AT[column + offset[0], row + offset[1]])
        offset = (-offset[1], offset[0] + offset[1])
    assert neighbors == ["C3", "D4", "D6", "C7", "B6", "B4"]


def test_every_habitat_is_found_everywhere(habitats: list[list[dict[str, Any]]]) -> None:
    """In every orientation, on every cell where it fits on the board, on every base of a building."""
    for habitat in habitats:
        for orientation in orientations(habitat):
            for cube_cell in CELLS:
                for choice in range(3):
                    cells = put_on_board(orientation, cube_cell, choice)
                    if cells is not None:
                        assert habitat_fits(habitat, cells, cube_cell)


def test_every_cell_of_a_habitat_counts(habitats: list[list[dict[str, Any]]]) -> None:
    """If one stack is missing, or has a different height, the habitat is not found."""
    for habitat in habitats:
        cells = next(
            cells for orientation in orientations(habitat) if (cells := put_on_board(orientation, "C5", 0)) is not None
        )
        for cell in cells:
            without = {other: stack for other, stack in cells.items() if other != cell}
            assert not habitat_fits(habitat, without, "C5")
            assert not habitat_fits(habitat, without | {cell: ["brown"]}, "C5")


def test_mirrored_habitats_are_turned_ones(habitats: list[list[dict[str, Any]]]) -> None:
    for habitat in habitats:
        turned = orientations(habitat)
        for orientation in turned:
            assert {(dy, dx): stacks for (dx, dy), stacks in orientation.items()} in turned
