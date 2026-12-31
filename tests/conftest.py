"""Fixtures for all tests: the real card catalog."""

import tomllib
from pathlib import Path
from typing import Any

import pytest

CARDS_FILE = Path(__file__).parent.parent / "data/cards.toml"


@pytest.fixture
def cards() -> dict[str, Any]:
    return tomllib.loads(CARDS_FILE.read_text(encoding="utf-8"))["cards"]


@pytest.fixture
def spirit_cards() -> dict[str, Any]:
    return tomllib.loads(CARDS_FILE.read_text(encoding="utf-8"))["spirit_cards"]
