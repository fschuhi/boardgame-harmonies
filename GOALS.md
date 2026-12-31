# boardgame-harmonies -- Goals and Roadmap

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

**Charter:** This file answers: where is the project going, in what order, and what happens next. It holds the strategic vision, the phased roadmap, and goals that need a strategy discussion before they are actionable. The _Current Session Pointer_ below is the single canonical "where we are / what's next" -- keep it to a few lines, update it, don't grow it; `FIRST_PROMPT.md` sends the reader here first. Concrete, startable work lives in `TODO.md`; the resolved-work record lives in `HISTORY.md` (on the heap, out of the per-session dump); architecture and contracts live in `README.md`.

---

## 📍 Current Session Pointer

**Where we are:** The project structure stands. The catalog of all 32 animal cards (Tierkarten) and the 10 Nature's Spirit cards (Naturgeister) is complete, and a game state (Spielstand) can be checked and drawn (`make render`, `make cards`). The rule checks have tests, all green.

**What's next:** One small step from `TODO.md` first: draw the two players side by side. Then discuss how a move (Zug) is written down (Roadmap, phase 2).

---

## 🎯 Strategic vision

Two beginners learn to play Harmonies well, with you as a companion who explains well. This is less about explaining the rules and more about concrete situations: which token set (Dreierset) to take, what the alternatives are, and what a good strategy looks like. The first real game is an open learning game (offene Lernpartie): both players think aloud, and you help both of them.

Two ideas carry the project:

- **Game state + move = new game state.** A photo is needed only at the start and to compare now and then. In between, a move is written down, and the program works out the new game state. An alternative is simply a move we try out.
- **A game can be replayed.** Every game becomes a Markdown page on GitHub, with one section per move: the drawing and a short comment.

---

## Roadmap

**Phase 1 -- See the table (nearly done).** Card catalog, game state, rule checks, drawings. Open: the small step in the _Current Session Pointer_.

**Phase 2 -- Moves.** Write down a move and let the program work out the new game state. To discuss first:

- How is a move written down, so that it is quick to type at the table? It holds the chosen token set, the cells for its three tokens, and optionally the animal card taken and the animal cubes (Tierwürfel) placed.
- Drawing new tokens from the pouch (Beutel) and a new card for the display (Auslage) is chance. How does it get into the game?
- How is a whole game stored: one file with the start and all moves, or one game state per move?

**Phase 3 -- Points.** Count the points of a player: landscapes (Landschaften) and animal cards.

**Phase 4 -- The open learning game.** The first real game with all of the above. This is the milestone the first three phases work towards.

**Phase 5 -- Replay.** Turn a stored game into the Markdown page with its drawings.

**Later, in no particular order**

- Work out all possible moves and their points, as a basis for advice. Most points now is not always the best move, so this supports the conversation and does not replace it.
- The Nature's Spirit cards in a game state, and their points. The learning games are played without them, to concentrate on the basic moves.
- Side B of the personal boards, with its islands (Inseln).
- A local LLM reads the photos.
- Other board games in repos of their own (`boardgame-...`). We generalize only when there is a second game.
