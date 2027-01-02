"""Finds habitats (Lebensräume) on a personal board, in every orientation (Ausrichtung).

A habitat can be turned in steps of 60 degrees. Mirrored habitats need no extra care: for all
cards they look like one of the turned ones, see test_habitat.py.
"""

from typing import Any

from boardgame_harmonies.check import expand

# The position of a cell relative to another one: steps to the lower right, steps down.
# In these coordinates, unlike in A1, B2, ..., turning by 60 degrees is a simple formula.
Offset = tuple[int, int]

# A habitat seen from the cell with the cube: for each cell its offset and the stacks that are allowed on it.
Orientation = dict[Offset, list[tuple[str, ...]]]


def position(cell: str) -> Offset:
    """The position of a cell, seen from A1."""
    column = "ABCDE".index(cell[0])
    return column, (int(cell[1:]) - 1 - column) // 2


def orientations(habitat: list[dict[str, Any]]) -> list[Orientation]:
    """The habitat in its six orientations."""
    cube_column, cube_row = next(position(entry["at"]) for entry in habitat if entry.get("cube"))
    orientation: Orientation = {}
    for entry in habitat:
        column, row = position(entry["at"])
        orientation[column - cube_column, row - cube_row] = expand(entry["stack"])

    result: list[Orientation] = []
    for _ in range(6):
        result.append(orientation)
        orientation = {(-row, column + row): stacks for (column, row), stacks in orientation.items()}
    return result


def habitat_fits(habitat: list[dict[str, Any]], cells: dict[str, list[str]], cube_cell: str) -> bool:
    """Whether the habitat is on the board in any orientation, with its cube on `cube_cell`."""
    stacks_at = {position(cell): tuple(stack) for cell, stack in cells.items()}
    column, row = position(cube_cell)
    return any(
        all(stacks_at.get((column + dx, row + dy)) in stacks for (dx, dy), stacks in orientation.items())
        for orientation in orientations(habitat)
    )
