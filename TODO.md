# boardgame-harmonies -- TODO

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

## Charter

- Forward-looking only -- concrete, startable work: tasks specified well enough that next-session-me can begin within ten minutes, plus investigation items, test specs, and scratchpad ideas awaiting promotion or deletion.
- Items are unordered within their theme sections; open questions are marked _Needs investigation_ in the bullet.
- When an item is completed, record its durable outcome in `HISTORY.md` during the same session while the evidence and rationale are fresh, then strike it through in `TODO.md` with a concise handover note.
- Retain struck-through items through the next session because `TODO.md` is included in the standard filesdump while `HISTORY.md` normally is not; at the end of that next session, remove the already-archived items from `TODO.md`. Strategic direction, ordering, and milestones live in `GOALS.md` -- anything that needs a strategy discussion before it is actionable goes there.
- Architecture and contracts live in `README.md`.

---

## Moves

- **`select` and `cube`.** As with the tokens: first examples in `tests/examples.txt`, then the code in `language.py` and `game.py`. A token can count for several cubes, see "Kombinationen" in the rulebook. A cube needs its habitat only at the moment it is placed.

## Rules

- **Compare with the rulebook** (`docs/`). The rule checks come from rule summaries on the web, not from the rulebook itself. Check the legal stacks in `check.py` and the number of tokens per color. In `GLOSSARY.md`, confirm or correct the terms marked "Vorschlag". Also check how the Nature's Spirit cards score: the ram and the lion match the examples in the English rulebook, the other eight are read in the same way.
- **Points for landscapes, side A** (phase 3). Collect the scoring rules from the rulebook, with one small example per landscape. The examples become the first tests.

## Done in the last session

- ~~**Card catalog:** all 32 animal cards from photos.~~ Compared with the real cards. Contract in `README.md`, section 5.
- ~~**Nature's Spirit cards:** all 10 in the catalog.~~ The drawing is in `data/cards.svg`. They are not part of a game state yet, see "Later" in `GOALS.md`.
- ~~**Where do the drawings live?**~~ Every SVG is next to its TOML file; `images/` is gone.
- ~~**Play a game with tokens.**~~ `make play`. The language and the rules are described by `tests/examples.txt`.
- ~~**Players side by side.**~~ The cards are below the board of their player, two per row.
- ~~**Check and draw a game state.**~~ `make render` and `make cards`.
- ~~**Project structure:** package, tests, `Makefile`, docs.~~ The package is called `boardgame_harmonies`, with an underscore, because Python cannot import a name with a hyphen.
