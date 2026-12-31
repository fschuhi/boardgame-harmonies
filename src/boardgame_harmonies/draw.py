"""Draws game states and the card catalog as SVG.

Every draw_* function returns a piece of SVG as text; the render_* functions return a complete file.
The texts in the drawings are German.
"""

from html import escape
from math import sqrt
from typing import Any

from boardgame_harmonies.check import CELLS

# A token (Spielstein) of a habitat can be a list of colors: "one of these".
Token = str | list[str]

# A cell (Feld) to draw: its name, its stack from bottom to top, and whether it has a cube (Tierwürfel).
DrawnCell = tuple[str, list[Token], bool]

# For each color: top and rim of the token
COLORS: dict[str, tuple[str, str]] = {
    "blue": ("#3f93b5", "#2b6c88"),
    "grey": ("#8d8d95", "#66666e"),
    "brown": ("#94583b", "#6d3f29"),
    "green": ("#a3b83c", "#788a26"),
    "yellow": ("#f6c544", "#cf9a1f"),
    "red": ("#d9414e", "#a62a36"),
}
# Top, left and right side of a cube: animal cubes are orange, Nature's Spirit cubes are clear
ANIMAL_CUBE = ("#ffb066", "#f08228", "#cf6414")
SPIRIT_CUBE = ("#ffffff", "#e9e4ec", "#cfc6d4")

# The stack that stands for each landscape whose groups are scored
GROUP_STACKS: dict[str, list[Token]] = {
    "field": ["yellow"],
    "water": ["blue"],
    "building": [["grey", "brown", "red"], "red"],
}
PLAYER_NAMES: dict[str, str] = {"left": "Linker Spieler", "right": "Rechter Spieler"}

# Size of a drawn card, and the gap between two cards
CARD_W, CARD_H = 140, 176
CARD_GAP = 12
SPIRIT_CARD_H = 210

# Size of a drawn personal board (persönlicher Spielplan), and the gap between two players
BOARD_W, BOARD_H = 376, 400
PLAYER_GAP = 28


def text(
    x: float,
    y: float,
    content: str | int,
    size: int = 13,
    weight: str = "normal",
    anchor: str = "start",
    fill: str = "#3b342b",
) -> str:
    """A line of text; (x, y) is on its baseline."""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" fill="{fill}">{escape(str(content))}</text>'
    )


def draw_token(x: float, y: float, token: Token, scale: float) -> str:
    """A token; (x, y) is the center of its underside."""
    rx, ry, h = 24 * scale, 13 * scale, 12 * scale
    if isinstance(token, list):
        top, side = COLORS["red"][0], "url(#any)"
    else:
        top, side = COLORS[token]
    return (
        f'<path d="M{x-rx:.1f},{y-h:.1f} V{y:.1f} A{rx:.1f},{ry:.1f} 0 0 0 {x+rx:.1f},{y:.1f} '
        f'V{y-h:.1f} Z" fill="{side}"/>'
        f'<ellipse cx="{x:.1f}" cy="{y-h:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{top}" '
        f'stroke="#fff" stroke-opacity=".55" stroke-width="{scale:.1f}"/>'
    )


def draw_cube(x: float, y: float, scale: float, cube_colors: tuple[str, str, str]) -> str:
    """A cube; (x, y) is the center of the surface it stands on."""
    edge = 9 * scale
    top, left, right = cube_colors

    def face(corners: list[tuple[float, float]], fill: str) -> str:
        points = "".join(f"{x + dx*edge:.1f},{y + dy*edge:.1f} " for dx, dy in corners)
        return f'<path d="M{points}Z" fill="{fill}" stroke="#8a3d08" stroke-width=".6"/>'

    return (
        face([(0, -1.5), (1, -1), (0, -0.5), (-1, -1)], top)
        + face([(-1, -1), (0, -0.5), (0, 0.5), (-1, 0)], left)
        + face([(1, -1), (0, -0.5), (0, 0.5), (1, 0)], right)
    )


def draw_cells(
    x: float,
    y: float,
    radius: float,
    cells: list[DrawnCell],
    labels: bool,
    cube_colors: tuple[str, str, str] = ANIMAL_CUBE,
) -> str:
    """Hexagons with their stacks; (x, y) is the center of cell A1."""
    half = radius * sqrt(3) / 2
    scale = radius / 40
    position = {c: (x + "ABCDE".index(c[0]) * 1.5 * radius, y + (int(c[1:]) - 1) * half) for c, _, _ in cells}
    out: list[str] = []
    for cell, _, _ in cells:
        cx, cy = position[cell]
        corners = [(1, 0), (0.5, 1), (-0.5, 1), (-1, 0), (-0.5, -1), (0.5, -1)]
        points = " ".join(f"{cx + dx*radius:.1f},{cy + dy*half:.1f}" for dx, dy in corners)
        out.append(f'<polygon points="{points}" fill="#f6ebdc" stroke="#b7a384" stroke-width="1.2"/>')
    # From top to bottom, so that stacks in front cover the ones behind
    for cell, stack, cube in sorted(cells, key=lambda c: int(c[0][1:])):
        cx, cy = position[cell]
        base = cy + 8 * scale
        for level, token in enumerate(stack):
            out.append(draw_token(cx, base - level * 12 * scale, token, scale))
        if cube:
            out.append(draw_cube(cx, base - len(stack) * 12 * scale, scale, cube_colors))
    if labels:
        for cell, stack, _ in cells:
            cx, cy = position[cell]
            # On occupied cells to the left of the stack, where nothing covers it
            out.append(
                text(cx - (31 if stack else 0), cy + 4, cell, 9 if stack else 12, anchor="middle", fill="#6f5f47")
            )
    return "".join(out)


def draw_card_frame(x: float, y: float, height: float, card: dict[str, Any]) -> str:
    """The empty card with its name, and a line in the color of the token the cube goes on."""
    color = COLORS[next(entry["stack"][-1] for entry in card["habitat"] if entry.get("cube"))][0]
    return (
        f'<rect x="{x}" y="{y}" width="{CARD_W}" height="{height}" rx="8" fill="#fffdf8" stroke="#b7a384"/>'
        f'<rect x="{x+8}" y="{y+29}" width="{CARD_W-16}" height="4" rx="2" fill="{color}"/>'
        + text(x + CARD_W / 2, y + 21, card["name_de"], 14, "bold", "middle")
    )


def draw_points(cx: float, cy: float, points: int, reached: bool = False) -> str:
    """A number of points in a circle, filled in if the points are reached."""
    fill = "#f08228" if reached else "#fff"
    return f'<circle cx="{cx:.1f}" cy="{cy}" r="11" stroke="#d2691e" fill="{fill}"/>' + text(
        cx, cy + 4.5, points, 12, "bold", "middle"
    )


def draw_habitat(cx: float, cy: float, habitat: list[dict[str, Any]], cube_colors: tuple[str, str, str]) -> str:
    """A habitat (Lebensraum) with its center at (cx, cy)."""
    radius = 24
    columns = ["ABCDE".index(entry["at"][0]) for entry in habitat]
    rows = [int(entry["at"][1:]) for entry in habitat]
    middle_x = (min(columns) + max(columns)) / 2 * 1.5 * radius
    middle_y = ((min(rows) + max(rows)) / 2 - 1) * radius * sqrt(3) / 2
    cells = [(entry["at"], entry["stack"], entry.get("cube", False)) for entry in habitat]
    return draw_cells(cx - middle_x, cy - middle_y, radius, cells, False, cube_colors)


def draw_card(x: float, y: float, card: dict[str, Any], placed: int = 0) -> str:
    """An animal card (Tierkarte); the first `placed` point values are filled in as reached."""
    out = [draw_card_frame(x, y, CARD_H, card)]
    points = card["points"]
    for i, value in enumerate(points):
        cx = x + CARD_W / 2 + (i - (len(points) - 1) / 2) * 25
        out.append(draw_points(cx, y + 50, value, i < placed))
    out.append(draw_habitat(x + CARD_W / 2, y + 122, card["habitat"], ANIMAL_CUBE))
    return "".join(out)


def draw_spirit_card(x: float, y: float, spirit_card: dict[str, Any]) -> str:
    """A Nature's Spirit card (Naturgeist): for each kind of scoring what counts, and below it the points."""
    out = [draw_card_frame(x, y, SPIRIT_CARD_H, spirit_card)]
    scoring = spirit_card["scoring"]
    for i, entry in enumerate(scoring):
        cx = x + CARD_W / 2 + (i - (len(scoring) - 1) / 2) * (62 if "group" in entry else 40)
        stack = GROUP_STACKS[entry["group"]] if "group" in entry else entry["stack"]
        for level, token in enumerate(stack):
            out.append(draw_token(cx, y + 65 - level * 6, token, 0.5))
        if "group" in entry:
            out.append(text(cx, y + 84, group_size(entry), 10, anchor="middle"))
        out.append(draw_points(cx, y + 100, entry["points"]))
    out.append(draw_habitat(x + CARD_W / 2, y + 158, spirit_card["habitat"], SPIRIT_CUBE))
    return "".join(out)


def group_size(entry: dict[str, Any]) -> str:
    """The size of a scored group in words, e.g. "Gruppe 1-2" or "Gruppe ab 3"."""
    if "max_size" in entry:
        return f"Gruppe {entry['min_size']}-{entry['max_size']}"
    return f"Gruppe ab {entry['min_size']}"


def draw_card_rows(
    x: float, y: float, per_row: int, entries: list[tuple[str, int]], cards: dict[str, Any]
) -> tuple[str, int]:
    """Cards side by side, `per_row` in each row. Returns the drawing and its height.

    entries: for each card its key in the catalog and the number of cubes placed
    """
    if not entries:
        return text(x, y + 14, "noch keine", 13, fill="#8b7d68"), 26
    parts = [
        draw_card(x + i % per_row * (CARD_W + CARD_GAP), y + i // per_row * (CARD_H + CARD_GAP), cards[key], placed)
        for i, (key, placed) in enumerate(entries)
    ]
    return "".join(parts), ((len(entries) - 1) // per_row + 1) * (CARD_H + CARD_GAP)


def draw_player(
    x: float, y: float, name: str, player: dict[str, Any], is_active: bool, hand: list[str], cards: dict[str, Any]
) -> tuple[str, float]:
    """The area of one player: the board, and below it the cards. Returns the drawing and its height.

    hand: tokens that are taken, but not placed yet. They are drawn above the board.
    """
    top = y
    title = PLAYER_NAMES.get(name, name) + (" (am Zug)" if is_active else "")
    cells = [(cell, player["cells"].get(cell, []), cell in player["cubes"]) for cell in CELLS]
    out = [
        text(x, y, title, 18, "bold"),
        f'<rect x="{x}" y="{y+14}" width="{BOARD_W}" height="{BOARD_H}" rx="18" fill="#d9c39c"/>',
        draw_cells(x + 68, y + 80, 40, cells, True),
    ]
    for i, token in enumerate(reversed(hand)):
        out.append(draw_token(x + BOARD_W - 18 - i * 34, y + 1, token, 0.6))
    y += 14 + BOARD_H + 28

    active = [
        (entry["card"], len(cards[entry["card"]]["points"]) - entry["cubes_left"]) for entry in player["active_cards"]
    ]
    completed = [(key, len(cards[key]["points"])) for key in player["completed_cards"]]
    for heading, entries in [("Tierkarten in Arbeit", active), ("Abgeschlossene Tierkarten", completed)]:
        out.append(text(x, y, heading, 14, "bold"))
        drawing, height = draw_card_rows(x, y + 14, 2, entries, cards)
        out.append(drawing)
        y += 14 + height + 16
    return "".join(out), y - top


def document(width: float, height: float, body: str) -> str:
    """A complete SVG file around the drawings in `body`."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height:.0f}" '
        f'width="{width}" height="{height:.0f}" font-family="Helvetica, Arial, sans-serif">'
        '<defs><linearGradient id="any">'
        f'<stop offset=".33" stop-color="{COLORS["grey"][1]}"/>'
        f'<stop offset=".33" stop-color="{COLORS["red"][1]}"/>'
        f'<stop offset=".67" stop-color="{COLORS["red"][1]}"/>'
        f'<stop offset=".67" stop-color="{COLORS["brown"][1]}"/>'
        "</linearGradient></defs>"
        f'<rect width="100%" height="100%" fill="#fbf6ec"/>{body}</svg>\n'
    )


def render_state(state: dict[str, Any], cards: dict[str, Any]) -> str:
    """The whole game state (Spielstand): the common parts on top, below them the players side by side."""
    left, y = 24, 38
    out: list[str] = []

    def heading(content: str, size: int = 18) -> None:
        """Write a heading and move y below it."""
        nonlocal y
        out.append(text(left, y, content, size, "bold"))
        y += 14

    heading("Gemeinsamer Spielplan")
    for i, (number, token_set) in enumerate(state["central_board"].items()):
        x = left + i * (CARD_W + CARD_GAP)
        out.append(f'<rect x="{x}" y="{y}" width="{CARD_W}" height="104" rx="14" fill="#3d3833"/>')
        out.append(text(x + 12, y + 21, number, 14, "bold", fill="#fff"))
        for token, (dx, dy) in zip(token_set, [(70, 48), (40, 84), (100, 84)]):
            out.append(draw_token(x + dx, y + dy, token, 1))
    y += 104 + 38

    heading("Auslage")
    drawing, height = draw_card_rows(left, y, 5, [(k, 0) for k in state["card_display"]["cards"]], cards)
    out.append(drawing)
    y += height + 28

    height = 0.0
    for i, (name, player) in enumerate(state["players"].items()):
        x = left + i * (BOARD_W + PLAYER_GAP)
        is_active = name == state["active_player"]
        hand = state.get("turn", {}).get("hand", []) if is_active else []
        drawing, player_height = draw_player(x, y, name, player, is_active, hand, cards)
        out.append(drawing)
        height = max(height, player_height)
    y += height + 20

    return document(left * 2 + 2 * BOARD_W + PLAYER_GAP, y, "".join(out))


def render_cards(cards: dict[str, Any], spirit_cards: dict[str, Any]) -> str:
    """The card catalog: the animal cards, six per row, and below them the Nature's Spirit cards, four per row.

    Both are in the order of the catalog, which follows the photos.
    """
    out = [
        draw_card(20 + i % 6 * (CARD_W + CARD_GAP), 20 + i // 6 * (CARD_H + CARD_GAP), card)
        for i, card in enumerate(cards.values())
    ]
    y = 20 + (len(cards) + 5) // 6 * (CARD_H + CARD_GAP) + 26
    out.append(text(20, y, "Naturgeister", 18, "bold"))
    y += 14
    for i, spirit_card in enumerate(spirit_cards.values()):
        out.append(
            draw_spirit_card(20 + i % 4 * (CARD_W + CARD_GAP), y + i // 4 * (SPIRIT_CARD_H + CARD_GAP), spirit_card)
        )
    y += (len(spirit_cards) + 3) // 4 * (SPIRIT_CARD_H + CARD_GAP)
    return document(40 + 6 * CARD_W + 5 * CARD_GAP, y + 8, "".join(out))
