"""Streamlit interface for the three-card curve scenario."""

from src.three_card_curve import ThreeCardCurveCalculator


def render() -> None:
    import streamlit as st

    st.header("three_card_curve")
    st.write(
        "Find the combined chance of having at least one card A, B, and C "
        "by their individual turns. Cards drawn earlier count."
    )

    deck_size = int(st.number_input("Deck size", min_value=1, value=39, step=1))
    opening_hand_size = int(
        st.number_input("Opening hand size", min_value=0, value=4, step=1)
    )
    cards_mulliganed = int(
        st.number_input("Cards mulliganed", min_value=0, max_value=2, value=2)
    )
    card_inputs = {}
    for letter, default_turn, column in zip("ABC", (1, 2, 3), st.columns(3)):
        with column:
            card_inputs[f"card_{letter.lower()}_copies"] = int(
                st.number_input(f"Copies of card {letter}", min_value=0, value=3, step=1)
            )
            card_inputs[f"card_{letter.lower()}_turn"] = int(
                st.number_input(
                    f"Card {letter} needed by turn",
                    min_value=0,
                    value=default_turn,
                    step=1,
                )
            )

    st.caption(
        "Includes one draw per turn, including the selected turn; turn 0 is "
        "the opening hand. Like the A+B calculator, each mulligan adds one "
        "card seen before turn 1; this does not simulate mulligan keep decisions. "
        "A, B, and C must be distinct cards."
    )
    try:
        calculator = ThreeCardCurveCalculator(
            deck_size=deck_size,
            opening_hand_size=opening_hand_size,
            cards_mulliganed=cards_mulliganed,
            **card_inputs,
        )
    except (TypeError, ValueError) as error:
        st.error(str(error))
        return

    st.caption(
        "Cards seen by each deadline: "
        + ", ".join(
            f"{letter}: {seen}"
            for letter, seen in zip("ABC", calculator.cards_seen_by_deadline)
        )
    )
    st.metric("All three cards by their turns", f"{calculator.success_probability():.2%}")
