"""Zeichnet Spielstände und Tierkarten von Harmonies als SVG.

Aufruf (Python 3.11 oder neuer, keine weiteren Pakete nötig):

    python harmonies.py render start.toml     schreibt start.svg
    python harmonies.py cards                 schreibt cards.svg (alle Tierkarten)

Mit -o NAME.svg lässt sich ein anderer Dateiname angeben. Vor dem Zeichnen
wird geprüft, ob die Daten den Regeln entsprechen; bei Fehlern entsteht
keine Datei.
"""

import argparse
import sys
import tomllib
from collections import Counter
from html import escape
from math import sqrt
from pathlib import Path

CARDS_FILE = Path(__file__).with_name("cards.toml")

# Alle Felder von Seite A: A, C, E auf ungeraden Höhen, B und D auf geraden.
CELLS = [f"{c}{r}" for r in range(1, 10) for c in ("ACE" if r % 2 else "BD")]

# So viele Spielsteine gibt es je Farbe im ganzen Spiel.
TOKEN_COUNT = {"blue": 23, "grey": 23, "brown": 21, "green": 19, "yellow": 19, "red": 15}

LEGAL_STACKS = {
    ("blue",), ("yellow",), ("green",),
    ("grey",), ("grey", "grey"), ("grey", "grey", "grey"),
    ("brown",), ("brown", "brown"),
    ("brown", "green"), ("brown", "brown", "green"),
    ("red",), ("grey", "red"), ("brown", "red"), ("red", "red"),
}

# Je Farbe: Oberseite und Rand des Spielsteins
COLORS = {
    "blue": ("#3f93b5", "#2b6c88"),
    "grey": ("#8d8d95", "#66666e"),
    "brown": ("#94583b", "#6d3f29"),
    "green": ("#a3b83c", "#788a26"),
    "yellow": ("#f6c544", "#cf9a1f"),
    "red": ("#d9414e", "#a62a36"),
}
PLAYER_NAMES = {"left": "Linker Spieler", "right": "Rechter Spieler"}


# ---------- Prüfen ----------

def check_cards(cards):
    """Liefert eine Liste der Fehler im Kartenkatalog."""
    errors = []
    for key, card in cards.items():
        points, habitat = card["points"], card["habitat"]
        if points != sorted(set(points)):
            errors.append(f"Karte {key}: Punkte steigen nicht an")
        if sum(cell.get("cube", False) for cell in habitat) != 1:
            errors.append(f"Karte {key}: braucht genau ein Feld mit Tierwürfel")
        for cell in habitat:
            if cell["at"] not in CELLS:
                errors.append(f"Karte {key}: Feld {cell['at']} gibt es nicht")
            for stack in expand(cell["stack"]):
                if stack not in LEGAL_STACKS:
                    errors.append(f"Karte {key}: Stapel {stack} ist nicht erlaubt")
    return errors


def expand(stack):
    """Löst "eine davon"-Listen auf und liefert alle möglichen Stapel."""
    result = [()]
    for token in stack:
        options = token if isinstance(token, list) else [token]
        result = [s + (o,) for s in result for o in options]
    return result


def check_state(state, cards):
    """Liefert eine Liste der Fehler im Spielstand."""
    errors = []
    tokens = Counter()
    if state["side"] != "A":
        errors.append("Bisher wird nur Seite A unterstützt")
    if state["active_player"] not in state["players"]:
        errors.append(f"Spieler {state['active_player']} gibt es nicht")

    for number, group in state["central_board"].items():
        tokens.update(group)
        if len(group) not in (0, 3):
            errors.append(f"Dreierset {number}: hat {len(group)} statt 3 Steine")

    used = Counter(state["card_display"]["cards"])
    for name, player in state["players"].items():
        for cell, stack in player["cells"].items():
            tokens.update(stack)
            if cell not in CELLS:
                errors.append(f"{name}: Feld {cell} gibt es nicht")
            if tuple(stack) not in LEGAL_STACKS:
                errors.append(f"{name}: Stapel {stack} auf {cell} ist nicht erlaubt")
        for cell in player["cubes"]:
            if cell not in player["cells"]:
                errors.append(f"{name}: Tierwürfel auf leerem Feld {cell}")
        if len(player["cubes"]) != len(set(player["cubes"])):
            errors.append(f"{name}: mehr als ein Tierwürfel auf einem Feld")
        if len(player["active_cards"]) > 4:
            errors.append(f"{name}: mehr als 4 Tierkarten in Arbeit")

        placed = 0
        for entry in player["active_cards"]:
            used[entry["card"]] += 1
            if entry["card"] in cards:
                total = len(cards[entry["card"]]["points"])
                placed += total - entry["cubes_left"]
                if not 1 <= entry["cubes_left"] <= total:
                    errors.append(f"{name}: {entry['card']} hat {entry['cubes_left']} "
                                  f"übrige Tierwürfel, möglich sind 1 bis {total}")
        for key in player["completed_cards"]:
            used[key] += 1
            if key in cards:
                placed += len(cards[key]["points"])
        if placed != len(player["cubes"]):
            errors.append(f"{name}: {len(player['cubes'])} Tierwürfel auf dem Plan, "
                          f"laut Tierkarten müssten es {placed} sein")

    for key, count in used.items():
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


# ---------- Zeichnen ----------

def text(x, y, content, size=13, weight="normal", anchor="start", fill="#3b342b"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{escape(str(content))}</text>')


def draw_token(x, y, token, scale):
    """Ein Spielstein; (x, y) ist die Mitte seiner Unterseite."""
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


def draw_cube(x, y, scale):
    """Ein Tierwürfel; (x, y) ist die Mitte der Fläche, auf der er steht."""
    a = 9 * scale
    def face(points, fill):
        return f'<path d="M{points}Z" fill="{fill}" stroke="#8a3d08" stroke-width=".6"/>'
    p = lambda dx, dy: f"{x + dx*a:.1f},{y + dy*a:.1f} "
    return (face(p(0, -1.5) + p(1, -1) + p(0, -.5) + p(-1, -1), "#ffb066")
            + face(p(-1, -1) + p(0, -.5) + p(0, .5) + p(-1, 0), "#f08228")
            + face(p(1, -1) + p(0, -.5) + p(0, .5) + p(1, 0), "#cf6414"))


def draw_cells(x, y, radius, cells, labels):
    """Zeichnet Sechsecke mit Stapeln; (x, y) ist die Mitte von Feld A1.

    cells: Liste aus (Feld, Stapel, Tierwürfel ja/nein)
    """
    half = radius * sqrt(3) / 2
    scale = radius / 40
    position = {c: (x + "ABCDE".index(c[0]) * 1.5 * radius, y + (int(c[1:]) - 1) * half)
                for c, _, _ in cells}
    out = []
    for cell, _, _ in cells:
        cx, cy = position[cell]
        corners = [(1, 0), (.5, 1), (-.5, 1), (-1, 0), (-.5, -1), (.5, -1)]
        points = " ".join(f"{cx + dx*radius:.1f},{cy + dy*half:.1f}" for dx, dy in corners)
        out.append(f'<polygon points="{points}" fill="#f6ebdc" stroke="#b7a384" stroke-width="1.2"/>')
    # Von oben nach unten, damit vordere Stapel die hinteren verdecken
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
            # Bei belegten Feldern links neben den Stapel, dort wird nichts verdeckt
            out.append(text(cx - (31 if stack else 0), cy + 4, cell, 9 if stack else 12,
                            anchor="middle", fill="#6f5f47"))
    return "".join(out)


CARD_W, CARD_H = 140, 176


def draw_card(x, y, card, placed=0):
    """Eine Tierkarte; die ersten `placed` Punktwerte sind bereits erreicht."""
    habitat = card["habitat"]
    cube_color = COLORS[next(c["stack"][-1] for c in habitat if c.get("cube"))][0]
    out = [f'<rect x="{x}" y="{y}" width="{CARD_W}" height="{CARD_H}" rx="8" fill="#fffdf8" '
           f'stroke="#b7a384"/>',
           f'<rect x="{x+8}" y="{y+29}" width="{CARD_W-16}" height="4" rx="2" fill="{cube_color}"/>',
           text(x + CARD_W/2, y + 21, card["name_de"], 14, "bold", "middle")]

    points = card["points"]
    for i, value in enumerate(points):
        cx = x + CARD_W/2 + (i - (len(points) - 1) / 2) * 25
        done = i < placed
        out.append(f'<circle cx="{cx:.1f}" cy="{y+50}" r="11" stroke="#d2691e" '
                   f'fill="{"#f08228" if done else "#fff"}"/>')
        out.append(text(cx, y + 54.5, value, 12, "bold", "middle"))

    radius = 24
    columns = ["ABCDE".index(c["at"][0]) for c in habitat]
    rows = [int(c["at"][1:]) for c in habitat]
    middle_x = (min(columns) + max(columns)) / 2 * 1.5 * radius
    middle_y = ((min(rows) + max(rows)) / 2 - 1) * radius * sqrt(3) / 2
    cells = [(c["at"], c["stack"], c.get("cube", False)) for c in habitat]
    out.append(draw_cells(x + CARD_W/2 - middle_x, y + 122 - middle_y, radius, cells, False))
    return "".join(out)


def draw_card_row(x, y, entries, cards):
    """Karten nebeneinander; entries: Liste aus (Kartenname, erreichte Punktwerte)."""
    if not entries:
        return text(x, y + 14, "noch keine", 13, fill="#8b7d68"), 26
    parts = [draw_card(x + i % 5 * (CARD_W + 12), y + i // 5 * (CARD_H + 12), cards[key], placed)
             for i, (key, placed) in enumerate(entries)]
    return "".join(parts), ((len(entries) - 1) // 5 + 1) * (CARD_H + 12)


def document(width, height, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height:.0f}" '
        f'width="{width}" height="{height:.0f}" font-family="Helvetica, Arial, sans-serif">'
        '<defs><linearGradient id="any">'
        f'<stop offset=".33" stop-color="{COLORS["grey"][1]}"/>'
        f'<stop offset=".33" stop-color="{COLORS["red"][1]}"/>'
        f'<stop offset=".67" stop-color="{COLORS["red"][1]}"/>'
        f'<stop offset=".67" stop-color="{COLORS["brown"][1]}"/>'
        '</linearGradient></defs>'
        f'<rect width="100%" height="100%" fill="#fbf6ec"/>{body}</svg>\n'
    )


def render_state(state, cards):
    """Der ganze Spielstand als SVG, alle Teile untereinander."""
    left, y, out = 24, 38, []

    def heading(content, size=18):
        nonlocal y
        out.append(text(left, y, content, size, "bold"))
        y += 14

    heading("Gemeinsamer Spielplan")
    for i, (number, group) in enumerate(state["central_board"].items()):
        x = left + i * (CARD_W + 12)
        out.append(f'<rect x="{x}" y="{y}" width="{CARD_W}" height="104" rx="14" fill="#3d3833"/>')
        out.append(text(x + 12, y + 21, number, 14, "bold", fill="#fff"))
        for token, (dx, dy) in zip(group, [(70, 48), (40, 84), (100, 84)]):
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
        active = [(e["card"], len(cards[e["card"]]["points"]) - e["cubes_left"])
                  for e in player["active_cards"]]
        drawing, height = draw_card_row(left, y, active, cards)
        out.append(drawing)
        y += height + 16

        heading("Abgeschlossene Tierkarten", 14)
        completed = [(k, len(cards[k]["points"])) for k in player["completed_cards"]]
        drawing, height = draw_card_row(left, y, completed, cards)
        out.append(drawing)
        y += height + 34

    return document(left * 2 + 5 * CARD_W + 4 * 12, y - 10, "".join(out))


def render_cards(cards):
    """Alle Tierkarten in der Reihenfolge des Katalogs, sechs je Zeile."""
    out = [draw_card(20 + i % 6 * (CARD_W + 12), 20 + i // 6 * (CARD_H + 12), card)
           for i, card in enumerate(cards.values())]
    rows = (len(cards) + 5) // 6
    return document(40 + 6 * CARD_W + 5 * 12, 28 + rows * (CARD_H + 12), "".join(out))


# ---------- Kommandozeile ----------

def main():
    parser = argparse.ArgumentParser(description="Zeichnet Harmonies als SVG.")
    commands = parser.add_subparsers(dest="command", required=True)
    render = commands.add_parser("render", help="einen Spielstand zeichnen")
    render.add_argument("state", type=Path, help="Spielstand, z.B. start.toml")
    render.add_argument("-o", "--output", type=Path)
    sheet = commands.add_parser("cards", help="alle Tierkarten zeichnen")
    sheet.add_argument("-o", "--output", type=Path, default=Path("cards.svg"))
    args = parser.parse_args()

    cards = tomllib.loads(CARDS_FILE.read_text(encoding="utf-8"))["cards"]
    errors = check_cards(cards)
    if args.command == "render":
        state = tomllib.loads(args.state.read_text(encoding="utf-8"))
        errors += check_state(state, cards)
    if errors:
        sys.exit("Fehler gefunden:\n" + "\n".join(f"  - {e}" for e in errors))

    if args.command == "render":
        output, svg = args.output or args.state.with_suffix(".svg"), render_state(state, cards)
    else:
        output, svg = args.output, render_cards(cards)
    output.write_text(svg, encoding="utf-8")
    print(f"{output} geschrieben")


if __name__ == "__main__":
    main()
