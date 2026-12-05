import unittest
from itertools import permutations

from src.three_card_curve import ThreeCardCurveCalculator


class ThreeCardCurveCalculatorTests(unittest.TestCase):
    def test_matches_exhaustive_draw_orders(self) -> None:
        deck = "AABBCX"
        orders = list(permutations(deck))
        for turns in ((1, 2, 3), (3, 1, 2), (2, 2, 2), (0, 1, 4)):
            with self.subTest(turns=turns):
                calculator = ThreeCardCurveCalculator(
                    deck_size=len(deck),
                    card_a_copies=2,
                    card_b_copies=2,
                    card_c_copies=1,
                    card_a_turn=turns[0],
                    card_b_turn=turns[1],
                    card_c_turn=turns[2],
                    opening_hand_size=1,
                    cards_mulliganed=0,
                )
                successes = sum(
                    all(card in order[:1 + turn] for card, turn in zip("ABC", turns))
                    for order in orders
                )
                self.assertAlmostEqual(
                    calculator.success_probability(), successes / len(orders)
                )

    def test_strict_curve_on_three_card_deck(self) -> None:
        calculator = ThreeCardCurveCalculator(
            deck_size=3, card_a_copies=1, card_b_copies=1, card_c_copies=1,
            opening_hand_size=0, cards_mulliganed=0,
        )
        self.assertAlmostEqual(calculator.success_probability(), 1 / 6)

    def test_full_deck_by_all_deadlines_guarantees_success(self) -> None:
        calculator = ThreeCardCurveCalculator(card_a_turn=33, card_b_turn=33, card_c_turn=33)
        self.assertEqual(calculator.success_probability(), 1.0)

    def test_missing_piece_cannot_succeed(self) -> None:
        self.assertEqual(ThreeCardCurveCalculator(card_c_copies=0).success_probability(), 0.0)

    def test_mulligans_are_seen_before_each_deadline(self) -> None:
        calculator = ThreeCardCurveCalculator(cards_mulliganed=2)
        self.assertEqual(calculator.cards_seen_by_deadline, (7, 8, 9))
        equivalent = ThreeCardCurveCalculator(opening_hand_size=6, cards_mulliganed=0)
        self.assertEqual(calculator.success_probability(), equivalent.success_probability())

    def test_invalid_inputs(self) -> None:
        for parameters in (
            {"deck_size": 0},
            {"card_a_copies": -1},
            {"card_c_copies": 34},
            {"card_b_turn": -1},
            {"card_c_turn": 40},
            {"opening_hand_size": -1},
            {"cards_mulliganed": 3},
            {"opening_hand_size": 1, "cards_mulliganed": 2},
        ):
            with self.subTest(parameters=parameters), self.assertRaises(ValueError):
                ThreeCardCurveCalculator(**parameters)
        with self.assertRaises(TypeError):
            ThreeCardCurveCalculator(card_a_turn=1.5)


if __name__ == "__main__":
    unittest.main()
