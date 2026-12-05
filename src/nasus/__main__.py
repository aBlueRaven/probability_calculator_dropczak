"""Command-line interface for the Nasus scenario."""

import argparse

from src.nasus import NasusCalculator


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calculate the Nasus turn-1 unit, turn-2 ramps, turn-3 Empyrean curve.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    for name, default, help_text in (
        ("deck_size", 39, "total cards in the deck"),
        ("two_drops", 9, "total two-drops, including crab"),
        ("crab_copies", 3, "two-drops that draw a card when played"),
        ("fyc_copies", 3, "copies of fyc"),
        ("lfs_copies", 3, "copies of lfs"),
        ("ret_copies", 3, "copies of ret"),
        ("empyrean_copies", 3, "copies of Empyrean"),
        ("opening_hand_size", 4, "opening hand size"),
        ("mulliganed", 2, "extra available opening cards (cards-seen approximation)"),
    ):
        parser.add_argument(f"--{name}", type=int, default=default, help=help_text)
    parameters = vars(parser.parse_args())
    parameters["cards_mulliganed"] = parameters.pop("mulliganed")
    try:
        calculator = NasusCalculator(**parameters)
    except (TypeError, ValueError) as error:
        parser.error(str(error))
    result = calculator.probabilities()
    print("Nasus scenario (mulligans count as extra available opening cards)")
    print(f"Turn-1 two-drop: {result.two_drop_probability:.4%}")
    print(f"Turn-1 two-drop + turn-2 ramps: {result.ramp_probability:.4%}")
    print(f"Full curve, including Empyrean by turn 3: {result.ramp_and_empyrean_probability:.4%}")
    conditional = result.empyrean_given_ramp_probability
    print(
        "Empyrean by turn 3 given ramp success: "
        + ("N/A (no successful ramps)" if conditional is None else f"{conditional:.4%}")
    )


if __name__ == "__main__":
    main()
