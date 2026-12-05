"""Exact draw-tree calculation for the Nasus curve (no Monte Carlo)."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from math import comb


@dataclass(frozen=True)
class NasusProbabilities:
    two_drop_probability: float
    ramp_probability: float
    ramp_and_empyrean_probability: float

    @property
    def empyrean_given_ramp_probability(self) -> float | None:
        if self.ramp_probability == 0:
            return None
        return self.ramp_and_empyrean_probability / self.ramp_probability


def _hands(counts: tuple[int, ...], size: int):
    """Yield category counts and the number of physical hands they represent."""
    if len(counts) == 1:
        if 0 <= size <= counts[0]:
            yield (size,), comb(counts[0], size)
        return
    for copies in range(max(0, size - sum(counts[1:])), min(counts[0], size) + 1):
        for rest, weight in _hands(counts[1:], size - copies):
            yield (copies, *rest), comb(counts[0], copies) * weight


@dataclass(frozen=True)
class NasusCalculator:
    """Play a turn-1 unit, two legal turn-2 ramps, and find Empyrean by turn 3.

    Mulligans are extra available opening cards, matching the existing
    cards-seen approximation. All categories except crab/two_drops are disjoint.
    Crab is included in two_drops, and is preferred whenever available on turn 1.
    """

    deck_size: int = 39
    two_drops: int = 9
    crab_copies: int = 3
    fyc_copies: int = 3
    lfs_copies: int = 3
    ret_copies: int = 3
    empyrean_copies: int = 3
    opening_hand_size: int = 4
    cards_mulliganed: int = 2

    def __post_init__(self) -> None:
        if not all(isinstance(value, int) for value in vars(self).values()):
            raise TypeError("all calculator values must be integers")
        if self.deck_size <= 0:
            raise ValueError("deck_size must be positive")
        if self.two_drops < 0 or not 0 <= self.crab_copies <= self.two_drops:
            raise ValueError("crab_copies must be between 0 and two_drops")
        if any(copies < 0 for copies in self._counts):
            raise ValueError("card counts must be nonnegative and fit in the deck")
        if not 0 <= self.opening_hand_size <= self.deck_size:
            raise ValueError("opening_hand_size must be between 0 and deck_size")
        if not 0 <= self.cards_mulliganed <= min(2, self.opening_hand_size):
            raise ValueError("cards_mulliganed must be between 0 and 2 and fit in the opening hand")
        if self.opening_hand_size + self.cards_mulliganed + 3 > self.deck_size:
            raise ValueError("opening cards and three normal turn draws must fit in the deck")

    @property
    def _counts(self) -> tuple[int, ...]:
        other = self.deck_size - (
            self.two_drops + self.fyc_copies + self.lfs_copies
            + self.ret_copies + self.empyrean_copies
        )
        return (
            self.crab_copies, self.two_drops - self.crab_copies,
            self.fyc_copies, self.lfs_copies, self.ret_copies,
            self.empyrean_copies, other,
        )

    def probabilities(self) -> NasusProbabilities:
        """Return unconditional checkpoint probabilities under one play policy.

        Prefer fyc/lfs first, and a drawing spell as the second ramp. If only
        ret is available, it can only lead into another ret. These choices
        maximize ramp success and then Empyrean availability without looking
        at unrevealed cards. Only the first ret draws on crab; a second ret
        does not. An exhausted deck supplies no further cards.
        """
        # After the turn-1 checkpoint, collapse all units and filler into X.
        # Hand: F, L, R, E. Remaining deck: F, L, R, E, X.
        fyc, lfs, ret, empyrean = range(4)
        before_first, finished = -1, 3

        @cache
        def evaluate(
            hand: tuple[int, ...], deck: tuple[int, ...],
            crab: bool, first: int, draws: int,
        ) -> tuple[float, float]:
            remaining = sum(deck)
            if draws and remaining:
                ramp, full = 0.0, 0.0
                for card, copies in enumerate(deck):
                    if not copies:
                        continue
                    next_deck = list(deck)
                    next_deck[card] -= 1
                    next_hand = list(hand)
                    if card < len(hand):
                        next_hand[card] += 1
                    branch_ramp, branch_full = evaluate(
                        tuple(next_hand), tuple(next_deck), crab, first, draws - 1
                    )
                    ramp += copies / remaining * branch_ramp
                    full += copies / remaining * branch_full
                return ramp, full

            if first == finished:
                # All applicable ramp draws resolved. Include the turn-3 draw.
                hit = 1.0 if hand[empyrean] else (
                    deck[empyrean] / remaining if remaining else 0.0
                )
                return 1.0, hit

            options = {
                before_first: (fyc, lfs, ret),
                fyc: (lfs, ret),
                lfs: (fyc, ret),
                ret: (ret,),
            }[first]
            card = next((card for card in options if hand[card]), None)
            if card is None:
                return 0.0, 0.0
            next_hand = list(hand)
            next_hand[card] -= 1
            return evaluate(
                tuple(next_hand), deck, crab,
                card if first == before_first else finished,
                int(card != ret or (crab and first != ret)),
            )

        seen = self.opening_hand_size + self.cards_mulliganed + 1
        denominator = comb(self.deck_size, seen)
        ramp, full = 0.0, 0.0
        counts = self._counts
        for hand, weight in _hands(counts, seen):
            if not hand[0] and not hand[1]:
                continue
            deck = tuple(total - held for total, held in zip(counts, hand))
            branch_ramp, branch_full = evaluate(
                hand[2:6], (*deck[2:6], deck[0] + deck[1] + deck[6]),
                bool(hand[0]), before_first, 1 + int(bool(hand[0])),
            )
            ramp += weight / denominator * branch_ramp
            full += weight / denominator * branch_full

        two_drop = 1 - comb(self.deck_size - self.two_drops, seen) / denominator
        return NasusProbabilities(two_drop, ramp, full)
