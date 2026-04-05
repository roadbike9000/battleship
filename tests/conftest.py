"""Shared pytest fixtures for the Battleship test suite.

Fixtures defined here are automatically available to all tests
in the tests/ directory without needing to import them.
"""

import pytest
import sys
import os

# Make sure the project root is on the path so tests can import battleship
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from battleship import Ship, Board, HumanPlayer, ComputerPlayer


@pytest.fixture
def small_ship() -> Ship:
    """Return a Ship with size 2 (smallest ship, easiest to sink in tests)."""
    return Ship("Patrol Boat", 2)


@pytest.fixture
def large_ship() -> Ship:
    """Return a Ship with size 5 (largest ship, hardest to sink in tests)."""
    return Ship("Carrier", 5)


@pytest.fixture
def sunk_ship() -> Ship:
    """Return a Ship that has already been fully hit and sunk."""
    ship = Ship("Destroyer", 3)
    ship.hit()
    ship.hit()
    ship.hit()
    return ship


@pytest.fixture
def empty_board() -> Board:
    """Return a fresh, empty 10x10 Board."""
    return Board()


@pytest.fixture
def human_player() -> HumanPlayer:
    """Return a HumanPlayer instance named 'Jeff'."""
    return HumanPlayer("Jeff")
