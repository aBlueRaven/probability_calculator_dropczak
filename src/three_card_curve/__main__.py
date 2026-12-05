"""Command-line interface for the three-card curve scenario."""

import argparse

from src.three_card_curve import ThreeCardCurveCalculator


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calculate the joint odds of A, B, and C by separate turns.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--deck_size", type=int, default=39, help="total cards in the deck")
    parser.add_argument("--opening_hand_size", type=int, default=4, help="opening hand size")
    parser.add_argument(
        "--mulliganed", type=int, choices=range(3), default=2,
        help="extra cards seen from mulligans before turn 1",
    )
    for letter, default_turn in zip("abc", (1, 2, 3)):
        parser.add_argument(
            f"--card_{letter}_copies", type=int, default=3,
            help=f"copies of card {letter.upper()} in the deck",
        )
        parser.add_argument(
            f"--card_{letter}_turn", type=int, default=default_turn,
            help=f"turn by which card {letter.upper()} is needed (includes that turn's draw)",
        )
    parameters = vars(parser.parse_args())
    parameters["cards_mulliganed"] = parameters.pop("mulliganed")
    try:
        calculator = ThreeCardCurveCalculator(**parameters)
    except (TypeError, ValueError) as error:
        parser.error(str(error))

    print(f"Deck size: {calculator.deck_size}")
    print(f"Opening hand: {calculator.opening_hand_size}; mulliganed: {calculator.cards_mulliganed}")
    for letter, seen in zip("abc", calculator.cards_seen_by_deadline):
        copies = parameters[f"card_{letter}_copies"]
        turn = parameters[f"card_{letter}_turn"]
        print(f"Card {letter.upper()}: {copies} copies, needed by turn {turn} ({seen} cards seen)")
    print(f"All three cards by their turns: {calculator.success_probability():.2%}")


if __name__ == "__main__":
    main()
