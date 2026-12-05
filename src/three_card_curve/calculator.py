"""Joint probabilities for three distinct cards with separate draw deadlines."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import comb


@dataclass(frozen=True)
class ThreeCardCurveCalculator:
    """Find each card by its turn, including earlier draws and that turn's draw.

    As in the two-card combo scenario, mulligans add cards seen before turn 0.
    This is a cards-seen model, not a simulation of a mulligan keep policy.
    """

    deck_size: int = 39
    card_a_copies: int = 3
    card_b_copies: int = 3
    card_c_copies: int = 3
    card_a_turn: int = 1
    card_b_turn: int = 2
    card_c_turn: int = 3
    opening_hand_size: int = 4
    cards_mulliganed: int = 2

    def __post_init__(self) -> None:
        values = (
            self.deck_size,
            *self._copies,
            *self._turns,
            self.opening_hand_size,
            self.cards_mulliganed,
        )
        if not all(isinstance(value, int) for value in values):
            raise TypeError("all calculator values must be integers")
        if self.deck_size <= 0:
            raise ValueError("deck_size must be positive")
        if any(copies < 0 for copies in self._copies):
            raise ValueError("card copy counts cannot be negative")
        if sum(self._copies) > self.deck_size:
            raise ValueError("card A, B, and C copies must fit in the deck")
        if any(turn < 0 for turn in self._turns):
            raise ValueError("turns cannot be negative")
        if not 0 <= self.opening_hand_size <= self.deck_size:
            raise ValueError("opening_hand_size must be between 0 and deck_size")
        if not 0 <= self.cards_mulliganed <= min(2, self.opening_hand_size):
            raise ValueError("cards_mulliganed must be between 0 and 2 and fit in the opening hand")
        if max(self.cards_seen_by_deadline) > self.deck_size:
            raise ValueError("cards seen by each deadline cannot exceed deck_size")

    @property
    def _copies(self) -> tuple[int, int, int]:
        return self.card_a_copies, self.card_b_copies, self.card_c_copies

    @property
    def _turns(self) -> tuple[int, int, int]:
        return self.card_a_turn, self.card_b_turn, self.card_c_turn

    @property
    def cards_seen_by_deadline(self) -> tuple[int, int, int]:
        initial_cards = self.opening_hand_size + self.cards_mulliganed
        return tuple(initial_cards + turn for turn in self._turns)

    def success_probability(self) -> float:
        """Return the joint chance of at least one of each card by its deadline."""
        # Inclusion-exclusion over the three events "miss this card's deadline".
        # Fractions avoid cancellation errors for very small probabilities.
        probability = Fraction(0)
        for mask in range(8):
            missed_deadlines = sorted(
                (deadline, copies)
                for index, (deadline, copies) in enumerate(
                    zip(self.cards_seen_by_deadline, self._copies)
                )
                if mask & (1 << index)
            )
            chance = Fraction(1)
            blocked_cards = sum(copies for _, copies in missed_deadlines)
            previous_deadline = 0
            for deadline, copies in missed_deadlines:
                draws = deadline - previous_deadline
                remaining = self.deck_size - previous_deadline
                allowed = remaining - blocked_cards
                if draws > allowed:
                    chance = Fraction(0)
                    break
                chance *= Fraction(comb(allowed, draws), comb(remaining, draws))
                # These copies were excluded up to this deadline, but can now
                # appear in later draws without violating the selected misses.
                blocked_cards -= copies
                previous_deadline = deadline
            probability += (-1) ** len(missed_deadlines) * chance
        return float(probability)
