# boardgame-harmonies - Makefile

# --- Python (the system Python creates the venv and runs the filesdump tool) ---
PYTHON ?= python3
VENV_DIR = .venv
VENV_PYTHON = $(VENV_DIR)/bin/python

# --- Tree (folders not shown in the project tree) ---
TREE_IGNORE = node_modules|dist|build|.git|.idea|.vscode|.venv|__pycache__|.pytest_cache|*.egg-info|tmp

# --- Phony targets ---
.PHONY: setup test
.PHONY: cards render play
.PHONY: patch commit-hash
.PHONY: showtree gentree filesdump filesdump-detailed
.PHONY: help

# --- Development ---
setup: ## Create .venv and install the package (editable) and the dev tools
	$(PYTHON) -m venv $(VENV_DIR)
	$(VENV_PYTHON) -m pip install --quiet --upgrade pip
	$(VENV_PYTHON) -m pip install --quiet -r requirements.txt -e .
	@echo "Setup complete"

test: ## Run the tests
	$(VENV_PYTHON) -m pytest

# --- Drawings ---
# The game state that `make render` draws; the SVG is written next to it
STATE ?= games/start.toml

cards: ## Draw the card catalog to data/cards.svg
	$(VENV_PYTHON) -m boardgame_harmonies cards

render: ## Draw a game state: make render STATE=games/start.toml
	$(VENV_PYTHON) -m boardgame_harmonies render $(STATE)

# --- Play ---
GAME ?= games/probepartie.txt

play: ## Play a line: make play STEP="nimm 3: grün A1" (without STEP: only draw)
	@$(VENV_PYTHON) -m boardgame_harmonies play $(GAME) $(if $(STEP),"$(STEP)")

# --- Collaboration ---
patch: ## Apply all *.patch files in the repo root, then move them to tmp/applied-patches/
	@ls *.patch >/dev/null 2>&1 || { echo "No *.patch files in the repo root"; exit 1; }
	git apply --check *.patch
	git apply *.patch
	@mkdir -p tmp/applied-patches
	mv *.patch tmp/applied-patches/

commit-hash: ## Copy the current commit hash to the clipboard, for the start of a session
	@printf 'Commit hash: `%s`' "$$(git rev-parse --short HEAD)" | pbcopy
	@echo "Commit hash copied to clipboard"

# --- Project Documentation ---
showtree: ## Display the project structure
	@tree --dirsfirst -I "$(TREE_IGNORE)" -L 3

gentree: ## Save the project structure to tmp/project_tree.txt
	@mkdir -p tmp
	@tree --dirsfirst -I "$(TREE_IGNORE)" > tmp/project_tree.txt
	@echo "Project tree saved to tmp/project_tree.txt"

filesdump: gentree ## Create a context dump for LLMs from manifest.lst
	@test -f manifest.lst || { echo "Error: manifest.lst not found"; exit 1; }
	$(PYTHON) tools/concat_files.py manifest.lst > tmp/filesdump.txt
	@echo "Filesdump created at tmp/filesdump.txt"

filesdump-detailed: gentree ## Create a context dump for LLMs, with per-file size details
	@test -f manifest.lst || { echo "Error: manifest.lst not found"; exit 1; }
	$(PYTHON) tools/concat_files.py --detailed --sort manifest.lst > tmp/filesdump.txt
	@echo "Filesdump created at tmp/filesdump.txt"

# --- Help ---
help: ## Show this help message
	@echo "harmonies - Available targets:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "Common workflows:"
	@echo "  make setup             - Once, and after changes to requirements.txt or pyproject.toml"
	@echo "  make test              - Before every commit"
	@echo "  make play STEP=...     - Play the next line of games/probepartie.txt, or of another game with GAME=..."
	@echo "  make render            - Draw games/start.toml, or another state with STATE=..."
	@echo "  make cards             - Draw the card catalog"
	@echo "  make commit-hash       - Start of a session: commit hash to the clipboard"
	@echo "  make patch             - Apply the patches from a session"
