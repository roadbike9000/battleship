"""Unit tests for the Board class.

These tests verify that a Board initializes correctly,
places ships correctly, and enforces placement rules.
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


class TestPlaceShipSuccess:
    """Tests that verify valid ship placements succeed and update the board."""

    def test_horizontal_placement_returns_true(self, empty_board: Board) -> None:
        """Placing a ship horizontally within bounds should return True."""
        ship = Ship("Destroyer", 3)
        result = empty_board.place_ship(ship, 0, 0, "H")
        assert result is True

    def test_vertical_placement_returns_true(self, empty_board: Board) -> None:
        """Placing a ship vertically within bounds should return True."""
        ship = Ship("Destroyer", 3)
        result = empty_board.place_ship(ship, 0, 0, "V")
        assert result is True

    def test_horizontal_placement_marks_correct_cells(
        self, empty_board: Board
    ) -> None:
        """A horizontal ship should mark the correct cells as 'S'."""
        ship = Ship("Destroyer", 3)
        empty_board.place_ship(ship, 0, 0, "H")
        # Ship of size 3 placed at row 0, col 0 should occupy cols 0, 1, 2
        assert empty_board.grid[0][0] == "S"
        assert empty_board.grid[0][1] == "S"
        assert empty_board.grid[0][2] == "S"
        # The next cell should still be water
        assert empty_board.grid[0][3] == "~"

    def test_vertical_placement_marks_correct_cells(self, empty_board: Board) -> None:
        """A vertical ship should mark the correct cells as 'S'."""
        ship = Ship("Destroyer", 3)
        empty_board.place_ship(ship, 0, 0, "V")
        # Ship of size 3 placed at row 0, col 0 should occupy rows 0, 1, 2
        assert empty_board.grid[0][0] == "S"
        assert empty_board.grid[1][0] == "S"
        assert empty_board.grid[2][0] == "S"
        # The next cell should still be water
        assert empty_board.grid[3][0] == "~"

    def test_placed_ship_is_added_to_ships_list(self, empty_board: Board) -> None:
        """A successfully placed ship should appear in the board's ships list."""
        ship = Ship("Destroyer", 3)
        empty_board.place_ship(ship, 0, 0, "H")
        assert ship in empty_board.ships

    def test_multiple_ships_can_be_placed(self, empty_board: Board) -> None:
        """Multiple non-overlapping ships should all be placed successfully."""
        ship1 = Ship("Destroyer", 3)
        ship2 = Ship("Submarine", 2)
        empty_board.place_ship(ship1, 0, 0, "H")
        empty_board.place_ship(ship2, 2, 0, "H")
        assert len(empty_board.ships) == 2


class TestPlaceShipFailure:
    """Tests that verify invalid ship placements are correctly rejected."""

    def test_horizontal_ship_off_right_edge_returns_false(
        self, empty_board: Board
    ) -> None:
        """A horizontal ship that extends beyond the right edge should fail."""
        ship = Ship("Destroyer", 3)
        # Col 8 + size 3 = 11, which exceeds the board size of 10
        result = empty_board.place_ship(ship, 0, 8, "H")
        assert result is False

    def test_vertical_ship_off_bottom_edge_returns_false(
        self, empty_board: Board
    ) -> None:
        """A vertical ship that extends beyond the bottom edge should fail."""
        ship = Ship("Destroyer", 3)
        # Row 8 + size 3 = 11, which exceeds the board size of 10
        result = empty_board.place_ship(ship, 8, 0, "V")
        assert result is False

    def test_overlapping_ships_are_rejected(self, empty_board: Board) -> None:
        """A ship cannot be placed on top of an existing ship."""
        ship1 = Ship("Destroyer", 3)
        ship2 = Ship("Submarine", 2)
        empty_board.place_ship(ship1, 0, 0, "H")
        result = empty_board.place_ship(ship2, 0, 0, "H")
        assert result is False

    def test_invalid_direction_returns_false(self, empty_board: Board) -> None:
        """An invalid direction string should cause placement to fail."""
        ship = Ship("Destroyer", 3)
        result = empty_board.place_ship(ship, 0, 0, "X")
        assert result is False

    def test_failed_placement_does_not_mark_cells(self, empty_board: Board) -> None:
        """A failed placement should leave the board completely unchanged."""
        ship = Ship("Destroyer", 3)
        # Try to place off the edge — should fail
        empty_board.place_ship(ship, 0, 8, "H")
        # No cells should have been marked
        for row in empty_board.grid:
            for cell in row:
                assert cell == "~"

    def test_failed_placement_does_not_add_to_ships_list(
        self, empty_board: Board
    ) -> None:
        """A failed placement should not add the ship to the ships list."""
        ship = Ship("Destroyer", 3)
        empty_board.place_ship(ship, 0, 8, "H")
        assert not empty_board.ships
