"""Command line of boardgame_harmonies. Run it in the project folder:

    python -m boardgame_harmonies render games/start.toml     writes games/start.svg
    python -m boardgame_harmonies cards                       writes data/cards.svg

The card catalog is looked up in data/cards.toml, relative to the folder the command is
started from. The data is checked first; if there are errors, nothing is written.
"""

import argparse
import sys
import tomllib
from pathlib import Path
from typing import Any

from boardgame_harmonies.check import check_cards, check_spirit_cards, check_state
from boardgame_harmonies.draw import render_cards, render_state

CARDS_FILE = Path("data/cards.toml")


def read_toml(path: Path) -> dict[str, Any]:
    """Read a TOML file, or stop with a message if that is not possible."""
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"Datei {path} nicht gefunden. Bitte im Projektordner starten.")
    except tomllib.TOMLDecodeError as error:
        sys.exit(f"Datei {path} ist kein gültiges TOML: {error}")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="boardgame_harmonies", description="Zeichnet Harmonies als SVG.")
    commands = parser.add_subparsers(dest="command", required=True)
    render = commands.add_parser("render", help="einen Spielstand zeichnen")
    render.add_argument("state", type=Path, help="Spielstand, z.B. games/start.toml")
    render.add_argument("-o", "--output", type=Path, help="SVG-Datei (sonst neben dem Spielstand)")
    sheet = commands.add_parser("cards", help="alle Tierkarten und Naturgeister zeichnen")
    sheet.add_argument("-o", "--output", type=Path, default=Path("data/cards.svg"), help="SVG-Datei")
    return parser.parse_args()


def main() -> None:
    args = parse_arguments()
    catalog = read_toml(CARDS_FILE)
    cards, spirit_cards = catalog["cards"], catalog["spirit_cards"]
    errors = check_cards(cards) + check_spirit_cards(spirit_cards)
    state: dict[str, Any] = {}
    if args.command == "render":
        state = read_toml(args.state)
        errors += check_state(state, cards)
    if errors:
        sys.exit("Fehler gefunden:\n" + "\n".join(f"  - {error}" for error in errors))

    if args.command == "render":
        output, svg = args.output or args.state.with_suffix(".svg"), render_state(state, cards)
    else:
        output, svg = args.output, render_cards(cards, spirit_cards)
    output.write_text(svg, encoding="utf-8")
    print(f"{output} geschrieben")


if __name__ == "__main__":
    main()
