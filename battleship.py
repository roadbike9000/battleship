"""A simple implementation of a Ship class for the Battleship game."""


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
        """
        Place a ship on the board if it fits and does not overlap.
        Ret
        """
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
