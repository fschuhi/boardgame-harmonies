# boardgame-harmonies -- History

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

- The resolved-work record: what was built and when (note date, or have the points in roughly reverse-chronological order).
- This is the trophy case -- kept in the repo, **often left out of the per-session filesdump** (so it no longer rides along every session).
- For _forward_ work see `TODO.md`; for direction see `GOALS.md`; for the architecture as it stands see `README.md`.
- See "Workflow for the Whole Session (CRITICAL)" in `LLM_INSTRUCTIONS.md` for the interplay between `TODO.md` and this file.

---

- **2026-12-31:** Project structure: package `boardgame_harmonies` with `check.py`, `draw.py` and `__main__.py`, first tests for the rule checks, `make setup`, `make test`, `make cards` and `make render`, and the project docs.
- **2026-12-30:** Card catalog with all 32 animal cards (Tierkarten), read from six photos and compared with the real cards. First drawings: all cards, and the setup for 2 players.
- **2026-12-30:** The ideas the project is built on: game state + move = new game state, coordinates with continuous heights (A1, B2, A3, ...), and stacks written from bottom to top.
