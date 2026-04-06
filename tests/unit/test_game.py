"""Unit tests for the Game class.

These tests verify that the Game class correctly initializes,
sets up boards, processes guesses, detects winners, and
displays the sunk ship tally correctly.
"""

import sys
import os
from unittest.mock import patch

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from battleship import Game, Ship, Board, Player, HuntTargetComputer


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class DeterministicPlayer(HuntTargetComputer):
    """A computer player that guesses cells in strict order for predictable tests."""

    def __init__(self, name: str) -> None:
        """Initialize with a sequential guess counter."""
        super().__init__(name)
        self._guess_index: int = 0

    def make_guess(self) -> tuple[int, int]:
        """Return the next unguessed cell in row-major order."""
        for row in range(10):
            for col in range(10):
                if not self.has_guessed(row, col):
                    return (row, col)
        return (0, 0)


@pytest.fixture
def two_ai_players() -> tuple[HuntTargetComputer, HuntTargetComputer]:
    """Return two HuntTargetComputer players for testing."""
    return HuntTargetComputer("Player 1"), HuntTargetComputer("Player 2")


@pytest.fixture
def game(
    two_ai_players: tuple[HuntTargetComputer, HuntTargetComputer]
) -> Game:
    """Return a Game instance with two AI players."""
    return Game(*two_ai_players)


@pytest.fixture
def setup_game(game: Game) -> Game:
    """Return a Game instance with boards already set up."""
    game.setup()
    return game


# ---------------------------------------------------------------------------
# Initialization tests
# ---------------------------------------------------------------------------

class TestGameInitialization:
    """Tests that verify Game initializes with the correct state."""

    def test_player1_is_stored(self, game: Game) -> None:
        """Game should store player1 correctly."""
        assert game.player1.name == "Player 1"

    def test_player2_is_stored(self, game: Game) -> None:
        """Game should store player2 correctly."""
        assert game.player2.name == "Player 2"

    def test_current_player_starts_as_player1(self, game: Game) -> None:
        """Current player should start as player1."""
        assert game.current_player is game.player1

    def test_opponent_starts_as_player2(self, game: Game) -> None:
        """Opponent should start as player2."""
        assert game.opponent is game.player2

    def test_ships_constant_has_five_ships(self, game: Game) -> None:
        """SHIPS constant should define exactly 5 ships."""
        assert len(game.SHIPS) == 5

    def test_ships_constant_has_correct_names(self, game: Game) -> None:
        """SHIPS constant should contain the standard Battleship fleet names."""
        names = [name for name, _ in game.SHIPS]
        assert "Carrier" in names
        assert "Battleship" in names
        assert "Cruiser" in names
        assert "Submarine" in names
        assert "Destroyer" in names

    def test_ships_constant_has_correct_sizes(self, game: Game) -> None:
        """SHIPS constant should contain the correct ship sizes."""
        sizes = sorted([size for _, size in game.SHIPS])
        assert sizes == [2, 3, 3, 4, 5]


# ---------------------------------------------------------------------------
# Turn switching tests
# ---------------------------------------------------------------------------

class TestSwitchTurns:
    """Tests that verify _switch_turns() swaps players correctly."""

    def test_switch_turns_swaps_current_player(self, game: Game) -> None:
        """After switching, current player should become player2."""
        game._switch_turns()
        assert game.current_player is game.player2

    def test_switch_turns_swaps_opponent(self, game: Game) -> None:
        """After switching, opponent should become player1."""
        game._switch_turns()
        assert game.opponent is game.player1

    def test_switch_turns_twice_restores_original(self, game: Game) -> None:
        """Switching turns twice should restore the original state."""
        game._switch_turns()
        game._switch_turns()
        assert game.current_player is game.player1
        assert game.opponent is game.player2


# ---------------------------------------------------------------------------
# Setup tests
# ---------------------------------------------------------------------------

class TestSetup:
    """Tests that verify setup() correctly places ships on both boards."""

    def test_player1_board_has_five_ships(self, setup_game: Game) -> None:
        """Player 1's board should have exactly 5 ships after setup."""
        assert len(setup_game.player1.board.ships) == 5

    def test_player2_board_has_five_ships(self, setup_game: Game) -> None:
        """Player 2's board should have exactly 5 ships after setup."""
        assert len(setup_game.player2.board.ships) == 5

    def test_all_ships_have_coords_assigned(self, setup_game: Game) -> None:
        """Every ship on both boards should have coordinates assigned."""
        for ship in setup_game.player1.board.ships:
            assert ship.coords
        for ship in setup_game.player2.board.ships:
            assert ship.coords

    def test_ship_coords_match_their_size(self, setup_game: Game) -> None:
        """Each ship's coords list length should match its size."""
        for ship in setup_game.player1.board.ships:
            assert len(ship.coords) == ship.size

    def test_no_overlapping_ships_on_player1_board(
        self, setup_game: Game
    ) -> None:
        """No two ships on player1's board should share a coordinate."""
        all_coords: list[tuple[int, int]] = []
        for ship in setup_game.player1.board.ships:
            all_coords.extend(ship.coords)
        assert len(all_coords) == len(set(all_coords))

    def test_no_overlapping_ships_on_player2_board(
        self, setup_game: Game
    ) -> None:
        """No two ships on player2's board should share a coordinate."""
        all_coords: list[tuple[int, int]] = []
        for ship in setup_game.player2.board.ships:
            all_coords.extend(ship.coords)
        assert len(all_coords) == len(set(all_coords))

    def test_ship_cells_marked_on_board(self, setup_game: Game) -> None:
        """All ship coordinates should be marked as 'S' on the grid."""
        for ship in setup_game.player1.board.ships:
            for row, col in ship.coords:
                assert setup_game.player1.board.grid[row][col] == "S"


# ---------------------------------------------------------------------------
# Process guess tests
# ---------------------------------------------------------------------------

class TestProcessGuess:
    """Tests that verify process_guess() handles hits and misses correctly."""

    def _place_ship_at(
        self, player: Player, row: int, col: int
    ) -> Ship:
        """Helper — place a size-1 destroyer at a known location."""
        ship = Ship("Destroyer", 1)
        player.board.place_ship(ship, row, col, "H")
        return ship

    def test_hit_returns_true(self, game: Game) -> None:
        """A guess on a ship cell should return True."""
        self._place_ship_at(game.opponent, 0, 0)
        result = game.process_guess(game.current_player, game.opponent, 0, 0)
        assert result is True

    def test_miss_returns_false(self, game: Game) -> None:
        """A guess on an empty cell should return False."""
        result = game.process_guess(game.current_player, game.opponent, 0, 0)
        assert result is False

    def test_hit_marks_cell_as_x(self, game: Game) -> None:
        """A hit should change the cell from 'S' to 'X'."""
        self._place_ship_at(game.opponent, 0, 0)
        game.process_guess(game.current_player, game.opponent, 0, 0)
        assert game.opponent.board.grid[0][0] == "X"

    def test_miss_marks_cell_as_o(self, game: Game) -> None:
        """A miss should change the cell from '~' to 'O'."""
        game.process_guess(game.current_player, game.opponent, 0, 0)
        assert game.opponent.board.grid[0][0] == "O"

    def test_hit_increments_ship_hits(self, game: Game) -> None:
        """A hit should increment the ship's hit counter by 1."""
        ship = self._place_ship_at(game.opponent, 0, 0)
        game.process_guess(game.current_player, game.opponent, 0, 0)
        assert ship.hits == 1

    def test_miss_does_not_increment_ship_hits(self, game: Game) -> None:
        """A miss should not affect any ship's hit counter."""
        ship = self._place_ship_at(game.opponent, 5, 5)
        game.process_guess(game.current_player, game.opponent, 0, 0)
        assert ship.hits == 0

    def test_guess_is_recorded_on_hit(self, game: Game) -> None:
        """A hit coordinate should be recorded in the guesser's guesses."""
        self._place_ship_at(game.opponent, 0, 0)
        game.process_guess(game.current_player, game.opponent, 0, 0)
        assert game.current_player.has_guessed(0, 0)

    def test_guess_is_recorded_on_miss(self, game: Game) -> None:
        """A miss coordinate should be recorded in the guesser's guesses."""
        game.process_guess(game.current_player, game.opponent, 0, 0)
        assert game.current_player.has_guessed(0, 0)

    def test_sunk_ship_is_detected(self, game: Game) -> None:
        """A ship should be sunk after receiving hits equal to its size."""
        ship = self._place_ship_at(game.opponent, 0, 0)
        game.process_guess(game.current_player, game.opponent, 0, 0)
        assert ship.is_sunk()

    def test_hitting_wrong_cell_does_not_sink_ship(self, game: Game) -> None:
        """Hitting a cell that is not part of a ship should not sink it."""
        ship = self._place_ship_at(game.opponent, 5, 5)
        game.process_guess(game.current_player, game.opponent, 0, 0)
        assert not ship.is_sunk()

    def test_hit_prints_hit_message(
        self, game: Game, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """process_guess() should print a hit message when a ship cell is hit."""
        self._place_ship_at(game.opponent, 0, 0)
        game.process_guess(game.current_player, game.opponent, 0, 0)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "HIT" in captured.out

    def test_sunk_ship_prints_sunk_message(
        self, game: Game, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """process_guess() should print a sunk message when a ship is fully hit."""
        self._place_ship_at(game.opponent, 0, 0)
        game.process_guess(game.current_player, game.opponent, 0, 0)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "sunk" in captured.out

    def test_miss_prints_miss_message(
        self, game: Game, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """process_guess() should print a miss message when an empty cell is hit."""
        game.process_guess(game.current_player, game.opponent, 0, 0)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "missed" in captured.out

    def test_partial_hit_does_not_print_sunk_message(
        self, game: Game, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """process_guess() should not print a sunk message for a partial hit."""
        ship = Ship("Destroyer", 2)
        game.opponent.board.place_ship(ship, 0, 0, "H")
        game.process_guess(game.current_player, game.opponent, 0, 0)
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "sunk" not in captured.out


# ---------------------------------------------------------------------------
# Sunk summary tests
# ---------------------------------------------------------------------------

class TestSunkSummary:
    """Tests that verify _sunk_summary() returns the correct tally string."""

    def test_summary_shows_zero_when_no_ships_sunk(self, game: Game) -> None:
        """Tally should show 0/0 when no ships have been placed or sunk."""
        result = game._sunk_summary(game.opponent)
        assert "0/" in result

    def test_summary_shows_correct_total_after_setup(
        self, setup_game: Game
    ) -> None:
        """Tally should show 0/5 at the start of a set up game."""
        result = setup_game._sunk_summary(setup_game.opponent)
        assert "0/5" in result

    def test_summary_shows_sunk_count_after_one_sunk(
        self, game: Game
    ) -> None:
        """Tally should show 1/1 after one ship is sunk."""
        ship = Ship("Destroyer", 1)
        game.opponent.board.place_ship(ship, 0, 0, "H")
        ship.hit()
        result = game._sunk_summary(game.opponent)
        assert "1/1" in result

    def test_summary_includes_sunk_ship_name(self, game: Game) -> None:
        """Tally should include the name of the sunk ship."""
        ship = Ship("Destroyer", 1)
        game.opponent.board.place_ship(ship, 0, 0, "H")
        ship.hit()
        result = game._sunk_summary(game.opponent)
        assert "Destroyer" in result

    def test_summary_excludes_unsunk_ship_names(self, game: Game) -> None:
        """Tally should not include names of ships still afloat."""
        ship1 = Ship("Destroyer", 1)
        ship2 = Ship("Carrier", 1)
        game.opponent.board.place_ship(ship1, 0, 0, "H")
        game.opponent.board.place_ship(ship2, 2, 0, "H")
        ship1.hit()
        result = game._sunk_summary(game.opponent)
        assert "Destroyer" in result
        assert "Carrier" not in result

    def test_summary_shows_multiple_sunk_ships(self, game: Game) -> None:
        """Tally should list all sunk ship names when multiple are sunk."""
        ship1 = Ship("Destroyer", 1)
        ship2 = Ship("Cruiser", 1)
        game.opponent.board.place_ship(ship1, 0, 0, "H")
        game.opponent.board.place_ship(ship2, 2, 0, "H")
        ship1.hit()
        ship2.hit()
        result = game._sunk_summary(game.opponent)
        assert "2/2" in result
        assert "Destroyer" in result
        assert "Cruiser" in result

    def test_summary_shows_no_names_when_nothing_sunk(
        self, game: Game
    ) -> None:
        """Tally should not include parentheses when no ships are sunk."""
        ship = Ship("Destroyer", 2)
        game.opponent.board.place_ship(ship, 0, 0, "H")
        result = game._sunk_summary(game.opponent)
        assert "(" not in result

    def test_sunk_tally_appears_in_play_turn_output(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The sunk tally should appear in the output of play_turn()."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = Game(player1, player2)
        game.setup()
        game.play_turn()
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "Opponent's ships sunk:" in captured.out


# ---------------------------------------------------------------------------
# Check winner tests
# ---------------------------------------------------------------------------

class TestCheckWinner:
    """Tests that verify check_winner() correctly detects game-ending conditions."""

    def test_no_winner_with_ships_afloat(self, game: Game) -> None:
        """check_winner() should return False when ships are still afloat."""
        ship = Ship("Destroyer", 2)
        game.opponent.board.place_ship(ship, 0, 0, "H")
        assert game.check_winner(game.opponent) is False

    def test_winner_detected_when_all_ships_sunk(self, game: Game) -> None:
        """check_winner() should return True when all ships are sunk."""
        ship = Ship("Destroyer", 1)
        game.opponent.board.place_ship(ship, 0, 0, "H")
        ship.hit()
        assert game.check_winner(game.opponent) is True

    def test_no_winner_until_last_ship_sunk(self, game: Game) -> None:
        """check_winner() should return False until every ship is sunk."""
        ship1 = Ship("Destroyer", 1)
        ship2 = Ship("Submarine", 1)
        game.opponent.board.place_ship(ship1, 0, 0, "H")
        game.opponent.board.place_ship(ship2, 2, 0, "H")
        ship1.hit()
        assert game.check_winner(game.opponent) is False
        ship2.hit()
        assert game.check_winner(game.opponent) is True


# ---------------------------------------------------------------------------
# Run tests
# ---------------------------------------------------------------------------

class TestRun:
    """Tests that verify the game loop runs correctly end to end."""

    def test_game_ends_when_all_ships_sunk(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The game loop should end and announce a winner when all ships are sunk."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = Game(player1, player2)
        game.run()
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "wins!" in captured.out

    def test_winner_name_appears_in_output(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The winner's name should appear in the game output."""
        player1 = DeterministicPlayer("Alice")
        player2 = DeterministicPlayer("Bob")
        game = Game(player1, player2)
        game.run()
        captured = capsys.readouterr()  # type: ignore[assignment]
        assert "Alice" in captured.out or "Bob" in captured.out
