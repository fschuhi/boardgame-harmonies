"""Draws game states and animal cards (Tierkarten) as SVG.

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
PLAYER_NAMES: dict[str, str] = {"left": "Linker Spieler", "right": "Rechter Spieler"}

# Size of a drawn card, and the gap between two cards
CARD_W, CARD_H = 140, 176
CARD_GAP = 12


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


def draw_cube(x: float, y: float, scale: float) -> str:
    """An animal cube (Tierwürfel); (x, y) is the center of the surface it stands on."""
    edge = 9 * scale

    def face(corners: list[tuple[float, float]], fill: str) -> str:
        points = "".join(f"{x + dx*edge:.1f},{y + dy*edge:.1f} " for dx, dy in corners)
        return f'<path d="M{points}Z" fill="{fill}" stroke="#8a3d08" stroke-width=".6"/>'

    return (
        face([(0, -1.5), (1, -1), (0, -0.5), (-1, -1)], "#ffb066")
        + face([(-1, -1), (0, -0.5), (0, 0.5), (-1, 0)], "#f08228")
        + face([(1, -1), (0, -0.5), (0, 0.5), (1, 0)], "#cf6414")
    )


def draw_cells(x: float, y: float, radius: float, cells: list[DrawnCell], labels: bool) -> str:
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
            out.append(draw_cube(cx, base - len(stack) * 12 * scale, scale))
    if labels:
        for cell, stack, _ in cells:
            cx, cy = position[cell]
            # On occupied cells to the left of the stack, where nothing covers it
            out.append(
                text(cx - (31 if stack else 0), cy + 4, cell, 9 if stack else 12, anchor="middle", fill="#6f5f47")
            )
    return "".join(out)


def draw_card(x: float, y: float, card: dict[str, Any], placed: int = 0) -> str:
    """An animal card; the first `placed` point values are filled in as reached."""
    habitat = card["habitat"]
    cube_color = COLORS[next(c["stack"][-1] for c in habitat if c.get("cube"))][0]
    out = [
        f'<rect x="{x}" y="{y}" width="{CARD_W}" height="{CARD_H}" rx="8" fill="#fffdf8" stroke="#b7a384"/>',
        f'<rect x="{x+8}" y="{y+29}" width="{CARD_W-16}" height="4" rx="2" fill="{cube_color}"/>',
        text(x + CARD_W / 2, y + 21, card["name_de"], 14, "bold", "middle"),
    ]

    points = card["points"]
    for i, value in enumerate(points):
        cx = x + CARD_W / 2 + (i - (len(points) - 1) / 2) * 25
        done = i < placed
        out.append(
            f'<circle cx="{cx:.1f}" cy="{y+50}" r="11" stroke="#d2691e" ' f'fill="{"#f08228" if done else "#fff"}"/>'
        )
        out.append(text(cx, y + 54.5, value, 12, "bold", "middle"))

    radius = 24
    columns = ["ABCDE".index(c["at"][0]) for c in habitat]
    rows = [int(c["at"][1:]) for c in habitat]
    middle_x = (min(columns) + max(columns)) / 2 * 1.5 * radius
    middle_y = ((min(rows) + max(rows)) / 2 - 1) * radius * sqrt(3) / 2
    cells = [(c["at"], c["stack"], c.get("cube", False)) for c in habitat]
    out.append(draw_cells(x + CARD_W / 2 - middle_x, y + 122 - middle_y, radius, cells, False))
    return "".join(out)


def draw_card_row(x: float, y: float, entries: list[tuple[str, int]], cards: dict[str, Any]) -> tuple[str, int]:
    """Cards side by side, five per row. Returns the drawing and its height.

    entries: for each card its key in the catalog and the number of cubes placed
    """
    if not entries:
        return text(x, y + 14, "noch keine", 13, fill="#8b7d68"), 26
    parts = [
        draw_card(x + i % 5 * (CARD_W + CARD_GAP), y + i // 5 * (CARD_H + CARD_GAP), cards[key], placed)
        for i, (key, placed) in enumerate(entries)
    ]
    return "".join(parts), ((len(entries) - 1) // 5 + 1) * (CARD_H + CARD_GAP)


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
    """The whole game state (Spielstand), all parts below each other."""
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
    drawing, height = draw_card_row(left, y, [(k, 0) for k in state["card_display"]["cards"]], cards)
    out.append(drawing)
    y += height + 28

    for name, player in state["players"].items():
        turn = " (am Zug)" if name == state["active_player"] else ""
        heading(PLAYER_NAMES.get(name, name) + turn)
        cells = [(c, player["cells"].get(c, []), c in player["cubes"]) for c in CELLS]
        out.append(f'<rect x="{left}" y="{y}" width="376" height="400" rx="18" fill="#d9c39c"/>')
        out.append(draw_cells(left + 68, y + 66, 40, cells, True))
        y += 400 + 28

        heading("Tierkarten in Arbeit", 14)
        active = [(e["card"], len(cards[e["card"]]["points"]) - e["cubes_left"]) for e in player["active_cards"]]
        drawing, height = draw_card_row(left, y, active, cards)
        out.append(drawing)
        y += height + 16

        heading("Abgeschlossene Tierkarten", 14)
        completed = [(k, len(cards[k]["points"])) for k in player["completed_cards"]]
        drawing, height = draw_card_row(left, y, completed, cards)
        out.append(drawing)
        y += height + 34

    return document(left * 2 + 5 * CARD_W + 4 * CARD_GAP, y - 10, "".join(out))


def render_cards(cards: dict[str, Any]) -> str:
    """All animal cards in the order of the catalog, six per row."""
    out = [
        draw_card(20 + i % 6 * (CARD_W + CARD_GAP), 20 + i // 6 * (CARD_H + CARD_GAP), card)
        for i, card in enumerate(cards.values())
    ]
    rows = (len(cards) + 5) // 6
    return document(40 + 6 * CARD_W + 5 * CARD_GAP, 28 + rows * (CARD_H + CARD_GAP), "".join(out))
