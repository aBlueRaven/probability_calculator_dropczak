import argparse

from src.kennen_nocturne import KennenNocturneScenario


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Calculate how many Nocturnes Kennen can cast through chained "
            "Stacked Decks and Lightning Rushes."
        ),
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--cards_in_deck",
        type=int,
        default=30,
        help="cards in the deck when the example starts",
    )
    parser.add_argument(
        "--search_cards_in_hand",
        type=int,
        default=1,
        help="combined Stacked Deck/Lightning Rush copies in hand",
    )
    parser.add_argument(
        "--search_cards_left_in_deck",
        type=int,
        default=5,
        help="combined Stacked Deck/Lightning Rush copies still in the deck",
    )
    parser.add_argument(
        "--runes_available",
        type=int,
        default=2,
        help="runes available to pay for search-card casts",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    scenario = KennenNocturneScenario(
        cards_in_deck=args.cards_in_deck,
        search_cards_in_hand=args.search_cards_in_hand,
        search_cards_left_in_deck=args.search_cards_left_in_deck,
        runes_available=args.runes_available,
    )

    print("############################")
    print(f"Cards in deck: {args.cards_in_deck}")
    print(f"Stacked Deck/Lightning Rush in hand: {args.search_cards_in_hand}")
    print(
        "Stacked Deck/Lightning Rush left in deck: "
        f"{args.search_cards_left_in_deck}"
    )
    print(f"Runes available: {args.runes_available}")
    print("############################")
    print(f"At least one Nocturne: {scenario.at_least(1):.2%}")
    print(f"Exactly two Nocturnes: {scenario.exactly(2):.2%}")
    print(f"All three Nocturnes: {scenario.exactly(3):.2%}")

    for nocturnes, probability in scenario.distribution().items():
        print(f"Exactly {nocturnes}: {probability:.2%}")


if __name__ == "__main__":
    main()
