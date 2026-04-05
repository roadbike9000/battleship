"""Unit tests for the HuntTargetComputer class.

These tests verify that the hunt/target AI correctly switches
between random hunting and targeted guessing after a hit.
"""

import sys
import os

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from battleship import HuntTargetComputer, Board


@pytest.fixture
def ai() -> HuntTargetComputer:
    """Return a fresh HuntTargetComputer instance for each test."""
    return HuntTargetComputer("HAL")


class TestHuntTargetComputerInitialization:
    """Tests that verify HuntTargetComputer initializes with the correct state."""

    def test_starts_with_empty_hits(self, ai: HuntTargetComputer) -> None:
        """A new AI should have no recorded hits."""
        assert not ai.hits

    def test_starts_with_empty_target_queue(self, ai: HuntTargetComputer) -> None:
        """A new AI should have an empty target queue."""
        assert not ai.target_queue

    def test_inherits_100_unguessed_cells(self, ai: HuntTargetComputer) -> None:
        """AI should inherit the full 100-cell unguessed list from ComputerPlayer."""
        assert len(ai.unguessed) == 100

    def test_inherits_empty_guesses_set(self, ai: HuntTargetComputer) -> None:
        """AI should inherit an empty guesses set from Player."""
        assert not ai.guesses

    def test_inherits_board(self, ai: HuntTargetComputer) -> None:
        """AI should inherit a Board instance from Player."""
        assert isinstance(ai.board, Board)

    def test_has_correct_name(self, ai: HuntTargetComputer) -> None:
        """AI should store the name passed to it."""
        assert ai.name == "HAL"


class TestHuntMode:
    """Tests that verify the AI guesses correctly when in hunt mode."""

    def test_hunt_mode_returns_a_tuple(self, ai: HuntTargetComputer) -> None:
        """make_guess() should return a tuple when in hunt mode."""
        result = ai.make_guess()
        assert isinstance(result, tuple)

    def test_hunt_mode_returns_valid_row(self, ai: HuntTargetComputer) -> None:
        """make_guess() should return a row within 0-9."""
        row, _ = ai.make_guess()
        assert 0 <= row <= 9

    def test_hunt_mode_returns_valid_col(self, ai: HuntTargetComputer) -> None:
        """make_guess() should return a column within 0-9."""
        _, col = ai.make_guess()
        assert 0 <= col <= 9

    def test_hunt_mode_skips_already_guessed_cells(
        self, ai: HuntTargetComputer
    ) -> None:
        """make_guess() should not return a coordinate already in guesses."""
        ai.record_guess(0, 0)
        result = ai.make_guess()
        assert result != (0, 0)

    def test_hunt_mode_does_not_repeat_guesses(
        self, ai: HuntTargetComputer
    ) -> None:
        """Successive guesses in hunt mode should all be unique."""
        guesses = set()
        for _ in range(10):
            guess = ai.make_guess()
            ai.record_guess(*guess)
            guesses.add(guess)
        assert len(guesses) == 10


class TestRegisterHit:
    """Tests that verify register_hit() correctly updates hits and target queue."""

    def test_register_hit_adds_to_hits(self, ai: HuntTargetComputer) -> None:
        """register_hit() should add the coordinate to the hits list."""
        ai.register_hit(3, 5)
        assert (3, 5) in ai.hits

    def test_register_hit_adds_adjacent_cells_to_queue(
        self, ai: HuntTargetComputer
    ) -> None:
        """register_hit() should add all four adjacent cells to the target queue."""
        ai.register_hit(5, 5)
        assert (4, 5) in ai.target_queue  # up
        assert (6, 5) in ai.target_queue  # down
        assert (5, 4) in ai.target_queue  # left
        assert (5, 6) in ai.target_queue  # right

    def test_register_hit_on_edge_excludes_out_of_bounds(
        self, ai: HuntTargetComputer
    ) -> None:
        """register_hit() on a corner should not add out-of-bounds cells."""
        ai.register_hit(0, 0)
        # (-1, 0) and (0, -1) are out of bounds — should not be in queue
        for row, col in ai.target_queue:
            assert 0 <= row <= 9
            assert 0 <= col <= 9

    def test_register_hit_excludes_already_guessed_cells(
        self, ai: HuntTargetComputer
    ) -> None:
        """register_hit() should not add already-guessed cells to the queue."""
        ai.record_guess(4, 5)
        ai.register_hit(5, 5)
        assert (4, 5) not in ai.target_queue

    def test_register_hit_does_not_add_duplicates_to_queue(
        self, ai: HuntTargetComputer
    ) -> None:
        """Registering adjacent hits should not add duplicate cells to the queue."""
        ai.register_hit(5, 5)
        ai.register_hit(5, 6)
        # (5, 5) is adjacent to both hits but should only appear once
        assert ai.target_queue.count((5, 5)) <= 1


class TestTargetMode:
    """Tests that verify the AI correctly uses the target queue after a hit."""

    def test_target_mode_uses_queue_first(self, ai: HuntTargetComputer) -> None:
        """make_guess() should return from target_queue when it has items."""
        ai.target_queue = [(3, 5)]
        result = ai.make_guess()
        assert result == (3, 5)

    def test_target_mode_skips_guessed_cells_in_queue(
        self, ai: HuntTargetComputer
    ) -> None:
        """make_guess() should skip already-guessed cells in the target queue."""
        ai.record_guess(3, 5)
        ai.target_queue = [(3, 5), (4, 5)]
        result = ai.make_guess()
        assert result == (4, 5)

    def test_target_mode_falls_back_to_hunt_when_queue_empty(
        self, ai: HuntTargetComputer
    ) -> None:
        """make_guess() should fall back to hunt mode when target queue is empty."""
        ai.target_queue = []
        result = ai.make_guess()
        row, col = result
        assert 0 <= row <= 9
        assert 0 <= col <= 9

    def test_target_mode_activates_after_register_hit(
        self, ai: HuntTargetComputer
    ) -> None:
        """After register_hit(), make_guess() should return an adjacent cell."""
        ai.register_hit(5, 5)
        result = ai.make_guess()
        adjacent = [(4, 5), (6, 5), (5, 4), (5, 6)]
        assert result in adjacent


class TestRegisterSunk:
    """Tests that verify register_sunk() cleans up hits and target queue."""

    def test_register_sunk_removes_coords_from_hits(
        self, ai: HuntTargetComputer
    ) -> None:
        """register_sunk() should remove the sunk ship's coords from hits."""
        ai.register_hit(0, 0)
        ai.register_hit(0, 1)
        ai.register_sunk([(0, 0), (0, 1)])
        assert not ai.hits

    def test_register_sunk_cleans_up_target_queue(
        self, ai: HuntTargetComputer
    ) -> None:
        """register_sunk() should remove sunk coords from the target queue."""
        ai.target_queue = [(0, 0), (0, 1), (1, 0)]
        ai.register_sunk([(0, 0), (0, 1)])
        assert (0, 0) not in ai.target_queue
        assert (0, 1) not in ai.target_queue
        assert (1, 0) in ai.target_queue

    def test_register_sunk_leaves_other_hits_intact(
        self, ai: HuntTargetComputer
    ) -> None:
        """register_sunk() should not remove hits from other unsunk ships."""
        ai.register_hit(0, 0)
        ai.register_hit(5, 5)
        ai.register_sunk([(0, 0)])
        assert (5, 5) in ai.hits
