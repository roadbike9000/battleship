"""Entry point for the Battleship game.

Run this file to start a new game:
    python main.py
"""

from battleship import Game, HumanPlayer, HuntTargetComputer, ProbabilityComputer


def choose_opponent() -> HuntTargetComputer | ProbabilityComputer:
    """Prompt the player to choose a computer opponent."""
    print("\nChoose your opponent:")
    print("  1. Hunt/Target AI   — hunts randomly, then targets after a hit")
    print("  2. Probability AI   — calculates the most likely cell each turn")
    while True:
        choice = input("\nEnter 1 or 2: ").strip()
        if choice == "1":
            return HuntTargetComputer("Computer")
        if choice == "2":
            ship_sizes = [5, 4, 3, 3, 2]
            return ProbabilityComputer("Computer", ship_sizes)
        print("Invalid choice. Please enter 1 or 2.")


def main() -> None:
    """Set up and run a game of Battleship."""
    print("=" * 40)
    print("        Welcome to Battleship!")
    print("=" * 40)

    name = input("\nEnter your name: ").strip() or "Player"
    human = HumanPlayer(name)
    computer = choose_opponent()

    print(f"\nStarting game: {human.name} vs {computer.name}")
    print("Ships are being placed...\n")

    game = Game(human, computer)
    game.run()


if __name__ == "__main__":
    main()
