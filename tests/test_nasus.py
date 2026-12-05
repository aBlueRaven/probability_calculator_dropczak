import unittest
from itertools import permutations

from src.nasus import NasusCalculator


def exhaustive_outcomes(order, seen):
    """Independent oracle: try every legal unit and ordered pair on a fixed deck."""
    initial = list(order[:seen])
    two_drop = "C" in initial or "U" in initial
    ramp, full = False, False
    for unit in ("C", "U"):
        if unit not in initial:
            continue
        turn_two = initial.copy()
        turn_two.remove(unit)
        position = seen
        # Crab's draw, then the normal turn-2 draw.
        for _ in range(1 + (unit == "C")):
            if position < len(order):
                turn_two.append(order[position])
                position += 1
        for first, second in ("RR", "FR", "RF", "LR", "RL", "FL", "LF"):
            if first not in turn_two:
                continue
            # ret cannot draw into a previously unavailable fyc/lfs.
            if first == "R" and second != "R" and second not in turn_two:
                continue
            hand = turn_two.copy()
            next_position = position
            legal = True
            rets_played = 0
            for spell in (first, second):
                if spell not in hand:
                    legal = False
                    break
                hand.remove(spell)
                if spell == "R":
                    rets_played += 1
                draws = spell != "R" or (unit == "C" and rets_played == 1)
                if draws and next_position < len(order):
                    hand.append(order[next_position])
                    next_position += 1
            if legal:
                ramp = True
                if next_position < len(order):
                    hand.append(order[next_position])  # Normal turn-3 draw.
                full |= "E" in hand
    return two_drop, ramp, full


class NasusCalculatorTests(unittest.TestCase):
    def test_matches_every_legal_sequence_on_exhaustive_small_decks(self) -> None:
        for deck, opening, mulliganed in (
            ("CUFLRREX", 1, 0),
            ("UUFLRREX", 1, 0),
            ("CCFRREXX", 1, 1),
            ("CRFEXX", 0, 0),
            ("CRRXXXE", 0, 0),  # Only the first ret draws on crab.
            ("CLLEXX", 0, 0),  # Two lfs are not a valid pair.
        ):
            with self.subTest(deck=deck, opening=opening, mulliganed=mulliganed):
                calculator = NasusCalculator(
                    deck_size=len(deck),
                    two_drops=deck.count("C") + deck.count("U"),
                    crab_copies=deck.count("C"),
                    fyc_copies=deck.count("F"),
                    lfs_copies=deck.count("L"),
                    ret_copies=deck.count("R"),
                    empyrean_copies=deck.count("E"),
                    opening_hand_size=opening,
                    cards_mulliganed=mulliganed,
                )
                orders = set(permutations(deck))
                totals = [0, 0, 0]
                for order in orders:
                    outcome = exhaustive_outcomes(order, opening + mulliganed + 1)
                    for index, success in enumerate(outcome):
                        totals[index] += success
                result = calculator.probabilities()
                for actual, total in zip(
                    (result.two_drop_probability, result.ramp_probability,
                     result.ramp_and_empyrean_probability),
                    totals,
                ):
                    self.assertAlmostEqual(actual, total / len(orders))

    def test_oracle_distinguishes_ret_ordering_and_second_spell_draw(self) -> None:
        # C is turn 1; R and X are the crab and turn-2 draws.
        self.assertEqual(exhaustive_outcomes("CRXFEX", 1), (True, False, False))
        # F first can find R; R's draw on crab then finds E.
        self.assertEqual(exhaustive_outcomes("CFXREX", 1), (True, True, True))
        # R first can find another R.
        self.assertEqual(exhaustive_outcomes("CRXREX", 1), (True, True, True))
        # Second ret does not draw: X is turn 3, so E remains in the deck.
        self.assertEqual(exhaustive_outcomes("CRXRXE", 1), (True, True, False))
        # E appears on the second ramp's draw; turn-3 draw is X.
        self.assertEqual(exhaustive_outcomes("CFLXEX", 1), (True, True, True))
        # A non-crab cannot use ret to draw the second ret.
        self.assertEqual(exhaustive_outcomes("URXREX", 1), (True, False, False))

    def test_no_empyrean_preserves_ramp_probability(self) -> None:
        with_empyrean = NasusCalculator().probabilities()
        without_empyrean = NasusCalculator(empyrean_copies=0).probabilities()
        self.assertAlmostEqual(
            with_empyrean.ramp_probability, without_empyrean.ramp_probability
        )
        self.assertEqual(without_empyrean.ramp_and_empyrean_probability, 0.0)
        self.assertEqual(without_empyrean.empyrean_given_ramp_probability, 0.0)

    def test_no_ramps_has_undefined_conditional_probability(self) -> None:
        result = NasusCalculator(fyc_copies=0, lfs_copies=0, ret_copies=0).probabilities()
        self.assertEqual(result.ramp_probability, 0.0)
        self.assertEqual(result.ramp_and_empyrean_probability, 0.0)
        self.assertIsNone(result.empyrean_given_ramp_probability)

    def test_invalid_inputs(self) -> None:
        for parameters in (
            {"deck_size": 0},
            {"two_drops": -1},
            {"crab_copies": 10},
            {"crab_copies": -1},
            {"fyc_copies": -1},
            {"empyrean_copies": 30},
            {"opening_hand_size": -1},
            {"opening_hand_size": 35},
            {"cards_mulliganed": 3},
            {"opening_hand_size": 1, "cards_mulliganed": 2},
        ):
            with self.subTest(parameters=parameters), self.assertRaises(ValueError):
                NasusCalculator(**parameters)
        with self.assertRaises(TypeError):
            NasusCalculator(ret_copies=1.5)


if __name__ == "__main__":
    unittest.main()
