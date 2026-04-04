"""Unit tests for the Board class.

These tests verify that a Board initializes correctly
with the right dimensions, default cell values, and
an empty ships list.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from battleship import Board, Ship


class TestBoardInitialization:
    """Tests that verify a Board is created with the correct default state."""

    def test_board_has_correct_size(self, empty_board: Board) -> None:
        """A board should have a size attribute of 10."""
        assert empty_board.size == 10

    def test_board_grid_has_correct_number_of_rows(self, empty_board: Board) -> None:
        """The grid should have exactly 10 rows."""
        assert len(empty_board.grid) == 10

    def test_board_grid_has_correct_number_of_columns(self, empty_board: Board) -> None:
        """Every row in the grid should have exactly 10 columns."""
        for row in empty_board.grid:
            assert len(row) == 10

    def test_board_starts_with_empty_ships_list(self, empty_board: Board) -> None:
        """A new board should have no ships placed on it yet."""
        assert not empty_board.ships

    def test_all_cells_start_as_water(self, empty_board: Board) -> None:
        """Every cell on a new board should be '~' representing open water."""
        for row in empty_board.grid:
            for cell in row:
                assert cell == "~"


class TestBoardIndependence:
    """Tests that verify two boards do not share any state."""

    def test_two_boards_have_independent_grids(self, empty_board: Board) -> None:
        """Modifying one board's grid should not affect another board's grid."""
        second_board = Board()
        empty_board.grid[0][0] = "S"
        assert second_board.grid[0][0] == "~"

    def test_two_boards_have_independent_ships_lists(self, empty_board: Board) -> None:
        """Adding to one board's ships list should not affect another board."""
        second_board = Board()
        empty_board.ships.append(Ship("Destroyer", 3))
        assert not second_board.ships
