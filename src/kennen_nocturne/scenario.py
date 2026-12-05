"""Probability calculations for Kennen finding Nocturne in Riftbound."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import comb


@dataclass(frozen=True)
class KennenNocturneScenario:
    """Calculate Nocturnes cast through chained three-card looks.

    Stacked Deck and Lightning Rush are combined as ``search_cards`` because
    they have the same effect for this calculation. Every looked-at Nocturne
    is cast. At most one looked-at search card is put into hand; all other
    looked-at cards are recycled and cannot be reached again in the chain.
    """

    cards_in_deck: int = 30
    search_cards_in_hand: int = 1
    search_cards_left_in_deck: int = 5
    runes_available: int = 2

    total_nocturnes: int = 3
    total_search_cards: int = 6
    look_size: int = 3

    def __post_init__(self) -> None:
        values = (
            self.cards_in_deck,
            self.search_cards_in_hand,
            self.search_cards_left_in_deck,
            self.runes_available,
            self.total_nocturnes,
            self.total_search_cards,
            self.look_size,
        )
        if not all(isinstance(value, int) for value in values):
            raise TypeError("all scenario values must be integers")
        if self.cards_in_deck < 0:
            raise ValueError("cards_in_deck cannot be negative")
        if self.search_cards_in_hand < 0:
            raise ValueError("search_cards_in_hand cannot be negative")
        if self.search_cards_left_in_deck < 0:
            raise ValueError("search_cards_left_in_deck cannot be negative")
        if self.runes_available < 0:
            raise ValueError("runes_available cannot be negative")
        if self.total_nocturnes < 0 or self.total_search_cards < 0:
            raise ValueError("total card counts cannot be negative")
        if self.look_size <= 0:
            raise ValueError("look_size must be positive")
        if self.total_nocturnes != 3:
            raise ValueError("the Kennen scenario requires exactly three Nocturnes")
        if self.search_cards_in_hand + self.search_cards_left_in_deck > (
            self.total_search_cards
        ):
            raise ValueError("only six Stacked Deck/Lightning Rush cards exist")
        if self.total_nocturnes + self.search_cards_left_in_deck > (
            self.cards_in_deck
        ):
            raise ValueError("Nocturnes and search cards do not fit in the deck")

    def distribution(self) -> dict[int, float]:
        """Return the probability of casting exactly zero through three Nocturnes."""
        probabilities = self._distribution_fraction()
        return {
            nocturnes: float(probabilities[nocturnes])
            if nocturnes < len(probabilities)
            else 0.0
            for nocturnes in range(self.total_nocturnes + 1)
        }

    def exactly(self, nocturnes: int) -> float:
        """Return the probability of casting exactly ``nocturnes`` copies."""
        if not isinstance(nocturnes, int):
            raise TypeError("nocturnes must be an integer")
        if not 0 <= nocturnes <= self.total_nocturnes:
            return 0.0
        return self.distribution()[nocturnes]

    def at_least(self, nocturnes: int) -> float:
        """Return the probability of casting at least ``nocturnes`` copies."""
        if not isinstance(nocturnes, int):
            raise TypeError("nocturnes must be an integer")
        if nocturnes <= 0:
            return 1.0
        return sum(
            probability
            for count, probability in self.distribution().items()
            if count >= nocturnes
        )

    def _distribution_fraction(self) -> tuple[Fraction, ...]:
        return self._calculate_distribution(
            self.cards_in_deck,
            self.total_nocturnes,
            self.search_cards_left_in_deck,
            self.search_cards_in_hand,
            self.runes_available,
            self.look_size,
        )

    @staticmethod
    @lru_cache(maxsize=None)
    def _calculate_distribution(
        cards_remaining: int,
        nocturnes_remaining: int,
        search_cards_remaining: int,
        search_cards_in_hand: int,
        runes_remaining: int,
        look_size: int,
    ) -> tuple[Fraction, ...]:
        if (
            cards_remaining == 0
            or search_cards_in_hand == 0
            or runes_remaining == 0
        ):
            return (Fraction(1),)

        cards_looked_at = min(look_size, cards_remaining)
        other_cards = (
            cards_remaining - nocturnes_remaining - search_cards_remaining
        )
        total_reveals = comb(cards_remaining, cards_looked_at)
        outcomes = [Fraction(0) for _ in range(nocturnes_remaining + 1)]

        for nocturnes_seen in range(
            min(nocturnes_remaining, cards_looked_at) + 1
        ):
            search_limit = min(
                search_cards_remaining, cards_looked_at - nocturnes_seen
            )
            for search_cards_seen in range(search_limit + 1):
                other_cards_seen = (
                    cards_looked_at - nocturnes_seen - search_cards_seen
                )
                if not 0 <= other_cards_seen <= other_cards:
                    continue

                reveal_probability = Fraction(
                    comb(nocturnes_remaining, nocturnes_seen)
                    * comb(search_cards_remaining, search_cards_seen)
                    * comb(other_cards, other_cards_seen),
                    total_reveals,
                )
                later_outcomes = KennenNocturneScenario._calculate_distribution(
                    cards_remaining - cards_looked_at,
                    nocturnes_remaining - nocturnes_seen,
                    search_cards_remaining - search_cards_seen,
                    search_cards_in_hand - 1 + int(search_cards_seen > 0),
                    runes_remaining - 1,
                    look_size,
                )
                for later_nocturnes, probability in enumerate(later_outcomes):
                    outcomes[nocturnes_seen + later_nocturnes] += (
                        reveal_probability * probability
                    )

        return tuple(outcomes)
