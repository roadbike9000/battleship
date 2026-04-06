"""Unit tests for the ProbabilityComputer class.

These tests verify that the probability mapping AI correctly
calculates cell scores, avoids guessed cells, and removes
sunk ships from its tracking.
"""

import sys
import os

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from battleship import ProbabilityComputer, Board


@pytest.fixture
def ai() -> ProbabilityComputer:
    """Return a ProbabilityComputer with standard Battleship ship sizes."""
    return ProbabilityComputer("Deep Thought", [5, 4, 3, 3, 2])


@pytest.fixture
def single_ship_ai() -> ProbabilityComputer:
    """Return a ProbabilityComputer with a single size-3 ship for simpler tests."""
    return ProbabilityComputer("Simple AI", [3])


class TestProbabilityComputerInitialization:
    """Tests that verify ProbabilityComputer initializes with the correct state."""

    def test_stores_ship_sizes(self, ai: ProbabilityComputer) -> None:
        """AI should store the ship sizes passed to it."""
        assert ai.remaining_ships == [5, 4, 3, 3, 2]

    def test_probability_grid_is_10x10(self, ai: ProbabilityComputer) -> None:
        """Probability grid should have 10 rows and 10 columns."""
        assert len(ai.probability_grid) == 10
        for row in ai.probability_grid:
            assert len(row) == 10

    def test_probability_grid_starts_at_zero(self, ai: ProbabilityComputer) -> None:
        """All cells in the probability grid should start at zero."""
        for row in ai.probability_grid:
            for cell in row:
                assert cell == 0

    def test_inherits_board(self, ai: ProbabilityComputer) -> None:
        """AI should inherit a Board instance from Player."""
        assert isinstance(ai.board, Board)

    def test_inherits_empty_guesses(self, ai: ProbabilityComputer) -> None:
        """AI should inherit an empty guesses set from Player."""
        assert not ai.guesses

    def test_inherits_100_unguessed_cells(self, ai: ProbabilityComputer) -> None:
        """AI should inherit 100 unguessed cells from ComputerPlayer."""
        assert len(ai.unguessed) == 100

    def test_has_correct_name(self, ai: ProbabilityComputer) -> None:
        """AI should store the name passed to it."""
        assert ai.name == "Deep Thought"


class TestResetProbabilityGrid:
    """Tests that verify _reset_probability_grid() clears all scores."""

    def test_reset_clears_all_scores(self, ai: ProbabilityComputer) -> None:
        """After a reset, all cells should be zero regardless of prior state."""
        ai.probability_grid[0][0] = 99
        ai.probability_grid[5][5] = 42
        ai._reset_probability_grid()
        for row in ai.probability_grid:
            for cell in row:
                assert cell == 0

    def test_reset_produces_10x10_grid(self, ai: ProbabilityComputer) -> None:
        """After a reset, the grid should still be 10x10."""
        ai._reset_probability_grid()
        assert len(ai.probability_grid) == 10
        for row in ai.probability_grid:
            assert len(row) == 10


class TestIsCellAvailable:
    """Tests that verify _is_cell_available() correctly checks cell status."""

    def test_unguessed_cell_is_available(self, ai: ProbabilityComputer) -> None:
        """An unguessed cell should be reported as available."""
        assert ai._is_cell_available(0, 0) is True

    def test_guessed_cell_is_not_available(self, ai: ProbabilityComputer) -> None:
        """A previously guessed cell should not be available."""
        ai.record_guess(0, 0)
        assert ai._is_cell_available(0, 0) is False

    def test_multiple_guessed_cells_not_available(
        self, ai: ProbabilityComputer
    ) -> None:
        """Multiple guessed cells should all report as unavailable."""
        ai.record_guess(3, 4)
        ai.record_guess(7, 2)
        assert ai._is_cell_available(3, 4) is False
        assert ai._is_cell_available(7, 2) is False
        assert ai._is_cell_available(0, 0) is True


class TestUpdateProbabilities:
    """Tests that verify _update_probabilities() produces correct scores."""

    def test_scores_are_positive_after_update(
        self, single_ship_ai: ProbabilityComputer
    ) -> None:
        """After updating, cells should have positive scores."""
        single_ship_ai._update_probabilities()
        total = sum(
            single_ship_ai.probability_grid[r][c]
            for r in range(10)
            for c in range(10)
        )
        assert total > 0

    def test_center_scores_higher_than_edges(
        self, single_ship_ai: ProbabilityComputer
    ) -> None:
        """Center cells should score higher than corner cells for a size-3 ship."""
        single_ship_ai._update_probabilities()
        center_score = single_ship_ai.probability_grid[5][5]
        corner_score = single_ship_ai.probability_grid[0][0]
        assert center_score > corner_score

    def test_guessed_cells_have_zero_score(
        self, single_ship_ai: ProbabilityComputer
    ) -> None:
        """A guessed cell should have a score of zero after updating."""
        single_ship_ai.record_guess(5, 5)
        single_ship_ai._update_probabilities()
        assert single_ship_ai.probability_grid[5][5] == 0

    def test_more_ships_produce_higher_scores(self) -> None:
        """More remaining ships should produce higher total scores."""
        ai_one_ship = ProbabilityComputer("AI1", [3])
        ai_two_ships = ProbabilityComputer("AI2", [3, 3])
        ai_one_ship._update_probabilities()
        ai_two_ships._update_probabilities()
        total_one = sum(
            ai_one_ship.probability_grid[r][c]
            for r in range(10)
            for c in range(10)
        )
        total_two = sum(
            ai_two_ships.probability_grid[r][c]
            for r in range(10)
            for c in range(10)
        )
        assert total_two > total_one

    def test_blocked_row_reduces_scores(
        self, single_ship_ai: ProbabilityComputer
    ) -> None:
        """Guessing cells in a row should reduce scores for that row."""
        single_ship_ai._update_probabilities()
        original_score = single_ship_ai.probability_grid[0][0]
        single_ship_ai.record_guess(0, 1)
        single_ship_ai.record_guess(0, 2)
        single_ship_ai._update_probabilities()
        new_score = single_ship_ai.probability_grid[0][0]
        assert new_score < original_score


class TestMakeGuess:
    """Tests that verify make_guess() returns optimal coordinates."""

    def test_make_guess_returns_a_tuple(self, ai: ProbabilityComputer) -> None:
        """make_guess() should return a tuple."""
        result = ai.make_guess()
        assert isinstance(result, tuple)

    def test_make_guess_returns_valid_row(self, ai: ProbabilityComputer) -> None:
        """make_guess() should return a row within 0-9."""
        row, _ = ai.make_guess()
        assert 0 <= row <= 9

    def test_make_guess_returns_valid_col(self, ai: ProbabilityComputer) -> None:
        """make_guess() should return a column within 0-9."""
        _, col = ai.make_guess()
        assert 0 <= col <= 9

    def test_make_guess_never_returns_guessed_cell(
        self, ai: ProbabilityComputer
    ) -> None:
        """make_guess() should never return an already-guessed cell."""
        guesses = set()
        for _ in range(20):
            guess = ai.make_guess()
            assert guess not in guesses
            ai.record_guess(*guess)
            guesses.add(guess)

    def test_make_guess_prefers_high_probability_region(
        self, single_ship_ai: ProbabilityComputer
    ) -> None:
        """On an empty board, make_guess() should return a high probability cell.

        For a size-3 ship the highest scoring region is rows 2-7, cols 2-7
        with a score of 6. This was verified by calculating all positions
        where a size-3 ship can legally fit on a 10x10 grid.
        """
        row, col = single_ship_ai.make_guess()
        assert 2 <= row <= 7
        assert 2 <= col <= 7

    def test_make_guess_avoids_previously_guessed(
        self, single_ship_ai: ProbabilityComputer
    ) -> None:
        """make_guess() should not return a cell already recorded as guessed."""
        first_guess = single_ship_ai.make_guess()
        single_ship_ai.record_guess(*first_guess)
        second_guess = single_ship_ai.make_guess()
        assert second_guess != first_guess


class TestRegisterSunk:
    """Tests that verify register_sunk() correctly updates remaining ships."""

    def test_register_sunk_removes_ship_size(self, ai: ProbabilityComputer) -> None:
        """register_sunk() should remove one instance of the given size."""
        ai.register_sunk(5)
        assert 5 not in ai.remaining_ships

    def test_register_sunk_removes_only_one_instance(
        self, ai: ProbabilityComputer
    ) -> None:
        """register_sunk() should remove only one ship of the given size."""
        ai.register_sunk(3)
        assert ai.remaining_ships.count(3) == 1

    def test_register_sunk_all_ships_leaves_empty_list(
        self, ai: ProbabilityComputer
    ) -> None:
        """Sinking all ships should leave remaining_ships empty."""
        for size in [5, 4, 3, 3, 2]:
            ai.register_sunk(size)
        assert not ai.remaining_ships

    def test_register_sunk_unknown_size_does_not_crash(
        self, ai: ProbabilityComputer
    ) -> None:
        """register_sunk() with an unknown size should not raise an error."""
        try:
            ai.register_sunk(99)
        except Exception as error:
            pytest.fail(f"register_sunk raised an unexpected error: {error}")

    def test_register_sunk_reduces_scores_on_next_guess(
        self, ai: ProbabilityComputer
    ) -> None:
        """After sinking a ship, total probability scores should decrease."""
        ai._update_probabilities()
        total_before = sum(
            ai.probability_grid[r][c] for r in range(10) for c in range(10)
        )
        ai.register_sunk(5)
        ai._update_probabilities()
        total_after = sum(
            ai.probability_grid[r][c] for r in range(10) for c in range(10)
        )
        assert total_after < total_before
