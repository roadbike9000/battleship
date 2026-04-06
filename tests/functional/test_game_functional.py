"""Functional tests for the Battleship game.

These tests verify that all components work together correctly
across complete game scenarios — from setup through to a winner
being declared.

Unlike unit tests which test classes in isolation, functional tests
exercise the full system end to end.
"""

import sys
import os
from unittest.mock import patch

import pytest

from battleship import (
    Game,
    HumanPlayer,
    HuntTargetComputer,
    ProbabilityComputer,
)

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class DeterministicPlayer(HuntTargetComputer):
    """A computer player that guesses cells in strict row-major order.

    This removes randomness from functional tests so they are
    fully predictable and repeatable.
    """

    def make_guess(self) -> tuple[int, int]:
        """Return the next unguessed cell in row-major order."""
        for row in range(10):
            for col in range(10):
                if not self.has_guessed(row, col):
                    return (row, col)
        return (0, 0)


def run_full_game(player1: object, player2: object) -> Game:
    """Run a complete game to completion and return the finished game object.

    Note: game.run() calls setup() internally so we do not call it here.
    """
    game = Game(player1, player2)  # type: ignore[arg-type]
    game.run()
    return game


# ---------------------------------------------------------------------------
# Full game flow tests
# ---------------------------------------------------------------------------


class TestFullGameFlow:
    """Tests that verify a complete game runs correctly from start to finish."""

    def test_deterministic_game_completes_without_error(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """A full game between two deterministic players should run without error."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)

    def test_game_announces_winner(self, capsys: pytest.CaptureFixture[str]) -> None:
        """A completed game should print a winner announcement."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "wins!" in captured.out

    def test_winner_is_a_known_player(self, capsys: pytest.CaptureFixture[str]) -> None:
        """The announced winner should be one of the two players."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "Alice wins!" in captured.out or "Bob wins!" in captured.out

    def test_all_opponent_ships_sunk_at_game_end(self) -> None:
        """When the game ends all of the loser's ships should be sunk."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = run_full_game(player1, player2)
        assert all(ship.is_sunk() for ship in game.opponent.board.ships)

    def test_winner_still_has_ships_afloat(self) -> None:
        """The winner should have at least one ship not sunk when the game ends."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = run_full_game(player1, player2)
        assert any(not ship.is_sunk() for ship in game.current_player.board.ships)

    def test_game_prints_welcome_message(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The game should print a welcome message at the start."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "Welcome to Battleship" in captured.out

    def test_hit_messages_appear_in_output(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """HIT messages should appear in the output of a full game."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "HIT" in captured.out

    def test_sunk_messages_appear_in_output(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Sunk messages should appear in the output of a full game."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "sunk" in captured.out

    def test_all_five_ships_produce_sunk_messages(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Every ship name should appear in a sunk message during a full game."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        ship_names = [name for name, _ in Game.SHIPS]
        sunk_ships = [name for name in ship_names if name in captured.out]
        assert len(sunk_ships) == 5

    def test_hunt_target_ai_completes_full_game(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Two HuntTargetComputer players should complete a full game."""
        player1 = HuntTargetComputer("HAL")
        player2 = HuntTargetComputer("Deep Blue")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "wins!" in captured.out

    def test_probability_ai_completes_full_game(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Two ProbabilityComputer players should complete a full game."""
        ship_sizes = [5, 4, 3, 3, 2]
        player1 = ProbabilityComputer("Hal", ship_sizes)
        player2 = ProbabilityComputer("Deep Thought", ship_sizes)
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "wins!" in captured.out

    def test_mixed_ai_game_completes(self, capsys: pytest.CaptureFixture[str]) -> None:
        """A HuntTargetComputer vs ProbabilityComputer game should complete."""
        player1 = HuntTargetComputer("HAL")
        player2 = ProbabilityComputer("Deep Thought", [5, 4, 3, 3, 2])
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "wins!" in captured.out


# ---------------------------------------------------------------------------
# Board state integrity tests
# ---------------------------------------------------------------------------


class TestBoardStateIntegrity:
    """Tests that verify board state remains valid throughout a complete game."""

    def test_board_cells_only_contain_valid_symbols(self) -> None:
        """After a full game every cell should be one of ~, S, X, or O."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = run_full_game(player1, player2)
        valid_symbols = {"~", "S", "X", "O"}
        for player in [game.player1, game.player2]:
            for row in player.board.grid:
                for cell in row:
                    assert cell in valid_symbols

    def test_no_cell_guessed_twice(self) -> None:
        """No player should guess the same coordinate twice in a full game.

        A player's guesses are applied to the opponent's board, so we compare
        player1's guesses against player2's board and vice versa.
        """
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = run_full_game(player1, player2)
        marked_on_p2_board = sum(
            1
            for row in game.player2.board.grid
            for cell in row
            if cell in ("X", "O")
        )
        marked_on_p1_board = sum(
            1
            for row in game.player1.board.grid
            for cell in row
            if cell in ("X", "O")
        )
        assert marked_on_p2_board == len(game.player1.guesses)
        assert marked_on_p1_board == len(game.player2.guesses)

    def test_hit_cells_correspond_to_ship_coords(self) -> None:
        """Every 'X' on a board should correspond to a known ship coordinate."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = run_full_game(player1, player2)
        for player in [game.player1, game.player2]:
            all_ship_coords = {
                coord for ship in player.board.ships for coord in ship.coords
            }
            for row in range(10):
                for col in range(10):
                    if player.board.grid[row][col] == "X":
                        assert (row, col) in all_ship_coords

    def test_ship_count_stays_consistent(self) -> None:
        """Each board should have exactly 5 ships throughout the game."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = run_full_game(player1, player2)
        assert len(game.player1.board.ships) == 5
        assert len(game.player2.board.ships) == 5

    def test_total_ship_cells_match_fleet_size(self) -> None:
        """Total ship coords should match the fleet size (5+4+3+3+2=17)."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = run_full_game(player1, player2)
        expected_total = sum(size for _, size in Game.SHIPS)
        for player in [game.player1, game.player2]:
            total_coords = sum(len(ship.coords) for ship in player.board.ships)
            assert total_coords == expected_total


# ---------------------------------------------------------------------------
# Human player integration tests
# ---------------------------------------------------------------------------


class TestHumanPlayerIntegration:
    """Tests that verify a human player integrates correctly into a full game."""

    def test_human_vs_ai_game_completes(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """A human vs AI game should complete when valid guesses are provided."""
        all_guesses = [
            f"{'ABCDEFGHIJ'[col]}{row + 1}" for row in range(10) for col in range(10)
        ]
        human = HumanPlayer("Jeff")
        computer = DeterministicPlayer("Computer")
        game = Game(human, computer)
        with patch("builtins.input", side_effect=all_guesses):
            game.run()
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "wins!" in captured.out

    def test_human_invalid_then_valid_guess_accepted(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """A human player's invalid guess should be rejected before a valid one."""
        all_guesses = ["Z99"] + [
            f"{'ABCDEFGHIJ'[col]}{row + 1}" for row in range(10) for col in range(10)
        ]
        human = HumanPlayer("Jeff")
        computer = DeterministicPlayer("Computer")
        game = Game(human, computer)
        with patch("builtins.input", side_effect=all_guesses):
            game.run()
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "Invalid" in captured.out
        assert "wins!" in captured.out

    def test_human_duplicate_guess_rejected(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """A human player who repeats a guess should be prompted to try again."""
        all_guesses = ["A1", "A1"] + [
            f"{'ABCDEFGHIJ'[col]}{row + 1}" for row in range(10) for col in range(10)
        ]
        human = HumanPlayer("Jeff")
        computer = DeterministicPlayer("Computer")
        game = Game(human, computer)
        with patch("builtins.input", side_effect=all_guesses):
            game.run()
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "already guessed" in captured.out


# ---------------------------------------------------------------------------
# Turn alternation tests
# ---------------------------------------------------------------------------


class TestTurnAlternation:
    """Tests that verify players take turns correctly throughout the game."""

    def test_turns_alternate_between_players(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """Both player names should appear in the output of a full game."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "Alice" in captured.out
        assert "Bob" in captured.out

    def test_both_players_make_guesses(self) -> None:
        """Both players should have recorded guesses after a full game."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = run_full_game(player1, player2)
        assert len(game.player1.guesses) > 0
        assert len(game.player2.guesses) > 0

    def test_game_does_not_skip_turns(self) -> None:
        """Neither player should guess significantly more than the other."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = run_full_game(player1, player2)
        guess_diff = abs(len(game.player1.guesses) - len(game.player2.guesses))
        assert guess_diff <= 1


# ---------------------------------------------------------------------------
# Sunk tally display tests
# ---------------------------------------------------------------------------


class TestSunkTallyDisplay:
    """Tests that verify the sunk ship tally displays correctly in a full game."""

    def test_sunk_tally_appears_every_turn(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The sunk tally header should appear in the output of a full game."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "Opponent's ships sunk:" in captured.out

    def test_sunk_tally_starts_at_zero(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The tally should show 0/5 on the very first turn."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = Game(player1, player2)
        game.setup()
        game.play_turn()
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "0/5" in captured.out

    def test_sunk_tally_shows_5_of_5_at_game_end(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The tally should reach 5/5 by the end of the game."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "5/5" in captured.out

    def test_sunk_tally_includes_ship_names_when_sunk(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """At least one ship name should appear in the tally by end of game."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        run_full_game(player1, player2)
        captured = capsys.readouterr()  # type: ignore[assignment]
        ship_names = [name for name, _ in Game.SHIPS]
        assert any(name in captured.out for name in ship_names)
