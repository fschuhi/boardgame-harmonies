# boardgame-harmonies -- TODO

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

## Charter

- Forward-looking only -- concrete, startable work: tasks specified well enough that next-session-me can begin within ten minutes, plus investigation items, test specs, and scratchpad ideas awaiting promotion or deletion.
- Items are unordered within their theme sections; open questions are marked _Needs investigation_ in the bullet.
- When an item is completed, record its durable outcome in `HISTORY.md` during the same session while the evidence and rationale are fresh, then strike it through in `TODO.md` with a concise handover note.
- Retain struck-through items through the next session because `TODO.md` is included in the standard filesdump while `HISTORY.md` normally is not; at the end of that next session, remove the already-archived items from `TODO.md`. Strategic direction, ordering, and milestones live in `GOALS.md` -- anything that needs a strategy discussion before it is actionable goes there.
- Architecture and contracts live in `README.md`.

---

## Drawings

- **Where do the drawings live?** _To decide._ Today `start.svg` is next to `games/start.toml`, but `cards.svg` is in `images/`, away from `data/cards.toml`. Suggestion: every SVG is next to its TOML file, so `cards.svg` moves to `data/` and `images/` disappears. Affects the default of `cards` in `__main__.py`, the `Makefile` and the `README.md`.
- **Players side by side.** Today `render_state` in `draw.py` draws the two players below each other, which makes the drawing long. Each board is 376 wide, so two of them need only a little more than the current width of 796. The active and completed cards go below the board of their player, two per row.

## Rules

- **Compare with the rulebook** (`docs/`). The rule checks come from rule summaries on the web, not from the rulebook itself. Check the legal stacks in `check.py` and the number of tokens per color. In `GLOSSARY.md`, confirm or correct the terms marked "Vorschlag".
- **Points for landscapes, side A** (phase 3). Collect the scoring rules from the rulebook, with one small example per landscape. The examples become the first tests.

## Done in the last session

- ~~**Card catalog:** all 32 animal cards from photos.~~ Compared with the real cards. Contract in `README.md`, section 5.
- ~~**Check and draw a game state.**~~ `make render` and `make cards`.
- ~~**Project structure:** package, tests, `Makefile`, docs.~~ The package is called `boardgame_harmonies`, with an underscore, because Python cannot import a name with a hyphen.
