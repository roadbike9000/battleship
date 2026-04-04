"""Unit tests for the Ship class.

These tests verify that a Ship initializes correctly,
registers hits properly, and accurately reports whether
it has been sunk.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from battleship import Ship


class TestShipInitialization:
    """Tests that verify a Ship is created with the correct default values."""

    def test_ship_has_correct_name(self, small_ship: Ship) -> None:
        """A ship should store the name passed to it on creation."""
        assert small_ship.name == "Patrol Boat"

    def test_ship_has_correct_size(self, small_ship: Ship) -> None:
        """A ship should store the size passed to it on creation."""
        assert small_ship.size == 2

    def test_ship_starts_with_zero_hits(self, small_ship: Ship) -> None:
        """A newly created ship should have zero hits — it hasn't been touched yet."""
        assert small_ship.hits == 0

    def test_new_ship_is_not_sunk(self, small_ship: Ship) -> None:
        """A brand new ship should not be sunk since it has no hits."""
        assert small_ship.is_sunk() is False


class TestShipHit:
    """Tests that verify the hit() method works correctly."""

    def test_hit_increments_hits_by_one(self, small_ship: Ship) -> None:
        """Calling hit() once should increase hits from 0 to 1."""
        small_ship.hit()
        assert small_ship.hits == 1

    def test_multiple_hits_accumulate(self, small_ship: Ship) -> None:
        """Calling hit() multiple times should accumulate correctly."""
        small_ship.hit()
        small_ship.hit()
        assert small_ship.hits == 2

    def test_hits_do_not_affect_other_ships(
        self, small_ship: Ship, large_ship: Ship
    ) -> None:
        """Hitting one ship should have no effect on another ship's hit count."""
        small_ship.hit()
        assert large_ship.hits == 0


class TestShipIsSunk:
    """Tests that verify is_sunk() returns the correct result in all scenarios."""

    def test_ship_not_sunk_before_enough_hits(self, small_ship: Ship) -> None:
        """A ship with fewer hits than its size should not be sunk."""
        small_ship.hit()
        assert small_ship.is_sunk() is False

    def test_ship_is_sunk_when_hits_equal_size(self, small_ship: Ship) -> None:
        """A ship should be sunk when hits exactly equals its size."""
        small_ship.hit()
        small_ship.hit()
        assert small_ship.is_sunk() is True

    def test_ship_is_sunk_when_hits_exceed_size(self, small_ship: Ship) -> None:
        """A ship should still be sunk even if it receives more hits than its size."""
        small_ship.hit()
        small_ship.hit()
        small_ship.hit()  # One extra hit beyond size
        assert small_ship.is_sunk() is True

    def test_large_ship_requires_more_hits_to_sink(self, large_ship: Ship) -> None:
        """A larger ship should require more hits before it is sunk."""
        for _ in range(4):
            large_ship.hit()
        assert large_ship.is_sunk() is False
        large_ship.hit()  # 5th hit — now it should be sunk
        assert large_ship.is_sunk() is True

    def test_sunk_ship_fixture_is_sunk(self, sunk_ship: Ship) -> None:
        """The pre-sunk fixture should already report as sunk."""
        assert sunk_ship.is_sunk() is True
