"""Battleship game implementation using object-oriented programming."""

from abc import ABC, abstractmethod


class Ship:
    """A class representing a ship in the Battleship game."""

    def __init__(self, name: str, size: int) -> None:
        """Initialize a ship with a name, size, and zero hits."""
        self.name: str = name
        self.size: int = size
        self.hits: int = 0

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
        """Print the board to the terminal."""
        letters = "ABCDEFGHIJ"
        print("  " + " ".join(letters))
        for index, row in enumerate(self.grid):
            print(str(index + 1) + " " + " ".join(row))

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
        elif direction == "V":
            if row + ship.size > self.size:
                return False
            for i in range(ship.size):
                if self.grid[row + i][col] != "~":
                    return False
            for i in range(ship.size):
                self.grid[row + i][col] = "S"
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
