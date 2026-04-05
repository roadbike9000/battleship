"""Unit tests for Player, HumanPlayer, and ComputerPlayer classes.

These tests verify that abstract classes cannot be instantiated,
that HumanPlayer correctly handles input, and that ComputerPlayer
initializes with the correct state.
"""

import sys
import os
from unittest.mock import patch

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from battleship import Player, HumanPlayer, ComputerPlayer, Board


class TestAbstractClasses:
    """Tests that verify abstract classes cannot be instantiated directly."""

    def test_player_cannot_be_instantiated(self) -> None:
        """Attempting to create a Player directly should raise a TypeError.

        Player is abstract — it exists only as a base for subclasses.
        """
        with pytest.raises(TypeError):
            Player("Test")  # type: ignore

    def test_computer_player_cannot_be_instantiated(self) -> None:
        """Attempting to create a ComputerPlayer directly should raise a TypeError.

        ComputerPlayer is also abstract — specific AI strategies must be used.
        """
        with pytest.raises(TypeError):
            ComputerPlayer("Computer")  # type: ignore

    def test_subclass_without_make_guess_cannot_be_instantiated(self) -> None:
        """A subclass that does not implement make_guess() cannot be instantiated.

        This verifies that the abstractmethod contract is enforced by Python.
        """
        class IncompletePlayer(Player):
            """A player subclass that forgets to implement make_guess()."""

        with pytest.raises(TypeError):
            IncompletePlayer("Incomplete")  # type: ignore


class TestPlayerInheritance:
    """Tests that verify HumanPlayer correctly inherits from Player."""

    def test_human_player_has_correct_name(
        self, human_player: HumanPlayer
    ) -> None:
        """HumanPlayer should store the name passed to it."""
        assert human_player.name == "Jeff"

    def test_human_player_has_a_board(self, human_player: HumanPlayer) -> None:
        """HumanPlayer should have a Board instance from Player's __init__."""
        assert isinstance(human_player.board, Board)

    def test_human_player_starts_with_no_guesses(
        self, human_player: HumanPlayer
    ) -> None:
        """HumanPlayer should start with an empty guesses set."""
        assert not human_player.guesses

    def test_record_guess_adds_to_guesses(
        self, human_player: HumanPlayer
    ) -> None:
        """record_guess() should add a coordinate to the guesses set."""
        human_player.record_guess(0, 0)
        assert (0, 0) in human_player.guesses

    def test_has_guessed_returns_false_before_guess(
        self, human_player: HumanPlayer
    ) -> None:
        """has_guessed() should return False for a coordinate not yet guessed."""
        assert human_player.has_guessed(0, 0) is False

    def test_has_guessed_returns_true_after_guess(
        self, human_player: HumanPlayer
    ) -> None:
        """has_guessed() should return True after that coordinate is recorded."""
        human_player.record_guess(3, 5)
        assert human_player.has_guessed(3, 5) is True

    def test_guesses_are_stored_as_tuples(
        self, human_player: HumanPlayer
    ) -> None:
        """Coordinates should be stored as (row, col) tuples in the guesses set."""
        human_player.record_guess(2, 4)
        assert (2, 4) in human_player.guesses


class TestHumanPlayerMakeGuess:
    """Tests that verify HumanPlayer.make_guess() handles input correctly."""

    def test_valid_guess_returns_correct_tuple(
        self, human_player: HumanPlayer
    ) -> None:
        """A valid input like 'A1' should return (0, 0) as a tuple."""
        with patch("builtins.input", return_value="A1"):
            result = human_player.make_guess()
        assert result == (0, 0)

    def test_valid_guess_mid_board_returns_correct_tuple(
        self, human_player: HumanPlayer
    ) -> None:
        """A valid input like 'E5' should return (4, 4) as a tuple."""
        with patch("builtins.input", return_value="E5"):
            result = human_player.make_guess()
        assert result == (4, 4)

    def test_valid_guess_last_cell_returns_correct_tuple(
        self, human_player: HumanPlayer
    ) -> None:
        """A valid input like 'J10' should return (9, 9) as a tuple."""
        with patch("builtins.input", return_value="J10"):
            result = human_player.make_guess()
        assert result == (9, 9)

    def test_lowercase_input_is_accepted(
        self, human_player: HumanPlayer
    ) -> None:
        """Lowercase input like 'a1' should be accepted and return (0, 0)."""
        with patch("builtins.input", return_value="a1"):
            result = human_player.make_guess()
        assert result == (0, 0)

    def test_invalid_column_is_rejected(
        self, human_player: HumanPlayer, capsys: pytest.CaptureFixture
    ) -> None:
        """An invalid column like 'Z5' should be rejected, then a valid guess accepted."""
        with patch("builtins.input", side_effect=["Z5", "A1"]):
            result = human_player.make_guess()
        assert result == (0, 0)
        captured = capsys.readouterr()
        assert "Invalid column" in captured.out

    def test_invalid_row_is_rejected(
        self, human_player: HumanPlayer, capsys: pytest.CaptureFixture
    ) -> None:
        """An invalid row like 'A11' should be rejected, then a valid guess accepted."""
        with patch("builtins.input", side_effect=["A11", "A1"]):
            result = human_player.make_guess()
        assert result == (0, 0)
        captured = capsys.readouterr()
        assert "Invalid row" in captured.out

    def test_already_guessed_coordinate_is_rejected(
        self, human_player: HumanPlayer, capsys: pytest.CaptureFixture
    ) -> None:
        """A previously guessed coordinate should be rejected with a message."""
        human_player.record_guess(0, 0)
        with patch("builtins.input", side_effect=["A1", "B2"]):
            result = human_player.make_guess()
        assert result == (1, 1)
        captured = capsys.readouterr()
        assert "already guessed" in captured.out


class TestComputerPlayerInitialization:
    """Tests that verify ComputerPlayer initializes with the correct state."""

    def test_computer_player_starts_with_100_unguessed_cells(self) -> None:
        """ComputerPlayer should start with all 100 cells in its unguessed list."""

        class ConcreteComputer(ComputerPlayer):
            """A minimal concrete computer player for testing."""

            def make_guess(self) -> tuple[int, int]:
                """Return a fixed guess for testing purposes."""
                return (0, 0)

        computer = ConcreteComputer("Computer")
        assert len(computer.unguessed) == 100

    def test_computer_player_unguessed_contains_valid_coordinates(self) -> None:
        """All cells in unguessed should be valid (row, col) tuples within 0-9."""

        class ConcreteComputer(ComputerPlayer):
            """A minimal concrete computer player for testing."""

            def make_guess(self) -> tuple[int, int]:
                """Return a fixed guess for testing purposes."""
                return (0, 0)

        computer = ConcreteComputer("Computer")
        for row, col in computer.unguessed:
            assert 0 <= row <= 9
            assert 0 <= col <= 9

    def test_computer_player_inherits_board(self) -> None:
        """ComputerPlayer should have a Board instance from Player's __init__."""

        class ConcreteComputer(ComputerPlayer):
            """A minimal concrete computer player for testing."""

            def make_guess(self) -> tuple[int, int]:
                """Return a fixed guess for testing purposes."""
                return (0, 0)

        computer = ConcreteComputer("Computer")
        assert isinstance(computer.board, Board)
