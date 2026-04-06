"""Battleship game implementation using object-oriented programming."""

import os
import random
import sys
from abc import ABC, abstractmethod


class Ship:
    """A class representing a ship in the Battleship game."""

    def __init__(self, name: str, size: int) -> None:
        """Initialize a ship with a name, size, and zero hits."""
        self.name: str = name
        self.size: int = size
        self.hits: int = 0
        self.coords: list[tuple[int, int]] = []

    def is_sunk(self) -> bool:
        """Check if the ship is sunk."""
        return self.hits >= self.size

    def hit(self) -> None:
        """Register a hit on the ship."""
        self.hits += 1


class Board:
    """A class representing the game board for Battleship."""

    def __init__(self) -> None:
        """Initialize an empty 10x10 game board."""
        self.size: int = 10
        self.grid: list[list[str]] = [["~"] * self.size for _ in range(self.size)]
        self.ships: list[Ship] = []

    def display(self) -> None:
        """Print the board showing all cells including ship positions."""
        letters = "ABCDEFGHIJ"
        print("  " + " ".join(letters))
        for index, row in enumerate(self.grid):
            print(str(index + 1) + " " + " ".join(row))

    def display_hidden(self) -> None:
        """Print the board hiding ship positions — used for the opponent's board."""
        letters = "ABCDEFGHIJ"
        print("  " + " ".join(letters))
        for index, row in enumerate(self.grid):
            hidden_row = ["~" if cell == "S" else cell for cell in row]
            print(str(index + 1) + " " + " ".join(hidden_row))

    def place_ship(self, ship: Ship, row: int, col: int, direction: str) -> bool:
        """Place a ship on the board if it fits and does not overlap."""
        if direction not in ("H", "V"):
            return False
        if direction == "H":
            if col + ship.size > self.size:
                return False
            for i in range(ship.size):
                if self.grid[row][col + i] != "~":
                    return False
            for i in range(ship.size):
                self.grid[row][col + i] = "S"
            ship.coords = [(row, col + i) for i in range(ship.size)]
        elif direction == "V":
            if row + ship.size > self.size:
                return False
            for i in range(ship.size):
                if self.grid[row + i][col] != "~":
                    return False
            for i in range(ship.size):
                self.grid[row + i][col] = "S"
            ship.coords = [(row + i, col) for i in range(ship.size)]
        self.ships.append(ship)
        return True


class Player(ABC):
    """An abstract base class representing a player in the Battleship game."""

    def __init__(self, name: str) -> None:
        """Initialize a player with a name, an empty board, and no guesses."""
        self.name: str = name
        self.board: Board = Board()
        self.guesses: set[tuple[int, int]] = set()

    def has_guessed(self, row: int, col: int) -> bool:
        """Return True if this coordinate has already been guessed."""
        return (row, col) in self.guesses

    def record_guess(self, row: int, col: int) -> None:
        """Record a guess made by the player."""
        self.guesses.add((row, col))

    @abstractmethod
    def make_guess(self) -> tuple[int, int]:
        """Make a guess — must be implemented by all subclasses."""


class HumanPlayer(Player):
    """A human-controlled player who enters guesses via the keyboard."""

    def make_guess(self) -> tuple[int, int]:
        """Prompt the human player to enter a valid, unguessed coordinate."""
        letters = "ABCDEFGHIJ"
        while True:
            raw = input("Enter your guess (e.g. A5): ").strip().upper()
            if len(raw) < 2:
                print("Invalid input. Try again.")
                continue
            col_letter = raw[0]
            row_part = raw[1:]
            if col_letter not in letters:
                print("Invalid column. Use A-J.")
                continue
            if not row_part.isdigit() or not 1 <= int(row_part) <= 10:
                print("Invalid row. Use 1-10.")
                continue
            col = letters.index(col_letter)
            row = int(row_part) - 1
            if self.has_guessed(row, col):
                print("You already guessed that. Try again.")
                continue
            return (row, col)


class ComputerPlayer(Player, ABC):
    """An abstract base class for computer-controlled players."""

    def __init__(self, name: str) -> None:
        """Initialize with a full list of unguessed cells."""
        super().__init__(name)
        self.unguessed: list[tuple[int, int]] = [
            (row, col) for row in range(10) for col in range(10)
        ]

    @abstractmethod
    def make_guess(self) -> tuple[int, int]:
        """Make a guess — must be implemented by specific AI strategies."""


class HuntTargetComputer(ComputerPlayer):
    """A computer player that hunts randomly then targets adjacent cells on a hit."""

    def __init__(self, name: str) -> None:
        """Initialize with empty hit tracking and target queue."""
        super().__init__(name)
        self.hits: list[tuple[int, int]] = []
        self.target_queue: list[tuple[int, int]] = []

    def make_guess(self) -> tuple[int, int]:
        """Return the next guess using hunt or target mode."""
        while self.target_queue:
            candidate = self.target_queue.pop(0)
            if not self.has_guessed(*candidate):
                return candidate
        for cell in self.unguessed:
            if not self.has_guessed(*cell):
                return cell
        return self.unguessed[0]

    def register_hit(self, row: int, col: int) -> None:
        """Record a hit and add adjacent cells to the target queue."""
        self.hits.append((row, col))
        for delta_row, delta_col in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_row = row + delta_row
            new_col = col + delta_col
            if (
                0 <= new_row <= 9
                and 0 <= new_col <= 9
                and not self.has_guessed(new_row, new_col)
                and (new_row, new_col) not in self.target_queue
            ):
                self.target_queue.append((new_row, new_col))

    def register_sunk(self, ship_coords: list[tuple[int, int]]) -> None:
        """Remove sunk ship coords from hits and clean up the target queue."""
        for coord in ship_coords:
            if coord in self.hits:
                self.hits.remove(coord)
        self.target_queue = [
            cell for cell in self.target_queue if cell not in ship_coords
        ]


class ProbabilityComputer(ComputerPlayer):
    """A computer player that guesses based on probability mapping."""

    def __init__(self, name: str, ship_sizes: list[int]) -> None:
        """Initialize with ship sizes to track remaining ships."""
        super().__init__(name)
        self.remaining_ships: list[int] = ship_sizes
        self.probability_grid: list[list[int]] = [[0] * 10 for _ in range(10)]

    def _reset_probability_grid(self) -> None:
        """Reset all probability scores to zero."""
        self.probability_grid = [[0] * 10 for _ in range(10)]

    def _is_cell_available(self, row: int, col: int) -> bool:
        """Return True if a cell is empty and has not been guessed."""
        return not self.has_guessed(row, col)

    def _update_probabilities(self) -> None:
        """Calculate probability scores for every cell based on remaining ships."""
        self._reset_probability_grid()
        for size in self.remaining_ships:
            for row in range(10):
                for col in range(10):
                    if col + size <= 10:
                        if all(
                            self._is_cell_available(row, col + i) for i in range(size)
                        ):
                            for i in range(size):
                                self.probability_grid[row][col + i] += 1
                    if row + size <= 10:
                        if all(
                            self._is_cell_available(row + i, col) for i in range(size)
                        ):
                            for i in range(size):
                                self.probability_grid[row + i][col] += 1

    def make_guess(self) -> tuple[int, int]:
        """Return the cell with the highest probability score."""
        self._update_probabilities()
        best_score = -1
        best_cell = (0, 0)
        for row in range(10):
            for col in range(10):
                score = self.probability_grid[row][col]
                if score > best_score and not self.has_guessed(row, col):
                    best_score = score
                    best_cell = (row, col)
        return best_cell

    def register_sunk(self, size: int) -> None:
        """Remove the smallest matching ship from remaining ships."""
        if size in self.remaining_ships:
            self.remaining_ships.remove(size)


class Game:
    """Coordinates two players and runs the Battleship game loop."""

    SHIPS: list[tuple[str, int]] = [
        ("Carrier", 5),
        ("Battleship", 4),
        ("Cruiser", 3),
        ("Submarine", 3),
        ("Destroyer", 2),
    ]

    def __init__(self, player1: Player, player2: Player) -> None:
        """Initialize the game with two players."""
        self.player1: Player = player1
        self.player2: Player = player2
        self.current_player: Player = player1
        self.opponent: Player = player2

    def _clear_screen(self) -> None:
        """Clear the terminal screen unless running in test mode."""
        if not os.getenv("TESTING"):
            sys.stdout.write("\033[2J\033[H")
            sys.stdout.flush()

    def _switch_turns(self) -> None:
        """Swap the current player and opponent."""
        self.current_player, self.opponent = self.opponent, self.current_player

    def _setup_board(self, player: Player) -> None:
        """Place all ships randomly on a player's board."""
        for name, size in self.SHIPS:
            ship = Ship(name, size)
            placed = False
            while not placed:
                row = random.randint(0, 9)
                col = random.randint(0, 9)
                direction = random.choice(["H", "V"])
                placed = player.board.place_ship(ship, row, col, direction)

    def setup(self) -> None:
        """Set up both players' boards."""
        self._setup_board(self.player1)
        self._setup_board(self.player2)

    def _sunk_summary(self, player: Player) -> str:
        """Return a tally string of sunk ships for the given player's board."""
        total = len(player.board.ships)
        sunk_ships = [ship for ship in player.board.ships if ship.is_sunk()]
        sunk_count = len(sunk_ships)
        if sunk_count == 0:
            return f"Opponent's ships sunk: 0/{total}"
        names = ", ".join(ship.name for ship in sunk_ships)
        return f"Opponent's ships sunk: {sunk_count}/{total} ({names})"

    def process_guess(
        self, guesser: Player, target: Player, row: int, col: int
    ) -> bool:
        """Process a guess against the target's board. Return True if a hit."""
        guesser.record_guess(row, col)
        cell = target.board.grid[row][col]
        if cell == "S":
            target.board.grid[row][col] = "X"
            print(f"{guesser.name} got a HIT at ({row + 1}, {col + 1})!")
            for ship in target.board.ships:
                if (row, col) in ship.coords:
                    ship.hit()
                    if ship.is_sunk():
                        print(f"{guesser.name} sunk the {ship.name}!")
            return True
        else:
            target.board.grid[row][col] = "O"
            print(f"{guesser.name} missed at ({row + 1}, {col + 1}).")
            return False

    def check_winner(self, player: Player) -> bool:
        """Return True if all of the player's ships have been sunk."""
        return all(ship.is_sunk() for ship in player.board.ships)

    def play_turn(self) -> None:
        """Play a single turn for the current player."""
        self._clear_screen()
        print(f"{self.current_player.name}'s turn.")
        print("\nYour board:")
        self.current_player.board.display()
        print("\nOpponent's board:")
        self.opponent.board.display_hidden()
        print(f"\n{self._sunk_summary(self.opponent)}")
        row, col = self.current_player.make_guess()
        self.process_guess(self.current_player, self.opponent, row, col)
        print(f"\n{self._sunk_summary(self.opponent)}")

    def run(self) -> None:
        """Run the main game loop until one player wins."""
        self.setup()
        self._clear_screen()
        print("Welcome to Battleship!")
        while True:
            self.play_turn()
            if self.check_winner(self.opponent):
                print(f"\n{self.current_player.name} wins!")
                break
            self._switch_turns()
