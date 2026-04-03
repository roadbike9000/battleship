"A simple implementation of a Ship class for the Battleship game."


class Ship:
    """A class representing a ship in the Battleship game."""

    def __init__(self, name, size):
        self.name = name
        self.size = size
        self.hits = 0

    def is_sunk(self):
        """Check if the ship is sunk."""
        return self.hits >= self.size

    def hit(self):
        """Register a hit on the ship."""
        self.hits += 1


# Create two ships: one with size 3 and another with size 2
destroyer = Ship("Destroyer", 3)
submarine = Ship("Submarine", 2)

# Hit the destroyer twice and leave the submarine unhit
destroyer.hit()
destroyer.hit()
print(
    f"{destroyer.name} is sunk: {destroyer.is_sunk()}"
)  # Output: Destroyer is sunk: False

# Hit the destroyer one more time to sink it
destroyer.hit()
print(f"{destroyer.name} is sunk: {destroyer.is_sunk()}")

# Submarine is untouched, so it should not be sunk
print(f"{submarine.name} is sunk: {submarine.is_sunk()}")
